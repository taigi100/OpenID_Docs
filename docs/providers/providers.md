---
title: Providers
layout: default
nav_order: 5
has_children: true
description: >-
  OAuth++ provider support matrix for Unreal Engine: Google, Facebook, Twitch,
  Keycloak, Microsoft Entra ID, Okta and custom OpenID Connect providers.
  Built-in support is separated from untested compatibility.
---

# Providers

This section separates **built-in, documented provider support** from **compatibility through configuration**. Do not assume that a provider is officially tested because its endpoints are compatible with OAuth 2.0.

## Built-in support versus compatibility

| Provider | Built-in parameter class | External browser authorization code | Embedded browser | Verification status |
| --- | --- | --- | --- | --- |
| [Google](google.html) | `UGoogleAuthorizationFlowParams` | Yes | No (Google blocks embedded OAuth) | Documented as tested in the existing OAuth++ documentation. |
| [Facebook](facebook.html) | `UFacebookAuthorizationFlowParams` | Yes | Yes (`UFacebookImplicitFlowParams`) | Documented as tested. |
| [Twitch](twitch.html) | `UTwitchAuthorizationFlowParams` | Yes | Yes (`UTwitchImplicitFlowParams`) | Documented as tested. |
| [Keycloak](keycloak.html) | None | Compatible through endpoint configuration or a C++ subclass | Not recommended | Not officially tested by the plugin author. |
| [Microsoft Entra ID](entra-id.html) | None | Compatible through endpoint configuration or a C++ subclass; tenant policy and token requirements vary | Not recommended | Not officially tested. |
| [Okta](okta.html) | None | Compatible through endpoint configuration or a C++ subclass | Not recommended | Not officially tested. |
| [Custom OpenID Connect](custom-oidc.html) | None | Depends on the provider; standard authorization-code providers can be attempted | Depends on provider | Not officially tested. |
| [Auth0](custom-oidc.html#auth0) | None | Standard OIDC compatibility through endpoint configuration | Not recommended | Not officially tested. |

The Fab listing says "Other providers should work, but not tested." That is a statement of compatibility, not a support guarantee. Treat every non-built-in provider as an integration project with provider-specific testing.

## What "compatible through configuration" means

OAuth++'s external authorization-code flow is generic in practice, even though the built-in parameter classes are provider-specific. `UGoogleAuthorizationFlowParams` performs a standard authorization-code request:

- Authorization endpoint: `LoginUrl`
- Token endpoint: `TokenExchangeUrl`
- Client ID: `ClientID`
- Client secret: `ClientSecret`
- Redirect URI: `RedirectURL`
- Scopes: `Scope`
- Response type: `code`
- Token request: `POST application/x-www-form-urlencoded` with `code`, `client_id`, `client_secret` (when set), `redirect_uri` and `grant_type=authorization_code`

If a provider accepts that shape, you can create a `UGoogleAuthorizationFlowParams` object in Blueprint, override `LoginUrl` and `TokenExchangeUrl`, and point it at the provider. The plugin dispatches it as the Google flow. This is a configuration workaround, not an officially supported generic provider API.

For a cleaner integration, use a C++ subclass of `UGoogleAuthorizationFlowParams` with the provider endpoints as constructor defaults. Because the subclass still casts to `UGoogleAuthorizationFlowParams`, the existing subsystem dispatch selects it without plugin source changes. See [Custom OpenID Connect Providers](custom-oidc.html).

### What the compatibility path does not handle

- PKCE (`code_challenge` / `code_verifier`)
- A `scope` parameter in the token request (some providers require it)
- Client assertions or `private_key_jwt`
- Pushed authorization requests (PAR)
- JARM, mTLS or DPoP
- ID-token validation
- Refresh tokens, revocation or logout
- Providers that return a non-JSON token response or a token field other than `access_token`

If the provider requires any of these, use a backend or a custom flow.

## Provider prerequisites checklist

For any provider, collect these values before touching Unreal Engine:

- [ ] Authorization endpoint URL
- [ ] Token endpoint URL
- [ ] User-info endpoint URL, if you need profile data
- [ ] Client ID
- [ ] Client secret, only if the client is confidential
- [ ] Client type: public or confidential
- [ ] Allowed redirect URI: usually `http://localhost:3333/callback`
- [ ] Scopes: for example `openid profile email`
- [ ] Tenant, realm or organization identifier, if applicable
- [ ] Whether the provider requires PKCE
- [ ] Whether the provider allows loopback redirects
- [ ] Whether the provider requires a `scope` parameter at the token endpoint
- [ ] Whether the provider returns `access_token` in the JSON token response
- [ ] Whether the provider blocks embedded browsers

## Common provider error categories

| Error | Likely cause |
| --- | --- |
| `redirect_uri_mismatch`, `invalid_redirect_uri` | The provider's allowed URI differs from `http://localhost:3333/callback`. |
| `invalid_client` | Wrong client ID/secret, wrong client type, or the provider requires PKCE/client authentication. |
| `invalid_grant` | Code expired, redirect URI changed between requests, code reused, or PKCE verifier missing. |
| `unsupported_response_type` | `ResponseType` is not `code` for the external flow. |
| `invalid_scope` | Scope name is not enabled for the client or tenant. |
| No callback / browser hangs | Port in use, firewall, browser blocked localhost, or the provider rejected the redirect before calling it. |
| Token response has no `access_token` | The provider returned only an ID token or a non-standard response. |
| 401 from a third-party API | Token expired, wrong audience, missing API scope, or the API needs an additional header. |

## Pages

- [Google](google.html)
- [Facebook](facebook.html)
- [Twitch](twitch.html)
- [Keycloak](keycloak.html)
- [Microsoft Entra ID](entra-id.html)
- [Okta](okta.html)
- [Custom OpenID Connect providers](custom-oidc.html)

## Requesting a provider

If you need a provider that is not covered, contact the author with:

- Provider name and version.
- Authorization and token endpoints.
- Whether the client is public or confidential.
- Whether PKCE or another client-authentication method is required.
- The redirect URI and scopes you intend to use.
- The token response shape (redact secrets).

Contact: [contact@taigi100.com](mailto:contact@taigi100.com) or Discord `taigi100`. Enterprise integration questions are welcome; no response-time or support SLA is stated by these docs.
