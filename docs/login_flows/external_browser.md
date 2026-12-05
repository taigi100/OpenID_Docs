---
layout: default
title: External Browser
parent: Login Flows
nav_order: 1
description: >-
  How the OAuth++ external browser flow works in Unreal Engine: system browser,
  localhost callback server, authorization-code exchange, Blueprint and C++
  usage, security limits and troubleshooting.
---

# External Browser Flow

The external browser flow uses the operating system's default browser to run the OAuth 2.0 or OpenID Connect authorization-code flow. The game starts a local HTTP server, receives the authorization code on a loopback callback, exchanges it for an access token, and returns the token to game code.

The existing OAuth++ documentation recommends this flow. It is the better choice when the provider supports it and the platform has a usable system browser.

## How it works

```mermaid
sequenceDiagram
    participant Game as Unreal Engine game
    participant Browser as System browser
    participant IdP as Identity provider

    Game->>Game: Build authorization URL
    Game->>Browser: Launch URL
    Browser->>IdP: Authorization request
    IdP->>Browser: Login, MFA and consent
    Browser->>Game: GET http://localhost:3333/callback?code=...
    Game->>IdP: Token exchange request
    IdP->>Game: JSON token response
    Game->>Game: Stop local server
    Game->>Game: Success delegate with access_token
```

The plugin uses Unreal's HTTP server module for the callback and Unreal's HTTP module for the token exchange. It launches the system browser and then starts the local callback server. The user interaction normally gives the server time to start, but a cached SSO session can redirect very quickly. If the callback never arrives on an otherwise correct setup, retry and check for a startup race or a port conflict. The server is stopped after the token request completes.

## Requirements

- A system browser that can open from `FPlatformProcess::LaunchURL`.
- A free local port. The default is `3333`.
- An identity provider that allows the exact loopback redirect URI.
- A provider client that accepts the authorization-code flow.
- A provider token response with a JSON `access_token` field.
- Network access from the game process to the provider token endpoint.

## Configuration

The external flow uses a subclass of `UAuthorizationFlowParams`:

| Class | Provider |
| --- | --- |
| `UGoogleAuthorizationFlowParams` | Google |
| `UFacebookAuthorizationFlowParams` | Facebook |
| `UTwitchAuthorizationFlowParams` | Twitch |
| Custom subclass of `UGoogleAuthorizationFlowParams` | Keycloak, Entra ID, Okta or a custom OIDC provider |

Key fields:

| Field | Purpose | Default |
| --- | --- | --- |
| `LoginUrl` | Provider authorization endpoint | Provider-specific |
| `TokenExchangeUrl` | Provider token endpoint | Provider-specific |
| `ClientID` | OAuth client ID | Empty |
| `ClientSecret` | OAuth client secret | Empty |
| `Scope` | Space-separated scopes | Empty |
| `ResponseType` | Authorization response type | `code` for Google/Twitch |
| `RedirectURL` | Callback URI | `http://localhost:3333/callback` |
| `ServerPort` | Local callback port | `3333` |
| `ServerCallbackRoute` | Callback path without the leading slash | `callback` |
| `HttpResponseSuccess` | HTML shown in the browser after success | Built-in success page |
| `HttpResponseFailure` | HTML shown in the browser after failure | Built-in failure page |

The default constructor of `UAuthorizationFlowParams` builds `RedirectURL` from the default port and route. If you change `ServerPort` or `ServerCallbackRoute`, verify that `RedirectURL` matches the value registered with the provider.

## Blueprint usage

1. Get the **OAuth++ SubSystem**.
2. Construct a provider-specific parameter object.
3. Set `ClientID`, `ClientSecret` and `Scope`.
4. Keep the object in a Blueprint variable until the callback.
5. Call **Login**.
6. Bind the success delegate (`AccessToken`) and failure delegate (`LoginErrorCode`, `LoginError`).

The existing Blueprint example is embedded below:

<iframe src="https://blueprintue.com/render/qpb2w1fk/" scrolling="no" allowfullscreen width="100%" height=600></iframe>

## C++ usage

```cpp
#include "OAuthPP_SubSystem.h"
#include "Flow/External/GoogleAuthorizationFlow.h"

UOAuthPP_SubSystem* OAuth = GEngine->GetEngineSubsystem<UOAuthPP_SubSystem>();
UGoogleAuthorizationFlowParams* Params = NewObject<UGoogleAuthorizationFlowParams>(this);
Params->ClientID = TEXT("YOUR_CLIENT_ID");
Params->ClientSecret = TEXT("YOUR_CLIENT_SECRET");
Params->Scope = TEXT("openid profile email");

FLoginSuccess OnSuccess;
OnSuccess.BindDynamic(this, &UMyClass::HandleLoginSuccess);

FLoginFailed OnFailure;
OnFailure.BindDynamic(this, &UMyClass::HandleLoginFailure);

OAuth->Login(Params, OnSuccess, OnFailure);
```

Keep a `UPROPERTY()` reference to `Params` until the callback completes.

## Callback URL details

The default callback is:

```text
http://localhost:3333/callback
```

The plugin binds a GET route on `ServerPort` and `ServerCallbackRoute`. It accepts:

- `code`: the authorization code.
- `state`: compared with the flow's state value when present.
- `error`: an OAuth error code.

If the provider returns an error, the failure delegate receives HTTP status `400` and the provider's error string.

## Success and failure

The success delegate fires when:

- The callback contains a `code`.
- The token exchange request completes.
- The response is a 2xx HTTP status.
- The response body is valid JSON with an `access_token` string.

The failure delegate fires when:

- The callback contains an `error`.
- The state does not match (when a state value is present).
- The callback is missing `code`.
- The token exchange returns a non-2xx response.

A provider returning a valid ID token but no `access_token` is a failure case for the built-in parser.

## Security notes

- The system browser is preferred over an embedded browser because users can inspect the address bar and the browser can share corporate SSO sessions.
- The built-in flow does not implement PKCE.
- A client secret in a game is extractable. Do not treat it as confidential.
- The loopback callback can be observed by another process on the same machine. PKCE and a random port reduce this risk; OAuth++ does not provide either by default.
- The plugin does not validate ID tokens or token signatures.
- Use the exact redirect URI and HTTPS for any non-loopback redirect.
- Do not log tokens or authorization codes.

## Troubleshooting

See [Troubleshooting](../common_issues.html) for the full list. Common external-flow failures:

- `redirect_uri_mismatch`: provider URI differs from `RedirectURL`.
- Port 3333 in use: another process is listening, or a previous login did not stop the server.
- Browser never opens: `LaunchURL` failed, the platform has no default browser, or the process is sandboxed.
- Callback never arrives: firewall, proxy, browser blocking localhost, or the provider rejected the redirect.
- Token exchange fails: wrong client secret, wrong token endpoint, PKCE required, or TLS trust problem.
- No `access_token`: provider returned only an ID token or a non-standard response.
