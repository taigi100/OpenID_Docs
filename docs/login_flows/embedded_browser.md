---
layout: default
title: Embedded Browser
parent: Login Flows
nav_order: 2
description: >-
  How the OAuth++ embedded browser flow works in Unreal Engine, which providers
  support it, why it is less secure than the system browser, and when not to
  use it.
---

# Embedded Browser Flow

The embedded browser flow uses Epic's `WebBrowserWidget` plugin to render the identity provider's login page inside the game. OAuth++ provides `UOAuthPP_WebBrowser`, a widget wrapper around `SWebBrowser`, for this flow.

{: .warning }
The embedded browser flow is less secure than the external browser flow. It is also blocked by some providers. Use it only for Facebook or Twitch legacy integrations, or when the provider explicitly permits embedded login.

## How it works

```mermaid
sequenceDiagram
    participant Game as Unreal Engine game
    participant Browser as OAuth++ Web Browser widget
    participant IdP as Identity provider

    Game->>Browser: Load authorization URL
    Browser->>IdP: Authorization request
    IdP->>Browser: Login and consent
    Browser->>Browser: Redirect with token in URL fragment
    Browser->>Game: OnUrlChanged
    Game->>Game: Read access_token from URL
    Game->>Game: Success delegate
```

The embedded flow uses the implicit flow (`response_type=token`) for Facebook and Twitch. The token is returned in the URL fragment. OAuth++ reads it from the browser URL through its `OnUrlChanged` handler.

## Supported built-in flows

| Parameter class | Provider | Response type |
| --- | --- | --- |
| `UFacebookImplicitFlowParams` | Facebook | `token` |
| `UTwitchImplicitFlowParams` | Twitch | `token` |

Google is not supported for embedded login. Google blocks OAuth requests from embedded browsers.

## Widget setup

1. Create a Widget Blueprint.
2. Add the **OAuth++ Web Browser** widget from the palette.
3. Set the widget's size and visibility.
4. Construct `UFacebookImplicitFlowParams` or `UTwitchImplicitFlowParams`.
5. Assign the browser widget to the `Browser` property.
6. Keep the parameter object and widget alive until the callback.
7. Call **Login**.

The browser widget exposes:

| Function/property | Purpose |
| --- | --- |
| `LoadURL(FString NewURL)` | Load a URL. |
| `ExecuteJavascript(FString ScriptText)` | Run JavaScript in the page. |
| `GetUrl()` | Get the current URL. |
| `ClearCache()` | Delete browser cookies. |
| `GoBack()` / `GoForward()` | Navigate history. |
| `OnUrlChanged` | Broadcasts when the URL changes. |
| `OnPageLoaded` | Broadcasts when the page loads. |

The existing Blueprint example is embedded below:

<iframe src="https://blueprintue.com/render/9_hqms1p/" scrolling="no" allowfullscreen width="100%" height=600></iframe>

## C++ usage

```cpp
#include "OAuthPP_SubSystem.h"
#include "Flow/Embedded/TwitchImplicitFlow.h"

UOAuthPP_SubSystem* OAuth = GEngine->GetEngineSubsystem<UOAuthPP_SubSystem>();
UTwitchImplicitFlowParams* Params = NewObject<UTwitchImplicitFlowParams>(this);
Params->ClientID = TEXT("YOUR_TWITCH_CLIENT_ID");
Params->Scope = TEXT("user:read:email");
Params->Browser = MyOAuthWebBrowser; // UOAuthPP_WebBrowser* owned by a widget

FLoginSuccess OnSuccess;
OnSuccess.BindDynamic(this, &UMyClass::HandleLoginSuccess);

FLoginFailed OnFailure;
OnFailure.BindDynamic(this, &UMyClass::HandleLoginFailure);

OAuth->Login(Params, OnSuccess, OnFailure);
```

The widget must be created and added to the viewport before login. Keep a `UPROPERTY()` reference to it.

## Limitations of the implicit flow

The implicit flow is deprecated for new OAuth deployments because:

- The access token is exposed in the URL fragment and browser history.
- It cannot use a client secret or PKCE in the same way as the authorization-code flow.
- It does not provide a refresh token.
- It has weaker protection against token leakage.

OAuth++ uses it only for the embedded Facebook and Twitch flows. Do not add new implicit-flow integrations.

## Embedded browser risks

- **Phishing**: users cannot easily verify the URL in an in-game browser. A malicious or compromised page can imitate the provider.
- **SSO**: the embedded browser may not share the corporate browser session, so users may have to enter credentials again. Some enterprise policies block embedded browsers entirely.
- **Provider blocks**: Google and some enterprise providers reject OAuth from embedded browsers.
- **Platform support**: `WebBrowserWidget` support varies by platform. Verify the target platform and packaged build.
- **Cookie/cache behavior**: clearing cache deletes cookies for the embedded browser and may sign the user out of unrelated sessions.
- **Input/focus**: embedded browser input can conflict with game input modes and controller navigation.

## When not to use it

Do not use the embedded browser:

- For Google.
- For a corporate SSO deployment where the provider requires a system browser or device trust.
- For a production flow that needs PKCE, refresh or logout.
- On a platform where `WebBrowserWidget` is unavailable or untested.
- When the provider's terms prohibit embedded browsers.

Use the [external browser flow](external_browser.html) instead.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| Page is blank | The widget is not in the viewport, `ClientID` is empty, or the URL failed to load. |
| Login page loads but nothing happens after login | The provider did not redirect to the expected URL, or the token is not in the fragment. |
| White page after login | The flow did not recognize the redirect; inspect the URL and provider behavior. |
| Provider says embedded browser is not allowed | Use the system browser. Google and some enterprise providers block embedded OAuth. |
| Browser input does not work | Check input mode, focus and widget visibility. |
| Cookies persist between users | Call `ClearCache()` or delete the web cache, and verify the behavior on the target platform. |

## Security notes

- Prefer the external browser.
- Do not use the embedded browser for credentials you would not enter into an in-game page.
- Treat the token as a bearer token and do not log it.
- Use the minimum scopes.
- Do not use the implicit flow for new work.
- Verify provider support and platform support before shipping.
