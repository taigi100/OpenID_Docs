---
layout: default
title: Login Flows
nav_order: 6
has_children: true
description: >-
  OAuth++ login flows for Unreal Engine. Compare the recommended system-browser
  authorization-code flow with the embedded-browser flow, including security,
  platform and provider limitations.
---

# Login Flows

OAuth++ exposes two browser-based login flows:

1. [External Browser](external_browser.html): the recommended system-browser authorization-code flow.
2. [Embedded Browser](embedded_browser.html): an in-game browser flow for the providers that still support it.

The flow is selected by the parameter class you pass to `UOAuthPP_SubSystem::Login`, not by a separate "flow" enum.

| Parameter class | Flow | Browser |
| --- | --- | --- |
| `UGoogleAuthorizationFlowParams` | Authorization code | System browser |
| `UFacebookAuthorizationFlowParams` | Authorization code | System browser |
| `UTwitchAuthorizationFlowParams` | Authorization code | System browser |
| `UFacebookImplicitFlowParams` | Implicit | Embedded `UOAuthPP_WebBrowser` |
| `UTwitchImplicitFlowParams` | Implicit | Embedded `UOAuthPP_WebBrowser` |

## Which flow should I use?

Use the **external browser** flow for Google, Facebook, Twitch and any custom authorization-code provider where the system browser is available. It is the flow recommended by the existing OAuth++ documentation and the safest of the two options.

Use the **embedded browser** flow only when:

- The provider is Facebook or Twitch and explicitly allows embedded login.
- You have a legacy integration that already depends on it.
- You accept the security and UX trade-offs.

Do not use the embedded browser for Google. Google blocks OAuth requests from embedded browsers.

## What both flows have in common

- The plugin builds the authorization URL.
- The user authenticates with the identity provider.
- The plugin receives an access token.
- The success delegate receives the token as an `FString`.
- The plugin does not validate the token or return an ID token.
- The plugin does not refresh, revoke or log out the token.

## What neither flow provides

- PKCE.
- ID-token validation.
- Refresh tokens or silent renewal.
- Logout or revocation.
- Secure token storage.
- A backend or server-side token exchange.
- Device-code login for consoles or TVs.

For production security requirements, read [Choosing a Login Flow](../choose_flow.html) and the [Security Guide](../security.html).

## Backend-assisted login

If your provider or security review requires PKCE, a non-extractable client secret, ID-token validation or refresh, move the token exchange to a backend. The game can still open a browser, but the backend should own the authorization-code exchange and give the game a short-lived session token.

OAuth++ does not provide a backend. It can be used for the client-side browser/callback part of a prototype, but do not treat the client-side token exchange as a security boundary.
