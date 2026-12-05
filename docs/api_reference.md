---
title: API Reference
layout: default
nav_order: 12
has_children: true
description: >-
  OAuth++ public API reference for Unreal Engine Blueprint and C++. Subsystem,
  parameter classes, delegates, web browser widget, helper library, provider
  defaults and integration limits.
---

# API Reference

This reference is based on the OAuth++ 1.0.0 public headers. It covers the interfaces a game is expected to call. Internal flow classes, private members and implementation details are not part of the stable API.

{: .warning }
OAuth++ is marked as a beta plugin on Fab. Treat the public API as subject to change between releases and re-test after upgrading. If a signature in your installed version differs from this page, the installed header is authoritative.

## Public interfaces at a glance

| Interface | Type | Purpose |
| --- | --- | --- |
| `UOAuthPP_SubSystem` | Engine subsystem | Starts a login and selects the flow from the parameter class. |
| `UFlowParams` | UObject | Base login parameters: login URL, redirect URL, client ID, scope, response type. |
| `UAuthorizationFlowParams` | UObject | External authorization-code parameters: client secret, token endpoint, port, route, HTML templates. |
| `UGoogleAuthorizationFlowParams` | UObject | Google authorization-code defaults. Also used as the standard-flow compatibility class. |
| `UFacebookAuthorizationFlowParams` | UObject | Facebook authorization-code defaults. |
| `UTwitchAuthorizationFlowParams` | UObject | Twitch authorization-code defaults. |
| `UImplicitFlowParams` | UObject | Embedded-browser implicit-flow base parameters. |
| `UFacebookImplicitFlowParams` | UObject | Facebook embedded implicit-flow defaults. |
| `UTwitchImplicitFlowParams` | UObject | Twitch embedded implicit-flow defaults. |
| `UOAuthPP_WebBrowser` | UMG widget | Embedded browser wrapper used by the implicit flow. |
| `UOAuthPP_BPLibrary` | Blueprint function library | Global `Authorization` header helper. |
| `FLoginSuccess` | Dynamic delegate | Receives `AccessToken`. |
| `FLoginFailed` | Dynamic delegate | Receives `LoginErrorCode` and `LoginError`. |

## Delegates

```cpp
DECLARE_DYNAMIC_DELEGATE_OneParam(FLoginSuccess, FString, AccessToken);
DECLARE_DYNAMIC_DELEGATE_TwoParams(FLoginFailed, int32, LoginErrorCode, FString, LoginError);
```

| Delegate | Parameters | Meaning |
| --- | --- | --- |
| `FLoginSuccess` | `FString AccessToken` | The token exchange completed and a JSON `access_token` was found. |
| `FLoginFailed` | `int32 LoginErrorCode`, `FString LoginError` | The flow failed. The code is often an HTTP status; the message is a provider error or plugin message. |

The delegates are dynamic delegates, so Blueprint events must be `UFUNCTION()` and C++ handlers must be `UFUNCTION()` for `BindDynamic`.

## Login selection

`UOAuthPP_SubSystem::Login` does not take a flow enum. It inspects the parameter object's class:

| Parameter class (or subclass) | Selected flow |
| --- | --- |
| `UFacebookAuthorizationFlowParams` | Facebook external authorization code |
| `UGoogleAuthorizationFlowParams` | Google external authorization code |
| `UTwitchAuthorizationFlowParams` | Twitch external authorization code |
| `UTwitchImplicitFlowParams` | Twitch embedded implicit |
| `UFacebookImplicitFlowParams` | Facebook embedded implicit |

A plain `UAuthorizationFlowParams` object is **not** selected by the built-in dispatch. A plain `UFlowParams` object is also not selected. If no dispatch branch matches, the call returns without starting a flow and without invoking either delegate.

To add a provider without modifying the plugin, subclass `UGoogleAuthorizationFlowParams` and set the provider endpoints in the constructor. The subclass still matches the Google branch. See [Custom OpenID Connect Providers](providers/custom-oidc.html).

## Include paths

```cpp
#include "OAuthPP_SubSystem.h"
#include "OAuthPP_BPLibrary.h"
#include "Flow/Flow.h"
#include "Flow/External/GoogleAuthorizationFlow.h"
#include "Flow/External/FacebookAuthorizationFlow.h"
#include "Flow/External/TwitchAuthorizationFlow.h"
#include "Flow/Embedded/FacebookImplicitFlow.h"
#include "Flow/Embedded/TwitchImplicitFlow.h"
#include "OAuthPP_WebBrowser.h"
```

Add `"OAuthPP"` to the module dependencies in `Build.cs`.

## Engine and platform metadata

The local 1.0.0 `OAuthPP.uplugin` inspected for this documentation declares:

- Engine version: `5.8`
- Supported target platforms: `Win64`, `Android`
- Plugin dependency: `WebBrowserWidget`
- Module: `OAuthPP`, runtime, `PreLoadingScreen`
- Beta: `true`

The Fab listing currently advertises UE 5.1 through UE 5.8 and Windows/Android platforms. These two sources are not identical. macOS and Linux are not declared in the metadata inspected, so do not assume support without verification. Verify the package metadata for the version you install before relying on a specific engine or platform.

## What is not in the public API

- Logout, token revocation, refresh or silent renewal.
- ID-token access or validation.
- Token expiry, scopes, audience or token type.
- PKCE parameters.
- Device authorization grant.
- A generic provider registry or runtime provider registration.
- Secure token storage.
- A backend or server-side token exchange.

## Pages

- [Blueprint API](api/blueprint.html)
- [C++ API](api/cpp.html)
- [Plugin Architecture](plugin_architecture.html)

## Related pages

- [Getting Started](getting_started.html)
- [Choosing a Login Flow](choose_flow.html)
- [Security Guide](security.html)
- [Troubleshooting](common_issues.html)
