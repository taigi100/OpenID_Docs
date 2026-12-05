---
title: Enterprise Single Sign-On (SSO) in Unreal Engine
layout: default
nav_order: 7
description: >-
  Add enterprise SSO to Unreal Engine with OAuth 2.0 and OpenID Connect.
  Architecture, identity-provider setup, conditional access, backend-for-frontend,
  Keycloak, Microsoft Entra ID, Okta and OAuth++ limitations.
---

# Enterprise Single Sign-On (SSO) in Unreal Engine

Enterprise SSO lets players and employees sign in through their organization's identity provider instead of creating a separate game account. The identity provider handles authentication, MFA, conditional access and user lifecycle. The game receives an OAuth 2.0 or OpenID Connect token after the browser flow completes.

OAuth++ provides the Unreal Engine client-side plumbing for that browser flow. It is not an identity provider and does not replace the organization's security controls.

## What enterprise SSO usually requires

Typical enterprise deployment components:

| Component | Responsibility |
| --- | --- |
| Identity provider | Authenticates the user, enforces MFA, conditional access and tenant policy. |
| Application registration | Defines the client ID, redirect URI, scopes and API permissions. |
| Unreal Engine game | Opens the browser, receives the token and calls APIs or a backend. |
| Backend (recommended) | Performs confidential token exchange, validates tokens, refreshes sessions and enforces entitlements. |
| Resource API | Accepts an access token and returns game data or services. |

OAuth++ covers the browser and callback portion in the game. It does not cover the backend or the identity provider.

## Recommended architecture

For production enterprise SSO, use a backend-for-frontend (BFF):

```mermaid
sequenceDiagram
    participant Game as Unreal Engine game
    participant Browser as System browser
    participant Backend as Game backend
    participant IdP as Corporate IdP

    Game->>Browser: Open backend login URL
    Browser->>IdP: OIDC authorization request with PKCE
    IdP->>Browser: Login, MFA and conditional access
    Browser->>Backend: Authorization code callback
    Backend->>IdP: Code exchange with client secret
    IdP->>Backend: Access token, ID token, refresh token
    Backend->>Backend: Validate ID token and claims
    Backend->>Game: Short-lived game session token
    Game->>Backend: Authenticated game requests
```

Benefits:

- The client secret never ships in the game.
- PKCE can be implemented correctly.
- ID tokens and access tokens are validated on the server.
- Refresh, revocation, logout and session expiry are controlled by the backend.
- Roles, groups and entitlements are checked before the game receives a session.
- The game can use a short-lived session token instead of a provider access token.

OAuth++ can still be used for a prototype or an internal tool where the simpler client-side flow is acceptable. For a public enterprise game, treat the backend as part of the SSO architecture, not an optional extra.

## SSO with a system browser

Enterprise SSO depends on the system browser because:

- The browser can use the organization's existing session.
- MFA and conditional-access prompts render correctly.
- Device trust and certificate-based authentication can work.
- Users can inspect the address bar.
- Enterprise browser policy applies.

An embedded browser often does not share the corporate session and may be blocked by policy. Use the [external browser flow](login_flows/external_browser.html) for SSO.

## Identity-provider configuration checklist

- [ ] Create an application registration for the game.
- [ ] Choose single-tenant or multi-tenant based on the audience.
- [ ] Add the exact redirect URI.
- [ ] Enable the authorization-code flow.
- [ ] Decide whether the client is public or confidential.
- [ ] Configure scopes and API permissions.
- [ ] Configure user/group assignment.
- [ ] Configure MFA and conditional access.
- [ ] Configure token lifetime and refresh policy.
- [ ] Configure logout and revocation.
- [ ] Confirm whether PKCE or a client secret is required.
- [ ] Confirm the token response includes an `access_token`.
- [ ] Confirm the game's platform and network can reach the provider.

## Provider-specific guides

- [Keycloak](providers/keycloak.html): self-hosted, realm-based OIDC.
- [Microsoft Entra ID](providers/entra-id.html): Microsoft 365 and Azure AD tenants.
- [Okta](providers/okta.html): Okta org and custom authorization servers.
- [Custom OpenID Connect](providers/custom-oidc.html): other self-hosted or commercial OIDC providers.

All three enterprise provider guides currently describe compatibility paths that are **not officially tested by the OAuth++ author**. Verify them in a test tenant before production.

## OAuth++ configuration for SSO

At minimum, the game needs:

| OAuth++ field | Enterprise SSO value |
| --- | --- |
| `ClientID` | Application/client ID from the IdP |
| `ClientSecret` | Client secret, if the client is confidential and the flow is client-side |
| `Scope` | `openid profile email` plus API scopes |
| `LoginUrl` | Tenant/realm authorization endpoint |
| `TokenExchangeUrl` | Tenant/realm token endpoint |
| `RedirectURL` | Exact registered redirect URI |
| `ServerPort` | Usually `3333` |
| `ServerCallbackRoute` | Usually `callback` |

Use [Getting Started](getting_started.html) for the first login and the provider page for endpoints.

## What OAuth++ does not do for enterprise SSO

- It does not validate ID tokens or access tokens.
- It does not enforce roles, groups, tenants or entitlements.
- It does not implement PKCE.
- It does not keep a client secret confidential inside the game.
- It does not refresh tokens or maintain a session.
- It does not revoke tokens or perform SSO logout.
- It does not support device-code login for consoles.
- It does not provide a backend or a user database.
- It does not guarantee compatibility with every IdP.
- It does not speak SAML or WS-Federation. Many enterprises use SAML internally; configure an OIDC application or an OIDC broker/front-end for the game.
- It does not provide SCIM provisioning, group synchronization or account lifecycle management. Use the identity provider and your backend for that.

These are not minor details in an enterprise deployment. Plan for them explicitly.

## Conditional access and MFA

Conditional access and MFA are enforced by the identity provider during the browser flow. OAuth++ does not bypass them and cannot report which policy was applied.

Examples of provider-side policies:

- Require MFA for all users.
- Require a compliant or managed device.
- Restrict sign-in to a corporate network or VPN.
- Block legacy authentication.
- Require terms of use acceptance.
- Restrict access to a group or tenant.

If a policy fails, the provider returns an error or blocks the login. The game sees a failed login or no callback.

## Multi-tenant and guest access

For multi-tenant applications:

- Use a tenant-aware endpoint (`common` or `organizations` for Entra, a shared realm for Keycloak, or a multi-tenant Okta org).
- Validate the issuer and tenant on the backend.
- Do not assume that a valid token from any tenant should have access to every customer's data.
- Map tenant IDs to game entitlements on the server.

OAuth++ has no tenant concept. It passes the configured endpoints and returns the token.

## Logout and session lifetime

Enterprise SSO often expects:

- RP-initiated logout at the provider.
- Token revocation.
- Short session lifetimes.
- Re-authentication for sensitive actions.

OAuth++ has no logout or revocation API. Implement logout by clearing local state and, if needed, opening the provider's logout endpoint in a browser. For a real SSO logout, use a backend that can revoke the session and tokens.

## Enterprise integration questions

Before choosing OAuth++, answer:

1. Which identity provider and tenant/realm?
2. Is the client public or confidential?
3. Does the provider require PKCE?
4. Does the provider require a client assertion, PAR, mTLS or DPoP?
5. Does the provider return an `access_token` in a standard JSON response?
6. Does the provider allow a loopback redirect?
7. Is a backend available for token exchange and validation?
8. Does the game need refresh, logout or revocation?
9. Which platforms must be supported?
10. Which roles, groups or entitlements must be enforced, and where?

If the answer to questions 3, 4, 5, 7 or 8 indicates requirements the plugin does not meet, plan a backend or a custom flow.

## Contact

For enterprise integration questions:

- Email: [contact@taigi100.com](mailto:contact@taigi100.com)
- Discord: `taigi100`
- Fab: [OAuth++ listing](https://www.fab.com/listings/ededcd3b-001b-4cf1-b23e-1aecd42d3842)

No response-time, support-plan or SLA is stated in this documentation. Ask the author directly if you need commercial support terms.
