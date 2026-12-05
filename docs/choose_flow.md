---
title: Choosing a Login Flow
layout: default
nav_order: 4
description: >-
  Choose an OAuth 2.0 or OpenID Connect flow for Unreal Engine. Compare
  authorization code, PKCE, embedded browser, implicit, device code and
  backend-for-frontend options, and see which flows OAuth++ supports.
---

# Choosing a Login Flow

Use this page before configuring a provider. The flow determines whether OAuth++ can handle the login directly or whether you need a backend or a custom C++ flow.

## Short decision tree

```text
Can the identity provider use a system browser and a loopback redirect?
├─ No, the platform has no browser or needs a device code (console, TV)
│  └─ OAuth++ cannot do this flow. Use the device authorization grant with a backend.
└─ Yes
   ├─ Is the client a public client (desktop game, mobile game, shipped binary)?
   │  ├─ Does the provider/security review require PKCE?
   │  │  ├─ Yes
   │  │  │  └─ OAuth++ built-in flow is not sufficient.
   │  │  │     Use a backend-for-frontend or a custom PKCE flow.
   │  │  └─ No
   │  │     └─ The authorization-code flow can be attempted, but a client secret
   │  │        in a game is not confidential. Prefer a backend for production.
   │  └─ Is the provider a built-in OAuth++ provider?
   │     ├─ Google, Facebook or Twitch: use the external browser flow.
   │     └─ Other OIDC provider: try the configuration-compatibility path.
   └─ Is the client a confidential client on a trusted server?
      └─ Use a backend. Do not put a truly confidential secret in the game.
```

## Comparison table

| Flow | OAuth++ support | Public client safe? | Use when | Main limitation |
| --- | --- | --- | --- | --- |
| Authorization code with system browser | Built in for Google, Facebook, Twitch external flows | Not by itself; no PKCE | Desktop login with a provider that accepts the client type and loopback redirect | No PKCE, no ID-token validation, no refresh |
| Authorization code with PKCE | Not implemented in the public API | Yes, when implemented correctly | Native/desktop/mobile apps, security-sensitive deployments | Requires backend or custom flow |
| Authorization code with client secret | Built-in external flow | No; the secret ships with the game | Prototype or internal deployment where the provider and policy allow it | Secret is extractable; not a real confidential client |
| Embedded browser authorization | Built in for Facebook and Twitch | Not recommended | Legacy integrations, provider explicitly permits it | Phishing risk, SSO/cookie limitations, providers block it |
| Implicit flow | Built in for Facebook and Twitch embedded only | No | Do not use for new work | Deprecated; token exposed in URL fragment; OAuth++ cannot read fragments in the system browser |
| Device authorization grant | Not supported | Yes, if implemented correctly | Consoles, TVs, limited-input devices | Needs backend and a device-code UI |
| Client credentials | Not supported | Not applicable | Machine-to-machine, no user | No user identity |
| Resource owner password credentials (ROPC) | Not supported | No | Legacy migration only | Password handled by the app; MFA and SSO break |
| Backend-for-frontend (BFF) | Not provided by OAuth++ | Yes | Production enterprise SSO, refresh, revocation, token validation | Requires a backend service |

## What OAuth++ actually implements

The public plugin interface supports:

- Authorization-code flow through the system browser for Google, Facebook and Twitch.
- Embedded-browser implicit flow for Facebook and Twitch.
- A `UOAuthPP_WebBrowser` widget for embedded browser UI.
- Provider-specific parameter classes that set default endpoints.
- A local HTTP callback server and token exchange.
- An access-token success callback and an optional global `Authorization` header helper.

It does not expose:

- PKCE (`code_challenge`, `code_verifier`).
- ID-token validation.
- Refresh, revocation or logout.
- Token storage.
- Device code.
- A generic "any OIDC provider" parameter class in the built-in dispatch list.

The last point matters. A plain `UAuthorizationFlowParams` object is not enough to start a flow. `UOAuthPP_SubSystem::Login` selects a flow by checking the parameter object's class. Use a provider-specific class, or a C++ subclass of one as described in [Custom OpenID Connect Providers](providers/custom-oidc.html).

## When to use the external browser flow

Use the external browser when:

- The platform has a usable system browser.
- The provider supports a loopback redirect.
- The provider allows the client type you registered.
- You can accept the security limitations of a client-side token flow, or you are prototyping.

Benefits:

- The user sees the real provider page, including MFA and conditional-access prompts.
- The game does not handle the user's password.
- Corporate SSO cookies can work because the system browser has the corporate session.
- The plugin handles the callback server and token exchange.

Limitations:

- The game opens and focuses another application.
- The fixed localhost port can conflict with other software.
- The browser may block or warn about a localhost redirect.
- The flow is not protected by PKCE.
- The token exchange happens on the player's machine.

## When to use the embedded browser flow

Use it only when:

- The provider explicitly supports embedded browsers.
- The provider is Facebook or Twitch, where OAuth++ has an embedded implementation.
- You understand the security and UX trade-offs.

Do not use an embedded browser for Google. Google blocks OAuth requests from embedded browsers. Embedded browsers also make phishing harder for users to detect, may not share the corporate SSO session, and can be restricted by enterprise policy.

If you need a custom login UI, use the external browser with a branded provider page, not an embedded browser.

## When a separate backend is necessary

A backend is necessary when any of these are true:

- You need PKCE and the plugin does not provide it.
- You need a client secret that is not extractable from the game.
- You need refresh tokens, silent renewal, revocation or logout.
- You need to validate ID tokens, signatures, issuer, audience, nonce or claims.
- You need to enforce roles, entitlements or tenant restrictions before giving the game a token.
- You need to call a provider API that requires server-side credentials.
- You need device-code login for consoles or TVs.
- You need to support multiple identity providers with account linking.
- Your security review treats the game client as untrusted.

A common architecture is **backend-for-frontend**:

1. The game opens the system browser to your backend's login endpoint.
2. The backend performs the OAuth/OIDC flow with PKCE and a confidential client.
3. The backend stores the provider tokens server-side.
4. The backend gives the game a short-lived session token.
5. The game calls your backend, and the backend calls the provider API or validates the token.

OAuth++ can still be used for the browser/callback plumbing in a prototype, but the production token exchange should move to the backend.

## When OAuth++ is a good fit

OAuth++ is a reasonable fit when:

- You need Google, Facebook or Twitch login in a desktop Unreal Engine project.
- You are integrating an internal or enterprise OIDC provider and can accept the configuration-compatibility or custom-C++ path.
- You want a UE subsystem and Blueprint/C++ delegates instead of writing the loopback server yourself.
- You are building a prototype and plan to revisit security before production.
- You need an embedded Facebook or Twitch browser flow for a legacy reason.

OAuth++ is not a good fit when:

- The project must use PKCE with no backend.
- The project must run on consoles or devices without a system browser.
- The provider requires client assertions, PAR, mTLS, DPoP or a proprietary token exchange.
- The project needs OIDC ID-token validation as a core feature.
- The project needs refresh, revocation and logout out of the box.
- The project needs a full identity/role/entitlement system.

## Next steps

- [Provider support matrix](providers/providers.html)
- [Security Guide](security.html)
- [Token Lifecycle and Multiple Sessions](token_lifecycle.html)
- [Enterprise SSO](enterprise_sso.html)
- [Custom OpenID Connect Providers](providers/custom-oidc.html)
