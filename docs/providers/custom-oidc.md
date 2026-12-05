---
title: Custom OpenID Connect Providers
layout: default
parent: Providers
nav_order: 7
description: >-
  Integrate a custom or self-hosted OpenID Connect identity provider with
  Unreal Engine and OAuth++. Requirements, endpoint configuration, compatibility
  paths, C++ subclass example, discovery, PKCE limits and troubleshooting.
---

# Custom and Self-Hosted OpenID Connect Providers

OAuth++ does not expose a generic "any OIDC provider" class in its built-in dispatch. It does expose a standard external authorization-code flow that can be configured for providers whose token endpoint accepts a standard authorization-code form request.

This page describes how to evaluate a custom provider, the two compatibility paths, and the point at which a backend or a custom flow becomes necessary.

{: .warning }
Verification required: custom provider compatibility is **not officially tested by the OAuth++ author**. The examples are based on the public 1.0.0 interfaces. Provider behavior, client policy and token response shape must be tested in your environment.

## What the provider must support

For the configuration-compatibility path, the provider must support:

- OAuth 2.0 authorization-code flow or OpenID Connect authorization-code flow.
- A browser-based authorization endpoint.
- A redirect URI using `http://localhost` (or the exact URI you configure).
- A token endpoint that accepts `application/x-www-form-urlencoded`.
- A token request with `code`, `client_id`, `client_secret`, `redirect_uri` and `grant_type=authorization_code`.
- A JSON token response with an `access_token` field.
- A client ID and, for the built-in flow, a client secret.

The provider should also support:

- A user-info endpoint if the game needs profile claims.
- Scopes such as `openid`, `profile` and `email`.
- Exact redirect URI registration.
- HTTPS with a certificate that Unreal trusts.

It must **not** require, for the compatibility path:

- PKCE (unless you use a backend or custom flow).
- A client assertion instead of a client secret.
- Pushed authorization requests (PAR).
- JARM, mTLS or DPoP.
- A non-JSON token response.
- A token field other than `access_token`.
- A custom `scope` parameter at the token endpoint.

If any of the last group applies, the built-in flow is not sufficient.

## Compatibility path A: Blueprint endpoint override

Use `UGoogleAuthorizationFlowParams` as a standard authorization-code flow and override the endpoints.

| OAuth++ field | Value |
| --- | --- |
| `ClientID` | Provider client ID |
| `ClientSecret` | Provider client secret, if required |
| `Scope` | `openid profile email` or provider-specific scopes |
| `LoginUrl` | Provider authorization endpoint |
| `TokenExchangeUrl` | Provider token endpoint |
| `ResponseType` | `code` |
| `RedirectURL` | `http://localhost:3333/callback` |
| `ServerPort` | `3333` |
| `ServerCallbackRoute` | `callback` |

The request to the token endpoint will contain `code`, `client_id`, `client_secret` (when set), `redirect_uri` and `grant_type=authorization_code`. The plugin will read `access_token` from the JSON response.

## Compatibility path B: C++ subclass

A subclass of `UGoogleAuthorizationFlowParams` gives the provider a proper Blueprint-visible type and keeps the endpoints in one place. It does not modify the plugin.

```cpp
// MyCompanyOidcFlowParams.h
#pragma once

#include "CoreMinimal.h"
#include "Flow/External/GoogleAuthorizationFlow.h"
#include "MyCompanyOidcFlowParams.generated.h"

UCLASS(BlueprintType, Blueprintable)
class MYGAME_API UMyCompanyOidcFlowParams : public UGoogleAuthorizationFlowParams
{
    GENERATED_BODY()

public:
    UMyCompanyOidcFlowParams()
    {
        LoginUrl = TEXT("https://id.example.com/oauth2/authorize");
        TokenExchangeUrl = TEXT("https://id.example.com/oauth2/token");
        ResponseType = TEXT("code");
        Scope = TEXT("openid profile email");
    }
};
```

Add `OAuthPP` to the game module's dependencies. In Blueprint, designers can construct `UMyCompanyOidcFlowParams` and set the client ID and secret. In C++, use `NewObject<UMyCompanyOidcFlowParams>(this)`.

Because `UMyCompanyOidcFlowParams` is a `UGoogleAuthorizationFlowParams`, `UOAuthPP_SubSystem::Login` casts it to the Google parameter type and uses the built-in external authorization-code flow. This is a compatibility technique, not a stable provider-extension API.

## Configuration template

Use this checklist for any custom provider:

```text
Provider name:
Environment:                 production / staging / development
Authorization endpoint:
Token endpoint:
User-info endpoint:
Discovery URL:
Client ID:
Client secret:               present / not used
Client type:                 public / confidential
Redirect URI:                http://localhost:3333/callback
Post-logout redirect URI:
Scopes:
API audience / resource:
PKCE required:               yes / no
Client assertion required:   yes / no
PAR required:                yes / no
Token response field:        access_token
ID token validation:         required / not required
Refresh token:               required / not required
Tenant/realm/org:            <value>
```

Keep the completed template in your internal integration notes. Do not commit secrets.

## Auth0

Auth0 is an OpenID Connect provider that follows the same compatibility pattern as the other providers on this page. It is **not officially tested by the OAuth++ author**.

Typical Auth0 endpoints for a tenant:

| Endpoint | URL |
| --- | --- |
| Authorization | `https://{tenant}.auth0.com/authorize` |
| Token | `https://{tenant}.auth0.com/oauth/token` |
| User info | `https://{tenant}.auth0.com/userinfo` |
| Discovery | `https://{tenant}.auth0.com/.well-known/openid-configuration` |

Use a **Regular Web Application** in Auth0 for a confidential client with a client secret, or a **Native Application** if you are prepared to handle PKCE outside OAuth++. Add the exact redirect URI to the Auth0 application's **Allowed Callback URLs**. For basic identity, request `openid profile email`.

OAuth++'s compatibility flow does not send `scope` at the token endpoint. Verify that your Auth0 application and API configuration accept the token request, or use a backend. Auth0's current documentation is at [Auth0 Docs](https://auth0.com/docs/).

## Discovery documents

Most OIDC providers expose:

```text
https://id.example.com/.well-known/openid-configuration
```

Use it to find the authorization, token, user-info and JWKS endpoints. OAuth++ does not perform discovery, so copy the endpoints into `LoginUrl` and `TokenExchangeUrl`.

## Getting identity claims

OAuth++ returns only the access token. To get user data:

1. Call the provider's user-info endpoint with the access token.
2. Parse the JSON response in the game for display.
3. Validate the token and claims on the backend before using them for authorization.

Example:

```text
GET https://id.example.com/oauth2/userinfo
Authorization: Bearer <access_token>
```

Do not rely on unsigned JWT claims decoded in the client for entitlements, roles or tenant access.

## When the provider requires PKCE

If the provider requires PKCE, the built-in flow cannot complete the token exchange because it has no `code_verifier` parameter. Options:

1. **Backend-for-frontend**: the backend performs the authorization-code + PKCE flow and gives the game a session token.
2. **Custom flow**: implement a `FFlow` subclass that adds `code_challenge`, stores the verifier and sends `code_verifier` at the token endpoint. This requires plugin source changes or a custom module that extends the plugin's flow dispatch.
3. **Provider-specific alternative**: use a device-code or backend-assisted flow if the provider supports it.

Do not send a fixed `code_verifier` or disable PKCE validation on the provider. That defeats the protection.

## When the provider requires a backend

Use a backend when the provider requires:

- A secret that must not ship to players.
- Client assertions, mTLS, DPoP or PAR.
- ID-token validation before issuing a session.
- Refresh tokens, revocation or logout.
- Role, group or entitlement checks before granting access.
- Multi-tenant or multi-provider account linking.
- Device-code login.

OAuth++ can still help with the browser/callback UI in a prototype, but the production token exchange should live on the server.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| `invalid_client` | Wrong client ID/secret, client authentication method, or client type. |
| `invalid_grant` | Code expired/reused, redirect URI mismatch, or PKCE verifier missing. |
| `unsupported_grant_type` | The provider does not support the authorization-code grant at that endpoint. |
| Token response has no `access_token` | The provider returns a different field or only an ID token. The built-in flow will not work without a custom parser. |
| Token endpoint rejects `scope` | The built-in flow does not send `scope` at the token endpoint. Use a backend or custom flow. |
| Browser redirects but no callback | Provider rejected the loopback URI, port conflict, firewall, or TLS issue. |
| User-info returns 401/403 | Token expired, wrong endpoint, missing scope, or wrong audience. |
| Self-signed certificate error | Unreal does not trust the provider's CA. Install the CA or use a trusted certificate. |
| Login works in a browser test but not in the game | The game's redirect URI, client type or token request differs from the browser test. |

## Security considerations

- Prefer the system browser over an embedded browser.
- Do not ship a production client secret in the game.
- Do not use the implicit flow for new work.
- Use PKCE or a backend for public clients.
- Validate tokens on the server, including issuer, audience, signature, expiry and scopes.
- Use exact redirect URIs and HTTPS outside local development.
- Request minimum scopes.
- Do not log tokens, codes, secrets or full callback URLs.

## Known limitations

- No generic OIDC parameter class in the built-in dispatch.
- No discovery.
- No PKCE.
- No ID-token validation.
- No refresh, revocation or logout.
- No client assertions, PAR, JARM, mTLS or DPoP.
- No official test coverage for custom providers.
- The compatibility subclass technique relies on the current class hierarchy and dispatch behavior; verify after plugin updates.

## See also

- [Provider support matrix](providers.html)
- [Choosing a Login Flow](../choose_flow.html)
- [Security Guide](../security.html)
- [Token Lifecycle and Multiple Sessions](../token_lifecycle.html)
- [Plugin Architecture](../plugin_architecture.html)
