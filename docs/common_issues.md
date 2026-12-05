---
title: Troubleshooting
layout: default
nav_order: 11
description: >-
  Troubleshoot OAuth++ and OAuth 2.0 / OpenID Connect login in Unreal Engine.
  Redirect URI mismatches, callback port conflicts, token exchange errors,
  embedded browser failures, TLS, scopes, tokens and multi-session issues.
---

# Troubleshooting

Start with the error the identity provider shows in the browser. If the browser never reaches the provider, the problem is usually in the game, the URL or the network. If the provider shows an error, the problem is usually in the client registration, redirect URI or scopes. If the callback arrives but the token exchange fails, the problem is usually in the client secret, token endpoint or provider requirements.

## First checks

- [ ] OAuth++ and `WebBrowserWidget` are enabled.
- [ ] The game is running in a context where it can open a system browser.
- [ ] The provider's redirect URI exactly matches `RedirectURL`.
- [ ] `ServerPort` and `ServerCallbackRoute` match the redirect URI.
- [ ] Port 3333 is free.
- [ ] The client ID and secret belong to the same provider application.
- [ ] The provider client has the authorization-code flow enabled.
- [ ] The requested scopes are enabled for the client.
- [ ] The user is allowed to use the application (assigned, test user, consent granted).
- [ ] The game can reach the provider token endpoint over HTTPS.
- [ ] The parameter object is kept alive until the callback.

## Redirect URI errors

### `redirect_uri_mismatch`, `invalid_redirect_uri`, `AADSTS50011`, `invalid_redirect_uri`

The provider compares the redirect URI exactly. Check:

- `http` versus `https`
- `localhost` versus `127.0.0.1`
- Port `3333` versus another port
- `/callback` versus `/callback/`
- Query string or fragment in the registered URI
- URL encoding differences
- The provider's app mode (development/test versus production)

Use the default `http://localhost:3333/callback` for the first test. Do not change the port until the basic flow works.

### Provider requires HTTPS

Some providers do not allow `http://localhost` for certain client types or production apps. Check the provider's rules. If the provider requires HTTPS, use a backend-assisted flow or a provider-approved localhost exception.

## Browser and callback errors

### Browser does not open

- Confirm the platform has a default browser.
- Check whether the game is sandboxed or running with restricted process permissions.
- Check the URL for invalid characters. The plugin builds query parameters from the values you supply; spaces or unescaped characters in scopes can break the URL.
- Try the authorization URL manually in a browser to see the provider error.

### Browser opens but the callback never arrives

- Port 3333 is already in use by another process. Close the other process or use a different port and update the provider redirect URI.
- A firewall or endpoint protection is blocking the local server.
- The provider rejected the redirect before calling it. Check the browser error page.
- The game process exited or the level changed before the callback.
- A previous login did not stop the server. Restart the game.
- The provider requires a different redirect URI or client type.
- A cached SSO session redirected before the local callback server was ready. Retry, or use a provider/account that requires an interactive step for the test.

### Browser shows the success page but the game does not receive the token

- The success page and the success delegate are produced by the same token-exchange callback. If the page appears but the game does not receive the token, check the delegate binding and the lifetime of the object that owns the handler.
- The token response may not contain `access_token`, in which case the success page should not be shown; check the log for the actual result.
- The callback route may have been handled by a different listener or a stale flow.
- A Blueprint graph may have lost the object reference or the delegate binding.

### Browser shows the failure page

The provider returned an error or the token exchange failed. Check the game log and the provider's error description. Common values:

| Error | Meaning |
| --- | --- |
| `access_denied` | User cancelled or policy blocked the login. |
| `invalid_request` | Missing/invalid parameter, often redirect URI or scope. |
| `invalid_client` | Client authentication failed. |
| `invalid_grant` | Code expired, reused, or redirect URI/PKCE mismatch. |
| `invalid_scope` | Scope not allowed for the client. |
| `unsupported_response_type` | The provider does not support the requested response type. |
| `server_error` | Provider-side failure. Retry later. |
| `temporarily_unavailable` | Provider-side outage or maintenance. |

## Token exchange errors

### 400 or 401 from the token endpoint

- Wrong client ID or secret.
- Wrong token endpoint URL.
- The provider expects a different client authentication method.
- The provider requires PKCE and the request has no `code_verifier`.
- The redirect URI in the token request differs from the authorization request.
- The authorization code expired or was already used.
- The provider requires a `scope` parameter at the token endpoint; the compatibility flow does not send one.
- The provider expects JSON instead of form data, or a different content type.

### Token response has no `access_token`

OAuth++ parses the JSON token response and looks for `access_token`. The login fails if the field is absent.

Possible causes:

- The provider returned only an ID token.
- The provider uses a non-standard token field.
- The provider returned an error object with HTTP 200.
- The response is HTML (proxy or login page) instead of JSON.
- The provider requires a different flow.

Use the provider's documentation to confirm the token response shape.

### Token endpoint returns HTML

A proxy, captive portal or corporate login page intercepted the request. Check:

- Corporate proxy settings.
- TLS inspection certificate.
- VPN or network policy.
- The token endpoint URL.

### Neither delegate fires

If the token request fails before a valid HTTP response is available, or the token response is not valid JSON, the flow may end without invoking either delegate. Check the game log for the `LogOAuthPP` messages, test the token endpoint from the same machine, and confirm that the provider returns JSON.

### Authorization URL is rejected or malformed

The plugin's URL builder concatenates query parameters. Scopes are normally space-separated and are accepted by the built-in providers, but unusual characters in a scope, client ID or redirect URI can produce an invalid URL. Use standard scope names, avoid unnecessary characters, and inspect the authorization URL if the provider rejects the request before showing a login page.

## Port and concurrency errors

### Port 3333 is in use

Find the process using the port and stop it, or change the port and update the provider's redirect URI.

### Multiple logins interfere

- Use per-request headers instead of the global default header.
- Use distinct ports for simultaneous external flows if the provider supports multiple redirect URIs.
- Or serialize interactive logins.
- Test the exact concurrency pattern.

OAuth++ has no global session manager. The game owns token-to-user mapping.

## Global authorization header issues

### Unable to remove the `Authorization` header

`OAuthPP_AddDefaultAuthorizationHeader` adds a default header to Unreal's HTTP module. Unreal does not provide a reliable API to remove default headers. Passing an empty token sets an empty value; it does not necessarily remove the header.

Use per-request headers instead. See [Calling Authenticated APIs](third_party_apis.html).

### The wrong user's token is sent

A global default header applies one token to every request. In a multi-user or multi-provider game, use per-request headers tied to the session.

## Embedded browser issues

### Implicit flow cannot read the token from the system browser

The implicit flow returns the token in the URL fragment. Unreal's HTTP server implementation cannot read the fragment, and the system browser flow does not use the embedded browser URL callback. This is why OAuth++ recommends the authorization-code flow for system-browser login.

### Embedded browser page is blank or does not respond

- Confirm the widget is in the viewport and visible.
- Confirm input mode and focus.
- Confirm `WebBrowserWidget` supports the target platform.
- Check the provider allows embedded browsers.
- Verify the URL and client ID.

### Google login in the embedded browser fails

Expected. Google blocks OAuth requests from embedded browsers. Use the external browser.

### Facebook page scrolls to the bottom

The embedded browser has known rendering/scroll limitations. Prefer the external browser.

## Provider-specific issues

### Facebook email is missing

The email is returned only if the user has a confirmed primary email and the app has the required permission. Test users often do not have a primary email.

### Twitch Helix returns 401/403

- Include `Client-Id: <client_id>` in addition to `Authorization: Bearer <token>`.
- Confirm the token has the required scope.
- Confirm the token has not expired.

### Microsoft Entra token request fails

- Confirm the tenant-specific endpoints.
- Confirm the redirect URI platform (web vs mobile/desktop).
- Confirm the client secret and its expiry.
- Confirm consent and API permissions.
- Confirm whether the token request needs a `scope` parameter. The compatibility flow does not send one.

### Keycloak TLS error

Keycloak often uses an internal CA or self-signed certificate in development. Install the CA in the OS trust store or use a trusted certificate. Do not disable certificate validation in production.

### Okta login works for admins only

Check app assignment and group assignment. Okta access policies may block users who are not assigned.

## Platform issues

### Packaged build behaves differently

- Confirm the plugin is packaged and enabled.
- Confirm the redirect URI and port in the packaged environment.
- Confirm the target platform supports the browser and HTTP server modules.
- Confirm the firewall/antivirus policy for the packaged executable.
- Confirm TLS trust for the provider.
- Check the packaged log for token exchange errors.

### Android

The Fab listing lists Android, but the existing documentation's tested scenarios are desktop-oriented. Test the system browser, loopback callback, app backgrounding and packaged build behavior on your target Android version. Do not assume desktop behavior carries over.

### Consoles

OAuth++ does not implement the device authorization grant. Consoles generally do not have a usable system browser, so a backend + device-code flow is required. Do not expect the desktop external flow to work unchanged.

## Debugging

### What to log

- The authorization URL, with secrets redacted.
- The callback route and port.
- The provider error code and description.
- The token endpoint URL.
- The HTTP status code and response body from the token endpoint, with tokens redacted.
- Whether the callback was received and whether the state matched.
- Whether the success or failure delegate fired.

### What not to log

- Access tokens.
- Refresh tokens.
- ID tokens.
- Client secrets.
- Authorization codes.
- Full callback URLs that contain codes.

### Useful log checks

The plugin uses the `LogOAuthPP` log category. Check the Unreal log for:

- `OAuth++ subsystem initialized`
- `Loading URL:` or `Token exchange request sent`
- `Web server started on port`
- `Successful Login!`
- `Login failed with response code`
- `Login error: invalid state`
- `Login error: missing authorization code`

The exact messages can change between versions. Use them as clues, not as a stable API.

## Unsupported parameter class

If `Login` is called with a `UFlowParams` subclass that the subsystem does not recognize, no flow is selected and no delegate fires. Use one of the provider-specific classes or a subclass of `UGoogleAuthorizationFlowParams` as described in [Custom OpenID Connect Providers](providers/custom-oidc.html).

## Still stuck

Contact the author with:

- Engine version and platform.
- OAuth++ version.
- Provider name and version.
- The parameter class and field values, with secrets redacted.
- The provider error code and description.
- The relevant game log lines, with tokens redacted.
- Whether the flow works in a browser outside the game.

Contact:

- Email: [contact@taigi100.com](mailto:contact@taigi100.com)
- Discord: `taigi100`

## Related pages

- [Getting Started](getting_started.html)
- [Choosing a Login Flow](choose_flow.html)
- [Providers](providers/providers.html)
- [Security Guide](security.html)
- [Token Lifecycle and Multiple Sessions](token_lifecycle.html)
