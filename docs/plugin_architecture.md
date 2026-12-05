---
layout: default
title: Plugin Architecture
parent: API Reference
nav_order: 3
description: >-
  How OAuth++ is structured inside Unreal Engine: the engine subsystem, flow
  interface, provider parameter classes, dispatch, callback server, token
  exchange and how to add a custom provider without modifying the plugin.
---

# Plugin Architecture

OAuth++ is a runtime Unreal Engine plugin with three layers:

1. **Public parameter objects** that describe a login.
2. **A subsystem** that selects a native flow from the parameter class.
3. **Native flow implementations** that open the browser, run the callback server and exchange the code for a token.

Understanding the dispatch is important because OAuth++ does not expose a runtime provider registry. A provider works only if its parameter class matches a flow branch or you extend the plugin.

## Runtime structure

```text
UOAuthPP_SubSystem (UEngineSubsystem)
└── Login(UFlowParams*)
    ├── UGoogleAuthorizationFlowParams      -> FGoogleAuthorizationFlow
    ├── UFacebookAuthorizationFlowParams    -> FFacebookAuthorizationFlow
    ├── UTwitchAuthorizationFlowParams      -> FTwitchAuthorizationFlow
    ├── UTwitchImplicitFlowParams           -> FTwitchImplicitFlow
    └── UFacebookImplicitFlowParams         -> FFacebookImplicitFlow

FAuthorizationFlow (external authorization code)
├── Local HTTP callback server (Unreal HTTPServer)
├── System browser launch (FPlatformProcess::LaunchURL)
├── Token exchange request (Unreal HTTP)
└── JSON access_token parsing

FImplicitFlow (embedded implicit)
├── UOAuthPP_WebBrowser widget
├── OnUrlChanged callback
└── Access token extraction from the URL
```

## Public files

The public headers are under the plugin's `Source/OAuthPP/Public` tree:

| File | Purpose |
| --- | --- |
| `OAuthPP_SubSystem.h` | Engine subsystem and `Login`. |
| `OAuthPP_BPLibrary.h` | Global authorization header helper and C++ URL/token helpers. |
| `OAuthPP_Defines.h` | Delegate declarations, log category and constants. |
| `Flow/Flow.h` | `UFlowParams` and the `FFlow` interface. |
| `Flow/External/AuthorizationFlow.h` | External authorization-code parameters and flow. |
| `Flow/External/GoogleAuthorizationFlow.h` | Google defaults. |
| `Flow/External/FacebookAuthorizationFlow.h` | Facebook defaults and token URL override. |
| `Flow/External/TwitchAuthorizationFlow.h` | Twitch defaults and token content override. |
| `Flow/Embedded/ImplicitFlow.h` | Embedded implicit parameters and flow. |
| `Flow/Embedded/FacebookImplicitFlow.h` | Facebook implicit defaults. |
| `Flow/Embedded/TwitchImplicitFlow.h` | Twitch implicit defaults. |
| `OAuthPP_WebBrowser.h` | Embedded browser widget. |

Private implementation files are not a public API and may change.

## Parameter objects

`UFlowParams` is a `UObject` with `BlueprintType`. The first five fields describe the authorization request:

- `LoginUrl`
- `RedirectURL`
- `ClientID`
- `Scope`
- `ResponseType`

`UAuthorizationFlowParams` adds the token exchange and local server fields:

- `ClientSecret`
- `TokenExchangeUrl`
- `ServerPort`
- `ServerCallbackRoute`
- `HttpResponseSuccess`
- `HttpResponseFailure`

The constructor initializes `RedirectURL` from the default port and route. Changing the port or route after construction requires updating `RedirectURL` consistently.

`UImplicitFlowParams` adds the browser widget pointer and the URL-change callback used by the embedded flow.

## Flow dispatch

`UOAuthPP_SubSystem::Login` uses `Cast<T>` checks in a fixed order. The current order for external flows is:

1. `UFacebookAuthorizationFlowParams`
2. `UGoogleAuthorizationFlowParams`
3. `UTwitchAuthorizationFlowParams`

Then the embedded flows:

4. `UTwitchImplicitFlowParams`
5. `UFacebookImplicitFlowParams`

Because the checks use `Cast`, a subclass of one of these classes matches the same branch. That is the basis for the no-source-change custom provider pattern:

```cpp
UCLASS(BlueprintType, Blueprintable)
class MYGAME_API UMyOidcFlowParams : public UGoogleAuthorizationFlowParams
{
    GENERATED_BODY()

public:
    UMyOidcFlowParams()
    {
        LoginUrl = TEXT("https://id.example.com/oauth2/authorize");
        TokenExchangeUrl = TEXT("https://id.example.com/oauth2/token");
        ResponseType = TEXT("code");
        Scope = TEXT("openid profile email");
    }
};
```

`UMyOidcFlowParams` is a `UGoogleAuthorizationFlowParams`, so `Login` selects `FGoogleAuthorizationFlow`.

A plain `UAuthorizationFlowParams` is **not** in the dispatch list. Constructing it and calling `Login` does nothing.

## External flow internals

`FAuthorizationFlow`:

- Builds the authorization URL with `client_id`, `redirect_uri`, `scope`, `response_type` and `state`.
- Launches the system browser with `FPlatformProcess::LaunchURL`.
- Starts an HTTP server on `ServerPort` and binds a GET route at `ServerCallbackRoute`.
- Handles `error`, `state` and `code` query parameters.
- Sends the token exchange request.
- Parses the JSON response and reads `access_token`.
- Calls the success or failure delegate.
- Stops the server.

Provider subclasses customize the token URL and, for Google and Twitch, the token request content.

## Embedded flow internals

`FImplicitFlow`:

- Builds the authorization URL with `response_type=token`.
- Calls `LoadURL` on the `UOAuthPP_WebBrowser`.
- Binds to `OnUrlChanged`.
- Reads `access_token` from the URL when it appears.
- Calls the success or failure delegate.

It does not use the local HTTP callback server and does not exchange a code.

## Adding a provider

### Option 1: No plugin source changes

Subclass `UGoogleAuthorizationFlowParams` and set the provider endpoints in the constructor. This works when the provider accepts the standard authorization-code form request and returns JSON `access_token`.

Limitations:

- No PKCE.
- No `scope` in the token request.
- No ID-token validation.
- No refresh or logout.
- No guarantee that the provider's client policy accepts the request shape.

### Option 2: Extend the plugin source

To add a genuinely new flow:

1. Create a `UFlowParams` subclass for the provider.
2. Create an `FFlow` subclass or derive from `FAuthorizationFlow`.
3. Add the new class to `UOAuthPP_SubSystem::Login`.
4. Add the header to the subsystem's includes.
5. Rebuild the plugin for your engine version.
6. Re-apply the change after plugin updates.

This is a source-level extension, not a stable plugin API. The plugin author should be consulted before maintaining a fork.

### Option 3: Use a backend

If the provider requires PKCE, client assertions, PAR, mTLS, DPoP, ID-token validation, refresh or logout, do not extend the client flow. Use a backend-for-frontend and let the game use a short-lived session token.

## Design constraints

- `FFlow` is a native class, not a `UObject`. It is not garbage-collected.
- The flow holds raw pointers to parameter objects. Keep those objects alive.
- The subsystem keeps flows in an array.
- The callback server uses Unreal's HTTP server module and a fixed port by default.
- The plugin does not expose the raw token response or ID token.
- Provider dispatch is compile-time code, not a runtime registry.

## Related pages

- [C++ API](api/cpp.html)
- [Custom OpenID Connect Providers](providers/custom-oidc.html)
- [Security Guide](security.html)
- [Troubleshooting](common_issues.html)
