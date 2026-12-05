---
title: Keycloak Authentication in Unreal Engine
layout: default
parent: Providers
nav_order: 4
description: >-
  Integrate Keycloak with Unreal Engine using OAuth++. Covers Keycloak realm and
  client setup, redirect URIs, confidential clients, endpoint configuration,
  Blueprint and C++ integration, user-info and role access, troubleshooting and
  limitations.
---

# Keycloak Authentication in Unreal Engine

OAuth++ does not ship a Keycloak-specific parameter class. Keycloak's standard authorization-code flow is close enough to the built-in Google flow that it can be attempted through configuration, or through a small C++ subclass that keeps the provider defaults in one place.

{: .warning }
Verification required: this Keycloak configuration is **not officially tested by the OAuth++ author**. It is based on the public OAuth++ 1.0.0 interfaces and Keycloak's standard OpenID Connect endpoints. Test it against your Keycloak version, realm settings and client policy before shipping.

## Prerequisites

- A running Keycloak server with HTTPS and a valid certificate for production.
- A realm for the game or application.
- Permission to create and configure a client.
- OAuth++ enabled in the Unreal Engine project.
- A desktop test machine with a system browser.
- `http://localhost:3333/callback` available on the test machine.

## Keycloak setup

The following uses Keycloak's standard realm endpoints. Replace `{baseUrl}` and `{realm}` with your values.

### 1. Create or select a realm

Use a dedicated realm for the game where possible. Realm isolation makes it easier to control identity providers, user federation, token lifetimes and policies.

### 2. Create a client

In the Keycloak admin console:

1. Go to **Clients > Create client**.
2. Set **Client type** to **OpenID Connect**.
3. Set a **Client ID**, for example `unreal-game`.
4. Enable **Client authentication** for a confidential client.
5. Enable **Standard flow** (authorization code).
6. Disable flows you do not need, such as implicit and direct access grants.
7. Set **Valid redirect URIs** to `http://localhost:3333/callback`.
8. Set **Web origins** as needed for your environment. For a native loopback flow, the token exchange is server-to-server and CORS is not usually the issue, but Keycloak's client policy may still require an origin configuration.
9. Save the client.
10. Open the **Credentials** tab and copy the client secret.

### 3. Configure scopes and claims

Keycloak includes `openid`, `profile` and `email` client scopes by default. Add custom scopes or mappers if the game needs roles, groups or tenant claims.

For a first test, request:

```text
openid profile email
```

Do not request `offline_access` unless you have a backend or custom code that can use and store a refresh token. OAuth++ does not expose refresh tokens.

### 4. Confirm the endpoints

Open the realm's discovery document:

```text
{baseUrl}/realms/{realm}/.well-known/openid-configuration
```

Use the values it reports. A typical Keycloak realm uses:

| Endpoint | Typical path |
| --- | --- |
| Authorization | `{baseUrl}/realms/{realm}/protocol/openid-connect/auth` |
| Token | `{baseUrl}/realms/{realm}/protocol/openid-connect/token` |
| User info | `{baseUrl}/realms/{realm}/protocol/openid-connect/userinfo` |
| Logout | `{baseUrl}/realms/{realm}/protocol/openid-connect/logout` |
| JWKS | `{baseUrl}/realms/{realm}/protocol/openid-connect/certs` |

OAuth++ does not use discovery; copy the authorization and token endpoints into the plugin configuration.

## Compatibility path A: Blueprint-only endpoint override

This path uses the built-in Google parameter class because its token request is a standard authorization-code form POST.

1. Get the **OAuth++ SubSystem**.
2. Construct `UGoogleAuthorizationFlowParams`.
3. Set `LoginUrl` to the Keycloak authorization endpoint.
4. Set `TokenExchangeUrl` to the Keycloak token endpoint.
5. Set `ClientID`, `ClientSecret` and `Scope`.
6. Keep `ResponseType` at `code`.
7. Keep the default redirect URI `http://localhost:3333/callback`, or change the port and URI consistently.
8. Call **Login**.

| OAuth++ field | Keycloak value |
| --- | --- |
| `ClientID` | Client ID, for example `unreal-game` |
| `ClientSecret` | Client secret from the Credentials tab |
| `Scope` | `openid profile email` |
| `LoginUrl` | `{baseUrl}/realms/{realm}/protocol/openid-connect/auth` |
| `TokenExchangeUrl` | `{baseUrl}/realms/{realm}/protocol/openid-connect/token` |
| `ResponseType` | `code` |
| `RedirectURL` | `http://localhost:3333/callback` |
| `ServerPort` | `3333` |
| `ServerCallbackRoute` | `callback` |

This works only if the Keycloak client is configured for the authorization-code flow and accepts the client secret in the token request. Do not use a public client with PKCE; OAuth++ does not send a PKCE verifier.

## Compatibility path B: C++ provider subclass

A C++ subclass keeps the Keycloak defaults in one place and still uses the existing plugin dispatch. Because the subclass derives from `UGoogleAuthorizationFlowParams`, `UOAuthPP_SubSystem::Login` selects the Google external flow without modifying the plugin.

```cpp
// MyKeycloakFlowParams.h
#pragma once

#include "CoreMinimal.h"
#include "Flow/External/GoogleAuthorizationFlow.h"
#include "MyKeycloakFlowParams.generated.h"

UCLASS(BlueprintType, Blueprintable)
class MYGAME_API UMyKeycloakFlowParams : public UGoogleAuthorizationFlowParams
{
    GENERATED_BODY()

public:
    UMyKeycloakFlowParams()
    {
        LoginUrl = TEXT("https://keycloak.example.com/realms/mygame/protocol/openid-connect/auth");
        TokenExchangeUrl = TEXT("https://keycloak.example.com/realms/mygame/protocol/openid-connect/token");
        ResponseType = TEXT("code");
        Scope = TEXT("openid profile email");
    }
};
```

Add `OAuthPP` to the game module's dependencies and include the class in your login code. In Blueprint, the subclass appears as a constructable parameter object, so designers can set the client ID and secret without editing endpoints.

This subclass does not add PKCE, refresh, logout or ID-token validation. It only supplies Keycloak defaults.

## Blueprint integration

Follow the normal external-browser steps:

1. Construct the parameter object (`UGoogleAuthorizationFlowParams` or your subclass).
2. Set `ClientID`, `ClientSecret` and `Scope`.
3. Keep the object referenced until the callback.
4. Call **Login** and bind the success/failure delegates.
5. Store the access token in memory.

Use [External Browser](../login_flows/external_browser.html) for the flow diagram.

## C++ integration

```cpp
#include "OAuthPP_SubSystem.h"
#include "MyKeycloakFlowParams.h"

UOAuthPP_SubSystem* OAuth = GEngine->GetEngineSubsystem<UOAuthPP_SubSystem>();
UMyKeycloakFlowParams* Params = NewObject<UMyKeycloakFlowParams>(this);
Params->ClientID = TEXT("unreal-game");
Params->ClientSecret = TEXT("YOUR_KEYCLOAK_CLIENT_SECRET");

FLoginSuccess OnSuccess;
OnSuccess.BindDynamic(this, &UMyClass::HandleLoginSuccess);

FLoginFailed OnFailure;
OnFailure.BindDynamic(this, &UMyClass::HandleLoginFailure);

OAuth->Login(Params, OnSuccess, OnFailure);
```

## Getting user information and roles

OAuth++ returns only the access token. Use the Keycloak user-info endpoint to get standard claims:

```text
GET {baseUrl}/realms/{realm}/protocol/openid-connect/userinfo
Authorization: Bearer <access_token>
```

The response may include `sub`, `preferred_username`, `email`, `name`, `given_name` and `family_name` depending on scopes and mappers.

Roles can appear in the access token or ID token as realm/client role claims. OAuth++ does not return the ID token, and it does not validate the access token signature. If you decode the access token in the game for display, treat the result as untrusted. For authorization, validate the token and roles on a backend.

## Refresh and logout

Keycloak supports refresh tokens and RP-initiated logout. OAuth++ does not expose either operation.

- A refresh token may be returned when you request `offline_access`, but the plugin discards it.
- Logout requires a separate HTTP request or opening the Keycloak logout endpoint in a browser. The plugin has no logout API.
- Token revocation is not implemented.

If you need these features, use a backend or a custom flow. See [Token Lifecycle and Multiple Sessions](../token_lifecycle.html).

## Troubleshooting

| Symptom | Check |
| --- | --- |
| `invalid_redirect_uri` | Keycloak's **Valid redirect URIs** must match the plugin's `RedirectURL` exactly, including port and path. |
| `invalid_client` / `unauthorized_client` | Wrong client ID or secret, client authentication disabled, or the standard flow is disabled. |
| `invalid_grant` | Code expired or was reused; redirect URI changed; client is public and requires PKCE. |
| Login page loads but callback never arrives | Port conflict, firewall, self-signed certificate warning, or Keycloak redirect policy. |
| TLS/certificate error | Keycloak uses a self-signed or internal CA certificate that Unreal does not trust. Install the CA or use a trusted certificate. |
| User-info returns 401 | Token expired, wrong realm, wrong endpoint, or the token is not an access token. |
| Roles missing | Keycloak mappers are not configured to include the roles in the token or user-info response. |
| Corporate SSO does not happen | The system browser does not have an active Keycloak session, or the identity provider brokering is not configured. |
| Works in Blueprint prototype but fails in a packaged build | The redirect URI, port, network policy or TLS trust differs in the packaged environment. |

## Security considerations

- Prefer the system browser. An embedded browser may not share the corporate SSO session and is easier to phish.
- A confidential client secret in a game is extractable. Prefer a backend-for-frontend for production.
- OAuth++ does not implement PKCE. Do not use a public Keycloak client that requires PKCE.
- OAuth++ does not validate ID tokens or access-token signatures. Validate on the backend.
- Use exact redirect URIs. Do not enable wildcard redirects.
- Use HTTPS for Keycloak outside local development.
- Keep Keycloak, the JVM and the reverse proxy patched.
- Request minimal scopes and map only the claims the game needs.
- Do not log tokens, secrets or full callback URLs containing codes.

## Known limitations

- No Keycloak-specific parameter class in the plugin.
- No PKCE.
- No discovery.
- No refresh, revocation or logout.
- No ID-token exposure or validation.
- No Keycloak admin API wrapper.
- No official test coverage by the plugin author.
- The configuration-compatibility path depends on the provider accepting the standard form token request; verify with your Keycloak version and client policy.

## Official Keycloak documentation

- [Keycloak server administration](https://www.keycloak.org/docs/latest/server_admin/)
- [Securing applications and services](https://www.keycloak.org/securing-apps/overview)
- [OpenID Connect endpoints](https://www.keycloak.org/securing-apps/overview#_oidc)
