---
title: Facebook Authentication in Unreal Engine
layout: default
parent: Providers
nav_order: 2
description: >-
  Configure Facebook Login in Unreal Engine with OAuth++. Covers Facebook app
  setup, redirect URIs, external and embedded flows, Graph API calls, long-lived
  tokens, troubleshooting and security limitations.
---

# Facebook Authentication in Unreal Engine

OAuth++ has built-in Facebook authorization-code and embedded-browser flows. The existing documentation lists both as tested.

Facebook Login is OAuth 2.0-based but is not a full OpenID Connect provider. It does not return an OIDC ID token in the same way as enterprise providers. OAuth++ returns the Facebook access token; use the Graph API for user data.

## Prerequisites

- A Facebook developer account.
- A Facebook app with the **Facebook Login** product added.
- A platform configured for the app (website or desktop as appropriate).
- OAuth++ enabled in the Unreal Engine project.
- A system browser for the recommended external flow.

## Facebook app setup

1. Open [Facebook for Developers](https://developers.facebook.com/).
2. Create an app.
3. Add the **Facebook Login** product.
4. Open **Facebook Login > Settings**.
5. Enable **Client OAuth Login**.
6. For the external browser flow, add `http://localhost:3333/callback` to the valid OAuth redirect URIs if Facebook allows the loopback URI for your app type.
7. If you use the embedded browser flow, review the embedded browser settings and the redirect URI used by `UFacebookImplicitFlowParams`: `https://www.facebook.com/connect/login_success.html`.
8. Copy the app ID and app secret.

Facebook's documentation:

- [Facebook Login overview](https://developers.facebook.com/docs/facebook-login/overview)
- [Manually build a login flow](https://developers.facebook.com/docs/facebook-login/guides/advanced/manual-flow)
- [Register your app](https://developers.facebook.com/docs/development/create-an-app)

{: .warning }
Facebook changes app requirements, review processes and redirect URI rules regularly. Confirm the current requirements in the Facebook developer dashboard. The redirect URI and app-mode requirements are common sources of failure.

## Built-in defaults

### External authorization-code flow

Class: `UFacebookAuthorizationFlowParams`.

| Setting | Default value |
| --- | --- |
| `LoginUrl` | `https://www.facebook.com/v18.0/dialog/oauth` |
| `TokenExchangeUrl` | `https://graph.facebook.com/v18.0/oauth/access_token` |
| `RedirectURL` | `http://localhost:3333/callback` |
| `ServerPort` | `3333` |
| `ServerCallbackRoute` | `callback` |

The Facebook external flow uses a `GET` token request with the client ID, client secret, redirect URI and code in the query string. This is the implementation in the public plugin interface. It is not the same request shape as Google or Twitch.

### Embedded implicit flow

Class: `UFacebookImplicitFlowParams`.

| Setting | Default value |
| --- | --- |
| `LoginUrl` | `https://www.facebook.com/v18.0/dialog/oauth` |
| `ResponseType` | `token` |
| `RedirectURL` | `https://www.facebook.com/connect/login_success.html` |
| `Browser` | A `UOAuthPP_WebBrowser` widget instance |

The embedded flow reads the access token from the browser URL after the redirect. It does not exchange an authorization code.

## Choosing the flow

| Requirement | Recommendation |
| --- | --- |
| Desktop login with a system browser | External authorization-code flow. |
| A provider page inside the game UI | Embedded implicit flow only if you accept the security and UX trade-offs. |
| OpenID Connect identity claims | Facebook is not the right provider for OIDC claims; use the Graph API or a different identity provider. |
| Long-lived access | Exchange the short-lived token for a long-lived token, or use a backend. OAuth++ does not do this automatically. |

See [Choosing a Login Flow](../choose_flow.html) and [Login Flows](../login_flows/login_flows.html).

## Blueprint integration

1. Get the **OAuth++ SubSystem**.
2. Construct `UFacebookAuthorizationFlowParams` for the external flow, or `UFacebookImplicitFlowParams` for the embedded flow.
3. Set `ClientID`, `ClientSecret` (external only), `Scope` and the callback settings.
4. For the embedded flow, assign a `UOAuthPP_WebBrowser` widget.
5. Keep the parameter object alive.
6. Call **Login**.

Example scopes:

```text
public_profile email
```

Request only the permissions your app actually uses. Facebook may reject login or require app review for advanced permissions.

## C++ integration

```cpp
#include "OAuthPP_SubSystem.h"
#include "Flow/External/FacebookAuthorizationFlow.h"

UOAuthPP_SubSystem* OAuth = GEngine->GetEngineSubsystem<UOAuthPP_SubSystem>();
UFacebookAuthorizationFlowParams* Params = NewObject<UFacebookAuthorizationFlowParams>(this);
Params->ClientID = TEXT("YOUR_FACEBOOK_APP_ID");
Params->ClientSecret = TEXT("YOUR_FACEBOOK_APP_SECRET");
Params->Scope = TEXT("public_profile email");

FLoginSuccess OnSuccess;
OnSuccess.BindDynamic(this, &UMyClass::HandleLoginSuccess);

FLoginFailed OnFailure;
OnFailure.BindDynamic(this, &UMyClass::HandleLoginFailure);

OAuth->Login(Params, OnSuccess, OnFailure);
```

## Using the Facebook Graph API

The access token is a bearer token for the Graph API.

```text
GET https://graph.facebook.com/v18.0/me?fields=id,name,email
Authorization: Bearer <access_token>
```

The email field is returned only when the user has a confirmed primary email and the app has the necessary permission. Test users often do not have a primary email configured.

For other Graph API calls, include the permissions in `Scope` and follow Facebook's API versioning. OAuth++ does not wrap the Graph API.

## Long-lived tokens

Facebook offers an exchange from a short-lived user access token to a long-lived user access token. The long-lived token lasts longer but still expires. OAuth++ does not perform this exchange automatically.

If you need it, call the Facebook token endpoint from your backend or from game code that you control:

```text
GET https://graph.facebook.com/v18.0/oauth/access_token
    ?grant_type=fb_exchange_token
    &client_id=<app_id>
    &client_secret=<app_secret>
    &fb_exchange_token=<short_lived_token>
```

See [Long-lived access tokens](https://developers.facebook.com/docs/facebook-login/guides/access-tokens/get-long-lived). Keep the app secret out of shipped clients where possible; a backend is the safer place for this exchange.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| `redirect_uri_mismatch` | The Facebook dashboard redirect URI must match the plugin's redirect URI exactly. |
| Login only works for admins/testers | The app is in development mode. Add test users or switch to live mode after review. |
| Email missing from Graph response | The user has no confirmed primary email or the app lacks the email permission. |
| Embedded browser fails or page scrolls oddly | The embedded browser is limited. Prefer the external browser. |
| Long-lived exchange fails | The short-lived token expired, the app secret is wrong, or the app is restricted. |
| Graph API returns 401/403 | Token expired, missing permission, wrong API version, or app review not completed. |
| `access_denied` | The user cancelled or declined a required permission. |

## Security considerations

- The external flow sends the app secret to Facebook from the client. A secret shipped in a game is extractable. For production, prefer a backend that performs the exchange.
- The embedded flow uses the implicit flow, which is deprecated for new OAuth deployments and exposes the token in the browser URL. Use it only for legacy or low-risk cases.
- Facebook Login is not OIDC. Do not treat a Facebook access token as a verified enterprise identity without validating it server-side.
- Request minimal permissions. Advanced permissions can require app review and can expose more user data.
- Do not log tokens or post them to analytics.
- Keep the Facebook app secret out of source control.

## Known limitations

- No refresh token handling.
- No Facebook token revocation or logout.
- No long-lived token exchange built in.
- No Graph API wrapper.
- No OIDC ID token.
- Embedded flow uses the implicit flow and should not be used for new security-sensitive work.
- Facebook API versions and app review requirements change; the built-in defaults use v18.0 and may need updating for your app.

## Official Facebook documentation

- [Facebook Login](https://developers.facebook.com/docs/facebook-login/)
- [Manually Build a Login Flow](https://developers.facebook.com/docs/facebook-login/guides/advanced/manual-flow)
- [Access tokens](https://developers.facebook.com/docs/facebook-login/guides/access-tokens)
- [Long-lived tokens](https://developers.facebook.com/docs/facebook-login/guides/access-tokens/get-long-lived)
