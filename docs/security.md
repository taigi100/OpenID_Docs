---
title: Security Guide
layout: default
nav_order: 10
description: >-
  Security considerations for OAuth 2.0 and OpenID Connect in Unreal Engine.
  Client secrets, PKCE, public clients, state, redirect URIs, token validation,
  embedded browsers, token storage and OAuth++ limitations.
---

# Security Guide

OAuth++ is a client-side OAuth 2.0 and OpenID Connect implementation. It reduces the amount of protocol plumbing you write, but it does not make an insecure deployment secure. This page lists the security decisions that matter and the limits of the current plugin.

{: .warning }
This guide is not a security review or a compliance certification. If you handle regulated data, corporate identities or payments, involve a security reviewer and validate the deployment against your organization's requirements.

## Threat model for a game client

Assume an attacker can:

- Inspect the game binary and its configuration.
- Read strings and memory.
- Observe network traffic they can intercept.
- Run another process on the player's machine.
- Open a browser to a phishing page.
- Modify the game's local files.
- Replay a stolen bearer token until it expires.

The game client is not a trusted authority. Any decision that affects money, entitlements, access to corporate data or another user's account must be made on a backend you control.

## Public versus confidential clients

| Client type | Secret can be kept? | Suitable for a game? |
| --- | --- | --- |
| Confidential | Yes, on a server | Only if the secret stays on the server. A secret in the game is not confidential. |
| Public | No | Yes, with PKCE and other native-app protections. |

Do not call a game client confidential just because the identity provider issued it a client secret. If the secret ships in the build, it is extractable.

## Client secrets

The built-in OAuth++ external flow sends a client secret to the token endpoint for Google, Facebook, Twitch and the provider-compatibility paths.

Risks:

- The secret is in the game package or configuration.
- The secret can be extracted and used to impersonate the client.
- The provider may treat the client as confidential and allow flows that are unsafe for public clients.
- Rotating the secret requires a game update or server-side change.

Mitigations:

- Prefer a backend-for-frontend for production.
- Use a provider client type intended for native/public clients if available.
- Restrict the client's allowed redirect URIs and scopes.
- Monitor for abuse and rotate secrets if exposed.
- Do not commit secrets to source control.
- Do not put secrets in Blueprint defaults that ship with the game.

## PKCE

OAuth++ does not expose PKCE parameters. PKCE protects the authorization-code flow for public clients by binding the authorization request to the token request.

If your provider or security review requires PKCE:

- Use a backend-for-frontend.
- Or implement a custom flow that generates a verifier, sends the challenge, stores the verifier and sends it at the token endpoint.
- Do not disable PKCE validation on the provider.
- Do not use a fixed verifier.

## State and CSRF

The OAuth `state` parameter prevents an attacker from injecting a callback from a different authorization request. OAuth++ includes a `state` parameter in the authorization URL and compares it in the callback handler when a value is present.

Before relying on this for CSRF protection:

- Verify that the exact plugin version generates a non-empty, unpredictable state value.
- Verify that the value is stored per login and checked in the callback.
- Verify that a missing or mismatched state is rejected.
- Test concurrent logins so one flow's state cannot be confused with another.

If you cannot verify these properties, add state handling in a custom flow or use a backend. Do not treat the presence of a `state` query parameter as proof of protection.

## Redirect URIs

Use exact redirect URIs. Do not use:

- Wildcards.
- Open redirects.
- A redirect URI that forwards to another domain.
- `http://` for a non-loopback production redirect.
- A URI controlled by a third party.

For desktop loopback redirects:

- Prefer `http://127.0.0.1` or `http://localhost` exactly as registered.
- Do not use a public hostname for the callback.
- Be aware that another local process can bind the port.
- Prefer an ephemeral port where the provider and client support it. OAuth++ uses a fixed port by default.
- Use PKCE where possible.

## Loopback callback risks

A loopback redirect is not a perfect security boundary. Another process on the same machine may be able to:

- Listen on the callback port before the game does.
- Observe the authorization code.
- Race the game to redeem the code.

PKCE mitigates code interception. OAuth++ does not implement PKCE, so a loopback flow without PKCE has a higher risk. For high-value accounts, use a backend-assisted flow.

## Embedded browsers

Embedded browsers:

- Make phishing easier because the user cannot inspect the address bar.
- May not share the corporate SSO session.
- May be blocked by provider policy.
- May have inconsistent cookie and cache behavior.
- Can expose credentials to the game process.

Use the system browser. Do not use an embedded browser for Google or for enterprise SSO. If you must support Facebook or Twitch embedded login for legacy reasons, treat it as a compatibility feature, not a security best practice.

## Implicit flow

The implicit flow returns the access token in the URL fragment. It is deprecated for new OAuth deployments and lacks the protections of the authorization-code flow with PKCE.

OAuth++ supports implicit flow only through the embedded Facebook and Twitch parameter classes. Do not build new integrations on it.

## Token validation

OAuth++ does not validate:

- ID-token signatures.
- Issuer (`iss`).
- Audience (`aud`).
- Expiry (`exp`).
- Nonce.
- Access-token signatures.
- Scopes or roles.

If the game needs an identity or authorization decision, validate on a backend:

1. Verify the token signature using the provider's JWKS.
2. Verify the issuer and audience.
3. Verify expiry and not-before times.
4. Verify scopes, roles or groups.
5. Map the subject to a game account.
6. Enforce tenant and entitlement rules.

Do not trust a JWT just because it can be base64-decoded. Do not use client-side role claims to unlock paid content or administrative actions.

## Scopes and least privilege

Request only the scopes the game uses. Excessive scopes:

- Increase the impact of a token leak.
- Trigger additional consent and provider review.
- Can expose personal or corporate data the game does not need.
- May violate enterprise policy.

Review scopes before each release and remove unused ones.

## Token storage and logging

- Keep tokens in memory.
- Do not write tokens to logs, crash reports, analytics, telemetry, save games or config files.
- Do not put tokens in URLs.
- Do not display full tokens in UI.
- Clear tokens on logout and when the session ends.
- Use a secure credential store if persistence is unavoidable.
- Redact authorization codes and tokens from support bundles.

## Transport security

- Use HTTPS for all provider and API endpoints outside local development.
- Do not disable certificate validation to make a self-signed provider work in production.
- Install the correct CA certificate on the target device if the organization uses an internal CA.
- Be aware that corporate TLS inspection can break token exchange if Unreal does not trust the proxy's certificate.
- Do not send tokens over plain HTTP.

## Supply chain and plugin updates

- Download OAuth++ from the official Fab listing.
- Review the changelog before upgrading.
- Re-test redirect URIs, provider endpoints and token response handling after an update.
- Keep Unreal Engine, the plugin, the identity provider and the operating system patched.
- Do not apply unreviewed patches that weaken TLS or token validation.

## Security checklist

- [ ] The client type and secret handling match the deployment.
- [ ] A backend handles secrets, token validation and entitlements where required.
- [ ] PKCE is implemented if the provider or security review requires it.
- [ ] State is generated, stored and verified, or the flow is backend-assisted.
- [ ] Redirect URIs are exact and not open redirects.
- [ ] The system browser is used for SSO and Google.
- [ ] The implicit flow is not used for new work.
- [ ] Tokens are stored in memory and never logged.
- [ ] Tokens are validated on the backend.
- [ ] Scopes are minimal.
- [ ] HTTPS and certificate validation are enforced.
- [ ] Logout and revocation are handled if required.
- [ ] The provider's security guidance has been reviewed.

## Related pages

- [Choosing a Login Flow](choose_flow.html)
- [Token Lifecycle and Multiple Sessions](token_lifecycle.html)
- [Troubleshooting](common_issues.html)
- [Enterprise SSO](enterprise_sso.html)
