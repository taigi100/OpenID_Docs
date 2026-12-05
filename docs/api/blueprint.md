---
title: Blueprint API
layout: default
parent: API Reference
nav_order: 1
description: >-
  OAuth++ Blueprint API for Unreal Engine: Get OAuth++ SubSystem, Login,
  provider parameter classes, success and failure delegates, browser widget and
  the default Authorization header helper.
---

# Blueprint API

OAuth++ is exposed to Blueprint through an engine subsystem, constructable parameter objects, dynamic delegates, a function library and a browser widget.

## Get the subsystem

Node: **Get OAuth++ SubSystem**

Class: `UOAuthPP_SubSystem` (engine subsystem)

The subsystem is available after the engine is initialized. It is not a world subsystem, so it does not depend on the current map.

## Login

Node: **Login** (category `OAuth++`)

| Pin | Type | Direction | Description |
| --- | --- | --- | --- |
| `Parameters` | `UFlowParams` object reference | Input | Provider-specific parameter object. |
| `LoginSuccessDelegate` | `FLoginSuccess` | Input | Called with `AccessToken` on success. |
| `LoginFailureDelegate` | `FLoginFailed` | Input | Called with `LoginErrorCode` and `LoginError` on failure. |

The node returns no value. If the parameter class is not recognized, no flow starts and neither delegate fires.

### Success event

Create a custom event with one `String` parameter and bind it to `LoginSuccessDelegate`.

The string is the access token. It is not an ID token, refresh token or JSON response.

### Failure event

Create a custom event with an `Integer` and a `String` parameter and bind it to `LoginFailureDelegate`.

The integer is usually an HTTP status code. The string is the provider error or a plugin message.

## Common parameter fields

`UFlowParams` is the base class for all parameter objects.

| Property | Blueprint access | Type | Default | Notes |
| --- | --- | --- | --- | --- |
| `LoginUrl` | Read/write, expose on spawn | String | Empty or provider default | Provider authorization endpoint. |
| `RedirectURL` | Read-only, advanced, expose on spawn | String | `http://localhost:3333/callback` for authorization-code params | Must match the provider registration. |
| `ClientID` | Read/write, expose on spawn | String | Empty | OAuth client ID. |
| `Scope` | Read/write, expose on spawn | String | Empty | Space-separated scopes. |
| `ResponseType` | Read-only, advanced, expose on spawn | String | Provider-specific | `code` for external authorization-code flows. |

`UAuthorizationFlowParams` adds fields for the external authorization-code flow:

| Property | Blueprint access | Type | Default | Notes |
| --- | --- | --- | --- | --- |
| `ClientSecret` | Read/write, expose on spawn | String | Empty | Secret from the provider. Not confidential in a shipped game. |
| `TokenExchangeUrl` | Read/write, expose on spawn | String | Provider default | Provider token endpoint. |
| `ServerPort` | Read/write, expose on spawn | Integer | `3333` | Local callback port. |
| `ServerCallbackRoute` | Read/write, expose on spawn | String | `callback` | Callback path without the leading slash. |
| `HttpResponseSuccess` | Read/write, expose on spawn | String | Built-in HTML | Page shown in the browser after success. |
| `HttpResponseFailure` | Read/write, expose on spawn | String | Built-in HTML | Page shown after failure. |

If you change `ServerPort` or `ServerCallbackRoute`, verify that `RedirectURL` still matches what the provider expects. The constructor initializes `RedirectURL` from the default values.

## Provider parameter classes

### `UGoogleAuthorizationFlowParams`

| Field | Default |
| --- | --- |
| `LoginUrl` | `https://accounts.google.com/o/oauth2/auth` |
| `TokenExchangeUrl` | `https://accounts.google.com/o/oauth2/token` |
| `ResponseType` | `code` |
| `RedirectURL` | `http://localhost:3333/callback` |

Use for Google. Also usable as the standard authorization-code compatibility class for other providers by overriding the endpoints.

### `UFacebookAuthorizationFlowParams`

| Field | Default |
| --- | --- |
| `LoginUrl` | `https://www.facebook.com/v18.0/dialog/oauth` |
| `TokenExchangeUrl` | `https://graph.facebook.com/v18.0/oauth/access_token` |
| `RedirectURL` | `http://localhost:3333/callback` |

The Facebook token exchange uses a GET request with query parameters.

### `UTwitchAuthorizationFlowParams`

| Field | Default |
| --- | --- |
| `LoginUrl` | `https://id.twitch.tv/oauth2/authorize` |
| `TokenExchangeUrl` | `https://id.twitch.tv/oauth2/token` |
| `ResponseType` | `code` |
| `RedirectURL` | `http://localhost:3333/callback` |

### `UImplicitFlowParams`

Adds:

| Property | Blueprint access | Type | Notes |
| --- | --- | --- | --- |
| `Browser` | Read/write, expose on spawn | `UOAuthPP_WebBrowser` object reference | The embedded browser widget instance. |

### `UFacebookImplicitFlowParams`

| Field | Default |
| --- | --- |
| `LoginUrl` | `https://www.facebook.com/v18.0/dialog/oauth` |
| `ResponseType` | `token` |
| `RedirectURL` | `https://www.facebook.com/connect/login_success.html` |

### `UTwitchImplicitFlowParams`

| Field | Default |
| --- | --- |
| `LoginUrl` | `https://id.twitch.tv/oauth2/authorize` |
| `ResponseType` | `token` |
| `RedirectURL` | `https://www.twitch.tv/oauth2/callback` |

## Constructing a parameter object

Use **Construct Object from Class** with the provider-specific class. The `ExposeOnSpawn` properties can be set on the node. If your Blueprint version does not expose a read-only property on the node, construct the object first and set the writable fields afterward.

Keep the constructed object in a Blueprint variable until the login callback completes. A local variable that goes out of scope can be garbage-collected while the native flow still holds state.

## Web browser widget

Widget: **OAuth++ Web Browser**

Class: `UOAuthPP_WebBrowser`

| Function/property | Type | Description |
| --- | --- | --- |
| `LoadURL` | Function | Load a URL in the embedded browser. |
| `ExecuteJavascript` | Function | Execute JavaScript in the current page. |
| `GetUrl` | Function | Return the current URL. |
| `ClearCache` | Function | Delete browser cookies. |
| `GoBack` | Function | Navigate back if possible. |
| `GoForward` | Function | Navigate forward if possible. |
| `OnUrlChanged` | Event | Broadcasts the new URL. |
| `OnPageLoaded` | Event | Broadcasts when a page finishes loading. |

The widget is intended for the embedded implicit flow. It is not required for the external browser flow.

## Default authorization header

Node: **Add Default Authorization Header** (category `OAuth++|ADVANCED`)

Class: `UOAuthPP_BPLibrary`

| Pin | Type | Description |
| --- | --- | --- |
| `Token` | String | Access token. |

Effect: adds `Authorization: Bearer <Token>` to all future requests made through Unreal's HTTP module.

The function has no return value and no error result. Passing an empty string sets an empty value rather than reliably removing the header. Prefer per-request headers. See [Calling Authenticated APIs](../third_party_apis.html).

## Complete Blueprint flow

1. **Get OAuth++ SubSystem**.
2. **Construct Object from Class** with `UGoogleAuthorizationFlowParams` (or another provider class).
3. Set `ClientID`, `ClientSecret`, `Scope`, and endpoints if needed.
4. Store the object in a variable.
5. Create success and failure custom events.
6. Call **Login**.
7. On success, store the access token in memory and use it in HTTP requests.
8. On failure, display a retry path and log the error code/message.

Existing examples:

- [External browser Blueprint example](https://blueprintue.com/render/qpb2w1fk/)
- [Embedded browser Blueprint example](https://blueprintue.com/render/9_hqms1p/)

## Pitfalls

- A plain `UAuthorizationFlowParams` object does not start a flow. Use a provider-specific class.
- A `UFlowParams` subclass that is not in the dispatch list will not start a flow.
- A temporary parameter object can be garbage-collected before the callback.
- `RedirectURL` is read-only in Blueprint. If you change the port, verify the URI.
- The success delegate does not mean the token was validated.
- The global default header affects all HTTP requests and is difficult to remove.
- Embedded browser support depends on the platform and provider.

## Related pages

- [C++ API](cpp.html)
- [API Reference overview](../api_reference.html)
- [Getting Started](../getting_started.html)
- [Troubleshooting](../common_issues.html)
