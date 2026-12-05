---
title: Token Lifecycle and Multiple Sessions
layout: default
nav_order: 9
description: >-
  Manage OAuth++ access tokens in Unreal Engine: expiry, refresh, logout,
  storage, multiple providers, simultaneous sessions and the global default
  Authorization header.
---

# Token Lifecycle and Multiple Sessions

OAuth++ returns an access token and then stops managing it. Your game is responsible for storage, expiry handling, refresh, logout and deciding which token to send to which API.

This page describes what the plugin does, what it does not do, and practical patterns for single-session and multi-session games.

## What OAuth++ returns

The success delegate is:

```cpp
DECLARE_DYNAMIC_DELEGATE_OneParam(FLoginSuccess, FString, AccessToken);
```

It gives you the access token as an `FString`. The plugin does not expose:

- Expiry time (`expires_in`)
- Refresh token
- ID token
- Token type
- Granted scopes
- Token audience
- Token issuance time

The token response may contain those values, but the public OAuth++ API does not surface them. If your game needs them, you need a backend, a custom flow or an additional HTTP layer.

## Token lifetime

An access token is usually short-lived. The provider decides the lifetime. When it expires, API calls return `401 Unauthorized` or a provider-specific error.

OAuth++ does not refresh automatically. On expiry, your options are:

1. **Interactive re-login**: call `Login` again. The system browser may complete SSO without prompting for credentials, depending on the provider session.
2. **Backend refresh**: your backend holds the refresh token and gives the game a new session token.
3. **Custom flow**: implement refresh with the provider's token endpoint and a refresh token you obtained. This is not part of the plugin's public API.

Do not assume that the token is valid for the entire game session. Treat every API response as potentially unauthorized and have a re-login path.

## Token storage

### Recommended for a game client

- Keep the token in memory for the current session.
- Clear it when the user logs out, when the session ends, or when the token is no longer needed.
- Do not write it to a plain-text config file, log, crash report or analytics event.
- Do not include it in a save game.
- Do not send it to a third-party service that does not need it.

If you need persistence across process restarts, use an OS-appropriate secure credential store or a backend session. OAuth++ does not provide secure storage.

### What not to do

- Do not store access tokens in `DefaultGame.ini`, `DefaultEngine.ini` or a packaged config file.
- Do not log the token or the full callback URL.
- Do not embed a client secret in a shipped build and assume it is secret.
- Do not share one token between unrelated users or accounts.

## Logout

OAuth++ has no logout function.

To log out:

1. Clear the token from game memory.
2. Clear any cached user profile.
3. Remove or replace the global `Authorization` header if you used `OAuthPP_AddDefaultAuthorizationHeader`.
4. If you need provider-side logout, open the provider's logout endpoint in a browser or call your backend.
5. If you need token revocation, call the provider's revocation endpoint from a trusted backend.

Provider logout does not necessarily revoke the access token. It may end the browser SSO session while the token remains valid until expiry. Plan revocation separately.

## Multiple sessions in one game

The Fab listing states support for multiple logins at the same time. The plugin keeps flow objects in an array and each login has its own delegates. That does not make multi-session token management automatic. You still need to:

- Keep each parameter object alive until its callback.
- Keep each returned token associated with the correct user/provider.
- Use per-request headers instead of the global default header.
- Avoid callback port conflicts.
- Test the exact concurrency pattern you ship.

### Recommended multi-session pattern

Use one token per identity and set the header per request:

```cpp
struct FPlayerSession
{
    FString Provider;
    FString AccessToken;
    FString UserId;
};

void UMyApiClient::CallApi(const FPlayerSession& Session)
{
    TSharedRef<IHttpRequest, ESPMode::ThreadSafe> Request = FHttpModule::Get().CreateRequest();
    Request->SetURL(TEXT("https://api.example.com/v1/profile"));
    Request->SetVerb(TEXT("GET"));
    Request->SetHeader(TEXT("Authorization"), FString::Printf(TEXT("Bearer %s"), *Session.AccessToken));
    Request->ProcessRequest();
}
```

Do not use `OAuthPP_AddDefaultAuthorizationHeader` for multi-session games. It applies one token to every HTTP request in the process.

### Callback ports

The external flow starts a local HTTP server on `ServerPort`. If two logins run at the same time, they can conflict if they use the same port or if one flow stops the server while another is waiting.

Practical guidance:

- Use distinct ports for simultaneous external flows if the provider allows multiple redirect URIs.
- Or serialize interactive logins and keep the tokens for the sessions you need.
- Test with the exact plugin version and provider.
- Do not assume that concurrent logins on the default port are supported just because the plugin has an array of flows.
- The external flow stops the HTTP server listeners when it completes. If another login is waiting on the same server module, test whether its callback is affected. A serialized login flow is the safer default.

Because `RedirectURL` is initialized from `ServerPort` in the parameter constructor, changing the port requires care. Set the URI explicitly in C++ or verify that the Blueprint object's redirect URI matches the provider registration.

## Multiple providers

A game may want Google for consumer login and an enterprise IdP for corporate login. In that case:

- Use a separate parameter object per provider.
- Keep a separate token per provider.
- Route API calls to the correct provider token.
- Do not use the global default header.
- Store a provider identifier with the token.
- Handle provider-specific user IDs separately. The same person can have different `sub` values at different providers.

Account linking is an application concern. OAuth++ does not provide it.

## Session expiry and re-authentication

A simple policy:

| Event | Action |
| --- | --- |
| Login succeeds | Store token in memory with provider and user ID. |
| API returns 401 | Clear the token, mark the session expired, prompt re-login or ask the backend for a new session. |
| User logs out | Clear token and profile, clear global header, optionally open provider logout. |
| Game exits | Discard in-memory tokens. Do not persist them unless you have secure storage. |
| Token age exceeds a configured threshold | Re-authenticate before a sensitive action. |

Do not silently retry a failed request in a loop. If the token is expired, retrying without a new token will not help.

## Backend-assisted lifecycle

If you need any of the following, put the token lifecycle in a backend:

- Refresh tokens
- Silent renewal
- Revocation
- SSO logout
- Role and entitlement checks
- Multi-provider account linking
- Token validation
- Secure storage
- Audit logging

The backend can give the game a short-lived session token. OAuth++ can still handle the browser login in a prototype, but the production lifecycle should be server-owned.

## Related pages

- [Calling Authenticated APIs](third_party_apis.html)
- [Security Guide](security.html)
- [Enterprise SSO](enterprise_sso.html)
- [Troubleshooting](common_issues.html)
