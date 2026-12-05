---
title: Okta Authentication in Unreal Engine
layout: default
parent: Providers
nav_order: 6
description: >-
  Integrate Okta with Unreal Engine using OAuth++. Covers Okta OIDC app
  registration, authorization server endpoints, redirect URIs, scopes, Blueprint
  and C++ integration, API access, troubleshooting and limitations.
---

# Okta Authentication in Unreal Engine

OAuth++ does not ship an Okta-specific parameter class. Okta's OIDC authorization-code flow can be attempted by pointing the built-in authorization-code flow at an Okta authorization server. This page covers the compatible configuration and the parts that need testing.

{: .warning }
Verification required: Okta configuration is **not officially tested by the OAuth++ author**. Okta orgs can use the org authorization server or a custom authorization server, and app policies differ. Test with a dedicated Okta app in a test org.

## Prerequisites

- An Okta organization.
- Permission to create an OIDC app integration and, if needed, a custom authorization server.
- OAuth++ enabled in the Unreal Engine project.
- A desktop test machine with a system browser.
- A choice between the org authorization server and a custom authorization server.

## Okta setup

### 1. Create an OIDC app integration

1. In the Okta admin console, go to **Applications > Applications**.
2. Choose **Create App Integration**.
3. Select **OIDC - OpenID Connect**.
4. Choose **Web Application** for a confidential client with a client secret, or **Native Application** for a public/native client. OAuth++ does not implement PKCE, so a native app that requires PKCE is not a good fit.
5. Set the sign-in redirect URI to `http://localhost:3333/callback` for the first test.
6. Set the sign-out redirect URI if you need logout (OAuth++ has no logout API).
7. Assign the app to the users or groups that should be allowed to sign in.
8. Copy the client ID and, for a web app, the client secret.

### 2. Choose an authorization server

| Authorization server | Base URL | Use when |
| --- | --- | --- |
| Org authorization server | `https://{yourOktaDomain}/oauth2` | You only need OIDC identity and basic org scopes. |
| Custom authorization server | `https://{yourOktaDomain}/oauth2/{authorizationServerId}` | You need custom scopes, access policies or API access. |

A custom authorization server is often the right choice for enterprise API access because it gives you explicit access policies and scopes. Confirm the endpoints in the authorization server's metadata:

```text
https://{yourOktaDomain}/oauth2/{authorizationServerId}/.well-known/openid-configuration
```

Typical endpoints:

| Endpoint | URL |
| --- | --- |
| Authorization | `https://{yourOktaDomain}/oauth2/{authorizationServerId}/v1/authorize` |
| Token | `https://{yourOktaDomain}/oauth2/{authorizationServerId}/v1/token` |
| User info | `https://{yourOktaDomain}/oauth2/{authorizationServerId}/v1/userinfo` |
| JWKS | `https://{yourOktaDomain}/oauth2/{authorizationServerId}/v1/keys` |

For the org authorization server, omit the authorization server ID:

```text
https://{yourOktaDomain}/oauth2/v1/authorize
https://{yourOktaDomain}/oauth2/v1/token
https://{yourOktaDomain}/oauth2/v1/userinfo
```

## Scopes

For basic identity:

```text
openid profile email
```

For a custom API, define the scopes in the custom authorization server and request them in the authorization request. The access token audience and scopes must match what the resource server expects.

OAuth++'s compatibility flow does not send a `scope` parameter in the token request. Okta usually accepts the scopes granted at the authorization endpoint, but verify this for your authorization server and access policy. If Okta requires `scope` at the token endpoint, use a backend or a custom flow.

## Compatibility path A: Blueprint-only endpoint override

1. Get the **OAuth++ SubSystem**.
2. Construct `UGoogleAuthorizationFlowParams`.
3. Set `LoginUrl` to the Okta authorization endpoint.
4. Set `TokenExchangeUrl` to the Okta token endpoint.
5. Set `ClientID`, `ClientSecret` and `Scope`.
6. Keep `ResponseType` at `code`.
7. Keep the redirect URI consistent with the Okta app.
8. Call **Login**.

| OAuth++ field | Okta value |
| --- | --- |
| `ClientID` | Okta client ID |
| `ClientSecret` | Okta client secret for a web app |
| `Scope` | `openid profile email` plus API scopes |
| `LoginUrl` | `https://{yourOktaDomain}/oauth2/{authorizationServerId}/v1/authorize` |
| `TokenExchangeUrl` | `https://{yourOktaDomain}/oauth2/{authorizationServerId}/v1/token` |
| `ResponseType` | `code` |
| `RedirectURL` | `http://localhost:3333/callback` |
| `ServerPort` | `3333` |
| `ServerCallbackRoute` | `callback` |

## Compatibility path B: C++ provider subclass

```cpp
// MyOktaFlowParams.h
#pragma once

#include "CoreMinimal.h"
#include "Flow/External/GoogleAuthorizationFlow.h"
#include "MyOktaFlowParams.generated.h"

UCLASS(BlueprintType, Blueprintable)
class MYGAME_API UMyOktaFlowParams : public UGoogleAuthorizationFlowParams
{
    GENERATED_BODY()

public:
    UMyOktaFlowParams()
    {
        LoginUrl = TEXT("https://example.okta.com/oauth2/default/v1/authorize");
        TokenExchangeUrl = TEXT("https://example.okta.com/oauth2/default/v1/token");
        ResponseType = TEXT("code");
        Scope = TEXT("openid profile email");
    }
};
```

The subclass is dispatched as a `UGoogleAuthorizationFlowParams`, so no plugin source change is needed. It does not add Okta-specific client authentication, PKCE or token validation.

## Blueprint integration

Follow the [external browser flow](../login_flows/external_browser.html). Keep the parameter object referenced until the callback, set the client ID and secret, and bind the success and failure delegates.

## C++ integration

```cpp
#include "OAuthPP_SubSystem.h"
#include "MyOktaFlowParams.h"

UOAuthPP_SubSystem* OAuth = GEngine->GetEngineSubsystem<UOAuthPP_SubSystem>();
UMyOktaFlowParams* Params = NewObject<UMyOktaFlowParams>(this);
Params->ClientID = TEXT("YOUR_OKTA_CLIENT_ID");
Params->ClientSecret = TEXT("YOUR_OKTA_CLIENT_SECRET");
Params->Scope = TEXT("openid profile email");

FLoginSuccess OnSuccess;
OnSuccess.BindDynamic(this, &UMyClass::HandleLoginSuccess);

FLoginFailed OnFailure;
OnFailure.BindDynamic(this, &UMyClass::HandleLoginFailure);

OAuth->Login(Params, OnSuccess, OnFailure);
```

## Getting user information

Use the Okta user-info endpoint:

```text
GET https://{yourOktaDomain}/oauth2/{authorizationServerId}/v1/userinfo
Authorization: Bearer <access_token>
```

The response can include `sub`, `name`, `given_name`, `family_name`, `email`, `preferred_username` and other claims depending on scopes and authorization-server configuration.

For API access, call the resource server with the access token and verify the audience, scopes and signature on the server. OAuth++ does not validate these.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| `invalid_client` | Wrong client ID/secret, wrong app type, or the client is not assigned to the authorization server. |
| `invalid_redirect_uri` | Okta's sign-in redirect URI must match the plugin's redirect URI exactly. |
| `invalid_grant` | Code expired/reused, redirect URI changed, or the app requires PKCE. |
| `access_denied` | The user is not assigned to the app or an access policy denied the request. |
| Login works for admins only | App assignment or group assignment is restricted. |
| User-info returns 401 | Token expired, wrong authorization server, or missing `openid` scope. |
| API returns 401/403 | Wrong audience, missing scope, or the resource server expects a different authorization server. |
| Token request fails because `scope` is missing | The compatibility flow does not send `scope` at the token endpoint. Use a backend or custom flow. |
| Corporate SSO does not happen | The browser has no active Okta session or the org uses an external IdP that is not configured for the app. |

## Security considerations

- A client secret in a shipped game is extractable. Prefer a backend-for-frontend for production.
- OAuth++ does not implement PKCE. Do not use a native Okta app that requires PKCE.
- OAuth++ does not validate ID tokens or access tokens. Validate on the server.
- Use a custom authorization server with explicit access policies for API access.
- Assign only the users/groups that need the app.
- Do not log tokens or secrets.
- Use HTTPS and a trusted certificate for the Okta org domain.

## Known limitations

- No Okta-specific parameter class.
- No PKCE.
- No token request `scope` parameter in the compatibility flow.
- No refresh, revocation or logout.
- No ID-token validation.
- No Okta API wrapper.
- No official test coverage by the plugin author.
- Org authorization server and custom authorization server behavior can differ.

## Official Okta documentation

- [Implement the authorization code flow](https://developer.okta.com/docs/guides/implement-grant-type/authcode/main/)
- [Create an OIDC app integration](https://developer.okta.com/docs/guides/implement-oauth-for-okta/main/)
- [Authorization servers](https://developer.okta.com/docs/concepts/auth-servers/)
- [OpenID Connect and OAuth 2.0 overview](https://developer.okta.com/docs/concepts/oauth-openid/)
