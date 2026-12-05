---
title: Evaluate OAuth++
layout: default
nav_order: 14
description: >-
  Evaluate OAuth++ for Unreal Engine before purchase. Compatibility checklist,
  supported flows and providers, what the plugin does and does not provide,
  backend requirements, support contact and Fab listing.
---

# Evaluate OAuth++

Use this page to decide whether OAuth++ fits a project before buying or integrating it. It is a technical evaluation checklist, not a sales claim.

[Get OAuth++ on Fab](https://www.fab.com/listings/ededcd3b-001b-4cf1-b23e-1aecd42d3842){: .btn .btn-purple }

## What you are buying

OAuth++ is a runtime Unreal Engine plugin that implements client-side OAuth 2.0 and OpenID Connect browser flows. It provides:

- A `UEngineSubsystem` login entry point.
- Blueprint and C++ parameter objects.
- Built-in Google, Facebook and Twitch provider classes.
- An external system-browser authorization-code flow.
- An embedded browser flow for Facebook and Twitch.
- A local HTTP callback server and token exchange.
- A UMG browser widget for embedded flows.
- A Blueprint-callable helper for a global `Authorization` header.
- Documentation for enterprise and custom-provider compatibility paths.

It is distributed on Fab as a code plugin. The current listing is marked as a beta version.

## What you still need to build or provide

OAuth++ is not a complete authentication platform. Depending on the project, you may still need:

- An identity provider (Keycloak, Entra ID, Okta, Auth0, Google, Facebook, Twitch or a custom OIDC provider).
- An application/client registration at that provider.
- A backend for confidential token exchange, PKCE, refresh, revocation, logout or token validation.
- A user/account system, roles, entitlements and admin tooling.
- Secure token storage if persistence is required.
- A security review and a deployment plan.
- Platform testing for each target.

If those are already part of your architecture, OAuth++ can remove the Unreal Engine-specific browser/callback/token plumbing. If they are not, budget for them.

## Compatibility checklist

Answer these questions before purchase:

### Engine and platform

- [ ] Which Unreal Engine version do you target?
- [ ] Does the Fab listing for your version include that engine version?
- [ ] Which platforms must ship? Windows, Android, console, mobile, dedicated server?
- [ ] Does the platform have a usable system browser?
- [ ] Does `WebBrowserWidget` work on the target platform if you need embedded login?
- [ ] Have you tested a packaged build on the target platform?

### Identity provider

- [ ] Which provider and version?
- [ ] Is the client public or confidential?
- [ ] Does the provider require PKCE?
- [ ] Does the provider require a client assertion, PAR, mTLS or DPoP?
- [ ] Does the provider allow a loopback redirect URI?
- [ ] Does the provider return a JSON `access_token`?
- [ ] Does the provider require a `scope` parameter at the token endpoint?
- [ ] Does the provider allow the authorization-code flow for your client type?
- [ ] Does the provider require ID-token validation before access?
- [ ] Does the provider require refresh, revocation or logout?

### Security and operations

- [ ] Is a client secret allowed to ship in the game? If not, a backend is required.
- [ ] Is PKCE required? If yes, OAuth++ alone is not sufficient.
- [ ] Where will tokens be stored?
- [ ] Where will tokens be validated?
- [ ] Where will roles and entitlements be enforced?
- [ ] How will logout and token revocation work?
- [ ] How will you rotate secrets?
- [ ] How will you audit access?
- [ ] Have you reviewed the [Security Guide](security.html)?

### Integration

- [ ] Do you need Blueprint, C++ or both?
- [ ] Do you need a custom provider page or a branded login experience?
- [ ] Do you need multiple simultaneous sessions?
- [ ] Do you need multiple identity providers?
- [ ] Do you need account linking?
- [ ] Do you need console/device-code login?

## Fit matrix

| Requirement | OAuth++ fit |
| --- | --- |
| Google, Facebook or Twitch login in a desktop UE project | Good fit for the documented external flows. |
| Keycloak/Entra/Okta with a confidential client and a simple loopback flow | Can be attempted through configuration; not officially tested. |
| Enterprise SSO with MFA and conditional access | The browser flow can work, but production should use a backend for validation and session management. |
| PKCE without a backend | Not supported. |
| Refresh tokens, revocation, SSO logout | Not supported. Use a backend or custom flow. |
| ID-token validation | Not supported. Use a backend. |
| Console or TV login | Not supported. Use device code with a backend. |
| SAML-only enterprise IdP | Not directly supported. Use an OIDC broker or an OIDC application at the IdP. |
| SCIM provisioning or group sync | Not provided. Use the IdP and a backend. |
| Multiple simultaneous provider sessions | Possible in principle, but test carefully and use per-request headers. |
| Embedded Facebook/Twitch login | Supported but not recommended for new work. |
| A provider with a non-standard token request | Requires a custom flow or backend. |

## Why use an existing implementation?

Writing OAuth from scratch in Unreal Engine means implementing and maintaining:

- Authorization URL construction and parameter encoding.
- System browser launch and platform differences.
- A local HTTP server, route binding and lifecycle.
- Callback parsing, error handling and state checks.
- Token exchange requests and JSON parsing.
- Provider-specific quirks and endpoint changes.
- Blueprint exposure and delegate lifetimes.
- Embedded browser widget integration.
- Packaging and platform testing.

OAuth++ already provides a working implementation of the common path and a documented API. That can shorten the first integration and give an agent a concrete API to target. It does not remove the need to understand the security model, provider configuration and backend requirements.

The practical advantage is largest when:

- The project uses Google, Facebook or Twitch.
- The team wants Blueprint and C++ access without writing a browser/callback subsystem.
- The provider is a standard authorization-code provider that can use the compatibility path.
- The team has a backend for the parts the plugin does not cover.

The advantage is smaller when:

- The project requires PKCE with no backend.
- The provider requires a non-standard flow.
- The project needs a full identity/role/entitlement platform.
- The target platform has no browser and needs device code.

## Questions to ask the author

- Is my engine version and target platform supported by the package I am buying?
- Has this provider/version been tested with the current release?
- Does the plugin version I will receive match the API in this documentation?
- Is there a recommended pattern for my provider's client type?
- Are there known issues with my platform's browser or HTTP server?
- Is commercial support available, and what are its terms?

Contact:

- Email: [contact@taigi100.com](mailto:contact@taigi100.com)
- Discord: `taigi100`
- Fab: [OAuth++ listing](https://www.fab.com/listings/ededcd3b-001b-4cf1-b23e-1aecd42d3842)

No response-time, support-plan or SLA is stated in this documentation. Ask the author directly for commercial terms.

## What requires manual verification

The following are based on the public 1.0.0 interfaces and the current Fab listing, but should be verified for the exact package you install:

- Engine version range and target platforms.
- Whether `Win64` versus `Windows`/`Win32` metadata affects your build.
- Android behavior for the system browser and loopback callback.
- Whether the built-in state value is generated and validated in your version.
- Whether concurrent logins on the same or different ports work for your provider.
- Whether Keycloak, Entra ID, Okta and custom OIDC providers accept the compatibility token request.
- Whether the provider requires `scope` at the token endpoint.
- Whether the provider returns `access_token` in the expected JSON shape.
- Provider API versions and endpoint changes.
- Support terms and response times.

## Related pages

- [Getting Started](getting_started.html)
- [Provider support matrix](providers/providers.html)
- [Choosing a Login Flow](choose_flow.html)
- [Security Guide](security.html)
- [AI Agent Integration](agent_integration.html)
- [Troubleshooting](common_issues.html)
