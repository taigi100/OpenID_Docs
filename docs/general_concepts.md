---
title: OAuth 2.0 and OpenID Connect Concepts
layout: default
nav_order: 3
description: >-
  Practical OAuth 2.0 and OpenID Connect concepts for Unreal Engine developers:
  clients, redirect URIs, scopes, PKCE, tokens, refresh, state and discovery.
  Learn only what is needed to configure OAuth++ and its identity providers.
---

# OAuth 2.0 and OpenID Connect Concepts

This page explains the parts of OAuth 2.0 and OpenID Connect (OIDC) that affect an OAuth++ integration. It is not a full protocol specification. For the standards, see [OAuth 2.0](https://oauth.net/2/) and [OpenID Connect](https://openid.net/connect/).

You do not need to implement OAuth to use OAuth++, but you do need to know which client type you registered, which redirect URI you configured and which token your game receives. Those three details cause most integration failures.

## The problem OAuth solves

OAuth 2.0 lets a user grant an application limited access to resources without giving the application their password. The user authenticates with the identity provider, the provider returns a short-lived access token, and the application presents that token to an API.

OpenID Connect adds an identity layer on top of OAuth 2.0. It introduces the ID token and standard user-info and discovery endpoints. In practice:

- **OAuth 2.0** answers: *Can this application call this API on behalf of this user?*
- **OpenID Connect** answers: *Who is this user, and how can the application verify that?*

A game can use OAuth 2.0 alone to call a provider API, or OIDC to obtain a verified identity. Many enterprise providers use OIDC because it standardizes discovery and identity claims.

## The authorization-code flow

The authorization-code flow is the default for web, desktop and native applications. In OAuth++ it works like this:

```mermaid
sequenceDiagram
    participant Game as Unreal Engine game
    participant Browser as System browser
    participant IdP as Identity provider
    participant API as Protected API

    Game->>Game: Build authorization URL
    Game->>Browser: Open URL
    Browser->>IdP: Authorization request
    IdP->>Browser: Login, MFA and consent
    Browser->>Game: Redirect to http://localhost:3333/callback?code=...
    Game->>IdP: Exchange code for tokens
    IdP->>Game: JSON token response
    Game->>Game: Success delegate with access_token
    Game->>API: Authorization: Bearer <access_token>
```

Key properties:

- The user's password is entered in the browser, not in the game.
- The game receives an authorization code first, then exchanges it for tokens.
- The exchange can use a client secret (confidential client) or PKCE (public client).
- The access token is a bearer token: anyone who has it can use it until it expires or is revoked.

OAuth++ implements this flow with a system browser and a local HTTP callback server. It does not implement the authorization-code flow with PKCE.

## Public versus confidential clients

The client type is a property of the identity-provider registration, not a setting inside OAuth++.

| Client type | Can keep a secret? | Typical examples | OAuth++ fit |
| --- | --- | --- | --- |
| Confidential | Yes | Server-side web app, backend-for-frontend | The built-in external flow sends a client secret and can work if the provider allows the redirect URI. |
| Public | No | Desktop game, mobile app, native CLI | The built-in flow has no PKCE, so public-client deployments need a backend or a custom flow. |

A secret embedded in a shipped Unreal Engine game is not confidential. Players can inspect the binary, memory and network traffic. Treat a client secret in a game as a public value, even if the provider calls the client "confidential."

{: .warning }
Do not ship a production system that relies on a client secret being secret inside a game build. Use a backend-for-frontend pattern, PKCE, or a provider/client configuration that is explicitly designed for public clients. See [Security](security.html) and [Choosing a Login Flow](choose_flow.html).

## PKCE in one paragraph

Proof Key for Code Exchange ([PKCE](https://oauth.net/2/pkce/), pronounced "pixy") protects the authorization-code flow for public clients. The game creates a random `code_verifier`, sends a derived `code_challenge` with the authorization request, and sends the original verifier with the token request. An attacker who intercepts the authorization code cannot redeem it without the verifier.

OAuth++ does not expose PKCE parameters in its public API. If your provider requires PKCE, or your security review requires it, use a backend or add a custom flow. Do not simulate PKCE by storing a verifier in the game and sending it without the challenge; that does not provide the protection.

## Redirect URIs

A redirect URI is where the identity provider sends the user after authorization. For OAuth++ external flows the default is:

```text
http://localhost:3333/callback
```

The provider compares the redirect URI exactly, including:

- Scheme: `http` versus `https`.
- Host: `localhost` versus `127.0.0.1`.
- Port: `3333` versus another port.
- Path: `/callback` versus `/callback/`.
- Trailing slash.

If any character differs, the provider normally rejects the request with `redirect_uri_mismatch`, `invalid_redirect_uri` or a provider-specific error. See [Troubleshooting](common_issues.html).

### Loopback redirects in native apps

Loopback redirects (`http://localhost`) are common for desktop OAuth, but they have limitations. Another process on the same machine can potentially listen on the same port, and the browser cannot prove which application initiated the request. The OAuth 2.0 for Native Apps best practice ([RFC 8252](https://datatracker.ietf.org/doc/html/rfc8252)) recommends PKCE and, where possible, an ephemeral port. OAuth++ uses a fixed port by default and does not implement PKCE, so evaluate the risk for your deployment.

## Scopes

Scopes are the permissions the application requests. They are space-separated strings. Examples:

| Scope | Meaning |
| --- | --- |
| `openid` | Request OpenID Connect authentication and an ID token. |
| `profile` | Request basic profile claims such as name and picture. |
| `email` | Request the user's email address. |
| `offline_access` | Request a refresh token, if the provider supports it. OAuth++ does not use refresh tokens. |
| Provider-specific API scopes | Permission to call a particular API, such as Microsoft Graph or a custom resource server. |

Request the minimum set. A provider may reject unknown scopes, show a different consent screen, or return fewer claims than expected. Scope names are not portable between providers even when the concepts are similar.

## Tokens

### Access token

The access token is what your game sends to an API:

```text
Authorization: Bearer <access_token>
```

OAuth++ returns the access token to the success delegate. It does not expose its expiry time, scopes or audience. Treat it as an opaque string.

### ID token

An ID token is a signed JSON Web Token (JWT) that describes the authentication event and the user. OIDC providers may return it alongside the access token. OAuth++ parses the token response but only returns the `access_token`; it does not return, decode or validate the ID token.

If you need identity claims, use the provider's user-info endpoint with the access token, or add a backend that validates the ID token. Do not trust unsigned claims decoded in the client for authorization decisions.

### Refresh token

A refresh token lets an application obtain a new access token without another interactive login. OAuth++ does not request, store or use refresh tokens. Requesting `offline_access` may make the provider return one, but the plugin does not expose it.

Access-token expiry therefore means the user must log in again, or your backend must own the refresh flow. See [Token Lifecycle and Multiple Sessions](token_lifecycle.html).

## State and nonce

- **`state`** is an anti-CSRF value sent with the authorization request and returned in the callback. The application should generate a random value, store it, and reject a callback with a different value.
- **`nonce`** is an OIDC value that binds an ID token to the authentication request. It is validated as part of ID token validation.

OAuth++ includes a `state` parameter in the authorization request and compares it in the callback handler when a state value is present. The current public documentation does not describe a stable API for supplying and verifying a custom state value. Before relying on CSRF protection, test the exact plugin version you ship and verify that a non-empty state is generated, stored and checked. If you need guaranteed state/nonce validation, use a backend or a custom flow.

## Discovery and endpoints

OIDC providers publish a discovery document, usually at:

```text
https://provider.example.com/.well-known/openid-configuration
```

It lists the authorization endpoint, token endpoint, user-info endpoint, JWKS URI and supported features. OAuth++ does not perform discovery. You configure the authorization and token endpoints manually.

A typical OIDC configuration has:

| Setting | Example |
| --- | --- |
| Authorization endpoint | `https://id.example.com/realms/game/protocol/openid-connect/auth` |
| Token endpoint | `https://id.example.com/realms/game/protocol/openid-connect/token` |
| User-info endpoint | `https://id.example.com/realms/game/protocol/openid-connect/userinfo` |
| Redirect URI | `http://localhost:3333/callback` |
| Client ID | `unreal-game` |
| Client secret | Only if the client is confidential |

## What to configure where

Keep these two categories separate:

### Identity-provider configuration

- Create an application/client.
- Choose public or confidential client type.
- Add the exact redirect URI.
- Enable the authorization-code flow.
- Configure scopes and API permissions.
- Configure tenant restrictions, MFA, conditional access and user assignment.
- If the provider requires PKCE, decide how the client will satisfy it.

### OAuth++ configuration

- Choose a parameter class (`UGoogleAuthorizationFlowParams`, `UKeycloak...` compatibility subclass, and so on).
- Set `ClientID` and, if applicable, `ClientSecret`.
- Set `Scope`.
- Set `LoginUrl` and `TokenExchangeUrl` for non-default providers.
- Keep `ServerPort`, `ServerCallbackRoute` and `RedirectURL` consistent.
- Keep the parameter object alive until the callback.
- Store and use the returned access token safely.

## Recommended reading order

1. [Getting Started](getting_started.html)
2. [Choosing a Login Flow](choose_flow.html)
3. [Provider support matrix](providers/providers.html)
4. [Security Guide](security.html)
5. [Troubleshooting](common_issues.html)
