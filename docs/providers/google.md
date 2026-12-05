---
title: Google Authentication in Unreal Engine
layout: default
parent: Providers
nav_order: 1
description: >-
  Configure Google OAuth 2.0 login in Unreal Engine with OAuth++. Covers Google
  Cloud client registration, the redirect URI, external browser flow, Blueprint
  and C++ integration, user-info calls, troubleshooting and limitations.
---

# Google Authentication in Unreal Engine

OAuth++ has a built-in Google authorization-code flow. The existing OAuth++ documentation lists the external browser flow as tested and the embedded browser flow as unsupported because Google blocks OAuth requests from embedded browsers.

## Prerequisites

- A Google Cloud project.
- An OAuth consent screen configured for the project.
- A Google OAuth client.
- OAuth++ enabled in the Unreal Engine project.
- A desktop test environment with a system browser.
- `http://localhost:3333/callback` available on the test machine.

## Google Cloud setup

1. Open the [Google Cloud Console](https://console.cloud.google.com/).
2. Select or create a project.
3. Configure the **OAuth consent screen**. For an internal enterprise app, choose the appropriate user type and publish the app if necessary. For testing, add test users.
4. Go to **APIs & Services > Credentials**.
5. Create an **OAuth client ID**.
6. Choose **Web application**.
7. Add `http://localhost:3333/callback` under **Authorized redirect URIs**.
8. Save and copy the client ID and client secret.

Google's official guide: [Setting up OAuth 2.0](https://support.google.com/cloud/answer/6158849).

{: .note }
A Google "Web application" client is a confidential client. The client secret is still shipped inside an Unreal Engine game if you put it in the plugin parameters. Google's own native-app guidance uses different client types and public-client protections. Review [Security](../security.html) before shipping a desktop build that contains a client secret.

## OAuth++ configuration

OAuth++ sets these Google endpoints by default:

| Setting | Default value |
| --- | --- |
| `LoginUrl` | `https://accounts.google.com/o/oauth2/auth` |
| `TokenExchangeUrl` | `https://accounts.google.com/o/oauth2/token` |
| `ResponseType` | `code` |
| `RedirectURL` | `http://localhost:3333/callback` |
| `ServerPort` | `3333` |
| `ServerCallbackRoute` | `callback` |

Use `UGoogleAuthorizationFlowParams`.

| OAuth++ field | Value |
| --- | --- |
| `ClientID` | Google client ID |
| `ClientSecret` | Google client secret |
| `Scope` | `openid profile email` for basic identity; add API scopes only if needed |
| `LoginUrl` | Leave the default unless you have a reason to override it |
| `TokenExchangeUrl` | Leave the default unless you have a reason to override it |
| `ServerPort` | `3333` unless you also change the redirect URI |
| `ServerCallbackRoute` | `callback` unless you also change the redirect URI |

Keep `RedirectURL` exactly equal to the URI registered in Google Cloud.

## Authentication flow

Use the [external browser authorization-code flow](../login_flows/external_browser.html).

```mermaid
sequenceDiagram
    participant Game as Unreal Engine game
    participant Browser as System browser
    participant Google as Google authorization server
    participant API as Google API

    Game->>Browser: Open Google authorization URL
    Browser->>Google: Authorization request with client_id, scope, redirect_uri, state
    Google->>Browser: Sign-in and consent
    Browser->>Game: http://localhost:3333/callback?code=...
    Game->>Google: POST token exchange
    Google->>Game: access_token JSON
    Game->>API: Authorization: Bearer access_token
```

The plugin returns only the `access_token`. It does not return the ID token.

## Blueprint integration

1. Get the **OAuth++ SubSystem**.
2. Construct a `UGoogleAuthorizationFlowParams` object.
3. Set `ClientID`, `ClientSecret` and `Scope`.
4. Keep the object in a Blueprint variable until the callback completes.
5. Call **Login** and bind the success and failure delegates.
6. Store the returned `AccessToken` in memory.

The external browser example is documented in [External Browser](../login_flows/external_browser.html).

## C++ integration

```cpp
#include "OAuthPP_SubSystem.h"
#include "Flow/External/GoogleAuthorizationFlow.h"

UOAuthPP_SubSystem* OAuth = GEngine->GetEngineSubsystem<UOAuthPP_SubSystem>();
UGoogleAuthorizationFlowParams* Params = NewObject<UGoogleAuthorizationFlowParams>(this);
Params->ClientID = TEXT("YOUR_GOOGLE_CLIENT_ID");
Params->ClientSecret = TEXT("YOUR_GOOGLE_CLIENT_SECRET");
Params->Scope = TEXT("openid profile email");

FLoginSuccess OnSuccess;
OnSuccess.BindDynamic(this, &UMyClass::HandleLoginSuccess);

FLoginFailed OnFailure;
OnFailure.BindDynamic(this, &UMyClass::HandleLoginFailure);

OAuth->Login(Params, OnSuccess, OnFailure);
```

Keep a `UPROPERTY()` reference to `Params` until the callback. See [C++ API](../api/cpp.html) for the delegate signatures.

## Calling Google APIs

Use the token with the Google API that matches the scopes you requested.

### User info

```text
GET https://openidconnect.googleapis.com/v1/userinfo
Authorization: Bearer <access_token>
```

The response contains OIDC claims such as `sub`, `email`, `name` and `picture` when the corresponding scopes are granted. Treat these values as untrusted client-side data unless a backend validates them.

### Other Google APIs

Add the API-specific scope to `Scope` and send the token in the `Authorization` header. For example, Google Drive or Calendar APIs require their own scopes and may require the API to be enabled in the Cloud project.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| `redirect_uri_mismatch` | The Google console URI must exactly match `http://localhost:3333/callback`, including scheme, host, port and path. |
| `invalid_client` | Client ID/secret mismatch, or the client is not a Web application. |
| `invalid_grant` | The code expired or was already used; the redirect URI changed between authorization and token exchange; or the client type requires a different flow. |
| `access_denied` | The user cancelled, the consent screen is not configured, or the user is not a test user. |
| Browser opens but no callback | Port 3333 is in use, a firewall is blocking loopback, or the browser is blocking the redirect. |
| Token exchange fails with a TLS error | Corporate proxy or certificate inspection. Configure the OS trust store or test on a direct connection. |
| Google page says the app is not verified | Complete the consent-screen verification process or use test users during development. |
| User-info returns 401 | The token expired, the API is not enabled, or the scope was not granted. |
| Embedded browser fails | Expected. Use the external system browser. Google blocks embedded OAuth. |

## Security considerations

- The external browser is required. Do not use an embedded browser for Google login.
- A client secret in a game is extractable. Treat it as a public value and plan a backend or a provider-approved public-client configuration for production.
- The built-in flow does not implement PKCE. If your security review requires PKCE, use a backend or a custom flow.
- The plugin does not validate the ID token. If you need verified identity claims, validate them server-side.
- Request the minimum scopes. Broad Google scopes can trigger additional verification and consent requirements.
- Do not log access tokens or include them in crash reports.
- Validate the token audience and scopes on the backend before authorizing privileged actions.

## Known limitations

- Only the access token is returned. The ID token is not exposed.
- No refresh token, silent renewal, revocation or logout.
- No PKCE.
- No ID-token signature, issuer, audience or nonce validation.
- No Google-specific API wrappers. Use Unreal's HTTP module or another HTTP plugin.
- The default loopback port is fixed at 3333 unless you change the redirect configuration.
- Existing documentation lists the external flow as tested; re-test on your target engine and platform versions.

## Official Google documentation

- [OAuth 2.0 for web server applications](https://developers.google.com/identity/protocols/oauth2/web-server)
- [OpenID Connect](https://developers.google.com/identity/openid-connect/openid-connect)
- [Setting up OAuth 2.0](https://support.google.com/cloud/answer/6158849)
