---
title: Twitch Authentication in Unreal Engine
layout: default
parent: Providers
nav_order: 3
description: >-
  Configure Twitch OAuth login in Unreal Engine with OAuth++. Covers Twitch app
  registration, redirect URIs, external and embedded flows, Helix API calls,
  troubleshooting and security limitations.
---

# Twitch Authentication in Unreal Engine

OAuth++ has built-in Twitch authorization-code and embedded-browser flows. The existing documentation lists both as tested.

Twitch uses OAuth 2.0. It does not provide a standard OpenID Connect identity layer for general applications. OAuth++ returns the Twitch access token; use the Twitch Helix API for user data.

## Prerequisites

- A Twitch developer account.
- A registered Twitch application.
- OAuth++ enabled in the Unreal Engine project.
- A system browser for the recommended external flow.

## Registering a Twitch application

1. Open the [Twitch developer console](https://dev.twitch.tv/console/apps).
2. Register a new application.
3. Set an OAuth redirect URL. For the external flow, use `http://localhost:3333/callback`.
4. Choose the appropriate category.
5. Copy the client ID and client secret.

Twitch documentation: [Registering your app](https://dev.twitch.tv/docs/authentication/register-app/).

{: .note }
Twitch requires the OAuth redirect URL to match exactly. If you use a different port or path, update both the Twitch console and the OAuth++ parameters.

## Built-in defaults

### External authorization-code flow

Class: `UTwitchAuthorizationFlowParams`.

| Setting | Default value |
| --- | --- |
| `LoginUrl` | `https://id.twitch.tv/oauth2/authorize` |
| `TokenExchangeUrl` | `https://id.twitch.tv/oauth2/token` |
| `ResponseType` | `code` |
| `RedirectURL` | `http://localhost:3333/callback` |
| `ServerPort` | `3333` |
| `ServerCallbackRoute` | `callback` |

The token request is a `POST application/x-www-form-urlencoded` request with `code`, `client_id`, `client_secret`, `redirect_uri` and `grant_type=authorization_code`.

### Embedded implicit flow

Class: `UTwitchImplicitFlowParams`.

| Setting | Default value |
| --- | --- |
| `LoginUrl` | `https://id.twitch.tv/oauth2/authorize` |
| `ResponseType` | `token` |
| `RedirectURL` | `https://www.twitch.tv/oauth2/callback` |
| `Browser` | A `UOAuthPP_WebBrowser` widget instance |

## Choosing the flow

Use the external authorization-code flow for new work. The embedded implicit flow is available for legacy integrations but exposes the token in the browser URL.

See [Choosing a Login Flow](../choose_flow.html).

## Blueprint integration

1. Get the **OAuth++ SubSystem**.
2. Construct `UTwitchAuthorizationFlowParams` for the external flow or `UTwitchImplicitFlowParams` for the embedded flow.
3. Set `ClientID`, `ClientSecret` (external only) and `Scope`.
4. Keep the parameter object alive.
5. Call **Login** and bind the delegates.

Twitch scopes are space-separated. The `user:read:email` scope is required if you want the user's email from the Helix API. Request only the scopes your application uses.

## C++ integration

```cpp
#include "OAuthPP_SubSystem.h"
#include "Flow/External/TwitchAuthorizationFlow.h"

UOAuthPP_SubSystem* OAuth = GEngine->GetEngineSubsystem<UOAuthPP_SubSystem>();
UTwitchAuthorizationFlowParams* Params = NewObject<UTwitchAuthorizationFlowParams>(this);
Params->ClientID = TEXT("YOUR_TWITCH_CLIENT_ID");
Params->ClientSecret = TEXT("YOUR_TWITCH_CLIENT_SECRET");
Params->Scope = TEXT("user:read:email");

FLoginSuccess OnSuccess;
OnSuccess.BindDynamic(this, &UMyClass::HandleLoginSuccess);

FLoginFailed OnFailure;
OnFailure.BindDynamic(this, &UMyClass::HandleLoginFailure);

OAuth->Login(Params, OnSuccess, OnFailure);
```

## Calling the Twitch Helix API

Twitch Helix requests require both the client ID and the access token:

```text
GET https://api.twitch.tv/helix/users
Authorization: Bearer <access_token>
Client-Id: <client_id>
```

The `Client-Id` header is required by Helix. OAuth++'s `OAuthPP_AddDefaultAuthorizationHeader` helper adds only the `Authorization` header, so set `Client-Id` per request or add it through your own HTTP wrapper.

Example user response fields include `id`, `login`, `display_name`, `email` (with the email scope) and `profile_image_url`.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| `redirect mismatch` | The Twitch console redirect URL must match `http://localhost:3333/callback` exactly. |
| `invalid client` | Client ID/secret mismatch or the app was deleted/reset. |
| `invalid authorization code` | Code expired, already used, or redirect URI changed between requests. |
| Helix returns 401 | Token expired or malformed. Re-login. |
| Helix returns 403 | Missing scope or missing `Client-Id` header. |
| Email missing | The `user:read:email` scope was not requested or granted. |
| Browser opens but no callback | Port conflict, firewall, or redirect URI mismatch. |
| Embedded browser fails | Use the external browser. |

## Security considerations

- The external flow sends the client secret from the game. A secret shipped in a game is extractable. For production, prefer a backend that performs the token exchange.
- The embedded flow uses the implicit flow. It is not recommended for new work.
- Twitch access tokens are bearer tokens. Do not log them or include them in analytics.
- Request minimal scopes. Twitch scopes are granular and should match the APIs you call.
- Validate the token server-side before granting entitlements or performing privileged actions.

## Known limitations

- No refresh token handling or automatic renewal.
- No Twitch logout or revocation.
- No Helix API wrapper.
- No OIDC ID token.
- Embedded flow uses the implicit flow and should not be used for new security-sensitive work.
- The built-in endpoints may need updating if Twitch changes API versions.

## Official Twitch documentation

- [Registering your app](https://dev.twitch.tv/docs/authentication/register-app/)
- [Getting OAuth access tokens](https://dev.twitch.tv/docs/authentication/getting-tokens-oauth/)
- [Twitch API reference](https://dev.twitch.tv/docs/api/reference/)
