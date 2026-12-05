---
title: OAuth++ for Unreal Engine
layout: home
nav_order: 1
description: >-
  OAuth++ is an extensible OAuth 2.0 and OpenID Connect plugin for Unreal Engine.
  Use it for enterprise SSO, Keycloak, Microsoft Entra ID, Okta, custom identity
  providers, Google, Facebook and Twitch authentication in Unreal Engine
  Blueprint and C++.
---

# OAuth 2.0 and OpenID Connect for Unreal Engine

OAuth++ is a code plugin that adds OAuth 2.0 and OpenID Connect login to Unreal Engine projects. It is built for teams that need corporate single sign-on (SSO), self-hosted identity providers such as Keycloak, or custom OpenID Connect providers, as well as projects that use Google, Facebook or Twitch.

The plugin handles the browser-based authorization flow, the local loopback callback server, the authorization-code exchange and the resulting access token. Your game receives the token in Blueprint or C++ and can use it for authenticated HTTP requests.

[Get OAuth++ on Fab](https://www.fab.com/listings/ededcd3b-001b-4cf1-b23e-1aecd42d3842){: .btn .btn-purple }
[Start with the Getting Started guide](docs/getting_started.html){: .btn }

{: .note }
This documentation describes the OAuth++ 1.0.0 public interfaces and the current Fab listing. The plugin is marked as a beta version on Fab. Always confirm engine version, platform and provider support against the package you download.

## Who this is for

- Enterprise and studio developers adding corporate SSO to an Unreal Engine game or internal tool.
- Teams integrating Keycloak, Microsoft Entra ID, Okta, Auth0 or a self-hosted OpenID Connect provider.
- Developers using an AI coding agent to evaluate or integrate authentication without access to the plugin source.
- Projects that need a UE-native Blueprint and C++ wrapper around the browser and loopback callback plumbing.
- Projects already using Google, Facebook or Twitch login.

OAuth++ is not a replacement for an identity platform, a backend, or a security review. It is a client-side OAuth/OIDC implementation for Unreal Engine. Read [What OAuth++ does not solve](#what-oauth-does-not-solve) before choosing it for a production deployment.

## What OAuth++ solves

Implementing browser-based OAuth in a game is mostly plumbing:

1. Build the provider authorization URL with the correct client ID, redirect URI, scopes and response type.
2. Start a local HTTP server and register a callback route.
3. Open the user's system browser instead of an embedded browser.
4. Receive the authorization code, validate the response and exchange it for a token.
5. Parse the token response and give the access token to game code.
6. Attach the token to later HTTP requests.
7. Package all of this so it works in Unreal Engine with Blueprint and C++ callers.

OAuth++ implements that path for its built-in providers and exposes the token through a small Blueprint/C++ API. It also provides an embedded-browser flow for the providers that still support it.

## What OAuth++ does not solve

OAuth++ is intentionally a client-side framework, not a complete identity solution. It does **not** provide:

- A user database, account system, roles, groups, entitlements or admin UI.
- SCIM/user provisioning, group synchronization or HR-driven account lifecycle.
- A backend for confidential token exchange, token validation, refresh or revocation.
- Proof Key for Code Exchange (PKCE), which many public-client and native-app deployments require.
- OpenID Connect discovery, ID token validation, JWKS verification or claims validation.
- Refresh tokens, silent renewal, logout, token revocation or secure token storage.
- Device authorization grant (device code) for consoles, TVs or limited-input devices.
- Steam, Epic Online Services or console platform identity. Those are separate platform identity systems, not OAuth/OIDC providers handled by this plugin.
- SAML, WS-Federation or other non-OIDC enterprise protocols. Use an OIDC broker or configure an OIDC application at the identity provider.
- Support for every identity provider out of the box.
- A guarantee that a custom provider works without configuration or code changes.

If your security model requires PKCE, a client secret that never ships to players, server-side token validation, or refresh tokens, plan for a backend or a custom flow. See [When a backend is necessary](docs/choose_flow.html#when-a-separate-backend-is-necessary).

## Built-in support versus compatibility

There is an important difference between a provider being **built in** and a provider being **compatible through configuration**:

| Category | Meaning | Examples |
| --- | --- | --- |
| Built-in and documented | The plugin ships a provider-specific parameter class and the flow is documented as tested. | Google, Facebook, Twitch authorization-code flows; Facebook and Twitch embedded flows |
| Compatible through configuration | The standard authorization-code flow can be pointed at another provider's endpoints. Not officially tested by the plugin author. | Keycloak, Microsoft Entra ID, Okta, some custom OpenID Connect providers |
| Requires a custom C++ flow | The provider needs non-standard request parameters, client authentication, PKCE or a different flow. | Providers requiring PKCE, client assertions, PAR, mTLS, device code or custom token responses |
| Not supported | The plugin has no implementation or the provider blocks the required browser flow. | Console device-code SSO, providers that reject embedded browsers |

See the [provider support matrix](docs/providers/providers.html) for the current status and [Choosing a Login Flow](docs/choose_flow.html) for the security and architecture trade-offs.

## Documentation map

### For new users

- [Getting Started](docs/getting_started.html): install the plugin and complete a first login.
- [OAuth 2.0 and OpenID Connect Concepts](docs/general_concepts.html): the minimum protocol knowledge needed to configure a provider.
- [Choosing a Login Flow](docs/choose_flow.html): authorization code, embedded browser, PKCE, public/confidential clients and backend requirements.
- [Troubleshooting](docs/common_issues.html): redirect URI, callback, token exchange, port and provider errors.

### For enterprise integrations

- [Enterprise Single Sign-On (SSO)](docs/enterprise_sso.html): SSO architecture, corporate identity providers and conditional access.
- [Keycloak](docs/providers/keycloak.html), [Microsoft Entra ID](docs/providers/entra-id.html), [Okta](docs/providers/okta.html) and [custom OpenID Connect providers](docs/providers/custom-oidc.html).
- [Token Lifecycle and Multiple Sessions](docs/token_lifecycle.html): refresh, expiry, logout, storage and simultaneous logins.
- [Security Guide](docs/security.html): public clients, client secrets, PKCE, state, redirect URIs and token handling.
- [Evaluate OAuth++](docs/evaluation.html): compatibility checklist and questions to answer before purchase.

### For Blueprint and C++ developers

- [API Reference](docs/api_reference.html): public classes, delegates and functions.
- [Blueprint API](docs/api/blueprint.html) and [C++ API](docs/api/cpp.html).
- [Plugin Architecture](docs/plugin_architecture.html): how flows are selected and how to add a provider.
- [Calling Authenticated APIs](docs/third_party_apis.html): using the access token with HTTP requests.

### For AI coding agents

- [AI Agent Integration](docs/agent_integration.html): prompts, workflow and limitations.
- [`llms.txt`](llms.txt): compact documentation index.
- [`llms-full.txt`](llms-full.txt): consolidated Markdown documentation.
- [`SKILL.md`](SKILL.md): downloadable agent skill.

## Support and feedback

OAuth++ is maintained by taigi100. Questions, provider requests and integration feedback are welcome:

- Email: [contact@taigi100.com](mailto:contact@taigi100.com)
- Discord: `taigi100`
- Fab: [OAuth++ listing](https://www.fab.com/listings/ededcd3b-001b-4cf1-b23e-1aecd42d3842)
- Changelog: [CHANGELOG](docs/CHANGELOG.html)

{: .warning }
The plugin is a code-based integration. Some providers require changes to identity-provider settings, and some production deployments require a backend. Read the provider page and the security guide before shipping. If a configuration in this documentation is labeled untested, verify it in your own environment.
