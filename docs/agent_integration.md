---
title: AI Coding Agent Integration
layout: default
nav_order: 13
description: >-
  Use AI coding agents to evaluate and integrate OAuth++ in Unreal Engine.
  llms.txt, llms-full.txt, SKILL.md, example prompts, compatibility checks and
  limitations for coding agents.
---

# AI Coding Agent Integration

OAuth++ is documented so that a coding agent can evaluate compatibility and write an integration without access to the plugin source before purchase. This page explains which files to give an agent, what an agent can and cannot infer, and prompts that produce useful results.

The documentation is intentionally available as plain text and server-rendered HTML. It does not require JavaScript to read the technical content.

## Files for agents

| File | Use |
| --- | --- |
| [`llms.txt`](../llms.txt) | Compact index of the documentation with links. Start here. |
| [`llms-full.txt`](../llms-full.txt) | Consolidated Markdown documentation for retrieval and analysis. |
| [`SKILL.md`](../SKILL.md) | Downloadable agent skill with the API surface, workflow and pitfalls. |
| [API Reference](api_reference.html) | Human-readable public API overview. |
| [C++ API](api/cpp.html) | Exact classes, delegates and examples. |
| [Blueprint API](api/blueprint.html) | Blueprint nodes, parameter fields and examples. |
| [Provider support matrix](providers/providers.html) | Built-in support versus compatibility. |
| [Security Guide](security.html) | Limits that affect whether OAuth++ is suitable. |

The `.txt` and `SKILL.md` files are static files. They can be downloaded with a normal HTTP request and do not require a browser or JavaScript.

## What an agent can determine from the docs

An agent can:

- Identify the supported public classes and delegates.
- Determine which providers are built in versus compatible through configuration.
- Generate a Blueprint node sequence or a C++ call site.
- Determine that a provider requires a backend or custom flow.
- Check whether a requested feature (PKCE, refresh, logout, ID-token validation) exists.
- Produce a configuration checklist for an identity provider.
- Identify likely causes of redirect URI, port and token exchange failures.
- Draft a backend-assisted architecture when the plugin is insufficient.

An agent cannot:

- Verify that a specific provider works without testing it.
- Guarantee that a provider's current UI or API matches this documentation.
- Inspect your private identity-provider configuration.
- Validate a token or make an authorization decision.
- Promise security, compliance or support terms.
- Know the exact version of OAuth++ in your project unless you tell it.

## Compatibility evaluation prompt

Use this before writing code:

```text
You are evaluating OAuth++ for an Unreal Engine project.

Read:
- https://taigi100.github.io/OpenID_Docs/llms-full.txt
- https://taigi100.github.io/OpenID_Docs/docs/providers/providers.html

Project requirements:
- Unreal Engine version: <version>
- Target platforms: <platforms>
- Identity provider: <provider and version>
- Client type: <public or confidential>
- Redirect URI: <uri>
- Scopes: <scopes>
- Required features: <PKCE / refresh / logout / ID-token validation / SSO / device code>
- Backend availability: <yes/no>

Produce:
1. Whether OAuth++ can implement the flow with built-in support, configuration compatibility, a custom flow, or not at all.
2. Which parameter class and fields to use.
3. Which requirements are not met by the plugin.
4. Whether a backend is required.
5. A list of facts that must be verified with the provider and plugin author.
Do not invent APIs or claim official support for an untested provider.
```

## Integration prompt: Google

```text
Integrate Google OAuth 2.0 login into this Unreal Engine project using OAuth++.

Constraints:
- Use the external system-browser authorization-code flow.
- Use UGoogleAuthorizationFlowParams.
- Do not add PKCE or refresh; OAuth++ does not provide them.
- Keep the parameter object alive until the callback.
- Use per-request Authorization headers, not the global default header.
- Add a clear failure UI and log the error code/message without logging tokens.

Read the current docs first:
https://taigi100.github.io/OpenID_Docs/docs/providers/google.html

Show the C++ component code and the Blueprint steps separately.
Point out the Google Cloud redirect URI that must be registered.
```

## Integration prompt: Keycloak or a custom OIDC provider

```text
Integrate a Keycloak realm into this Unreal Engine project using OAuth++.

Read:
https://taigi100.github.io/OpenID_Docs/docs/providers/keycloak.html
https://taigi100.github.io/OpenID_Docs/docs/providers/custom-oidc.html

Requirements:
- Use the standard authorization-code flow with a confidential client.
- Use a C++ subclass of UGoogleAuthorizationFlowParams with the realm endpoints as defaults.
- Do not modify the OAuth++ plugin source.
- Keep the redirect URI at http://localhost:3333/callback unless there is a concrete reason to change it.
- State clearly that the provider configuration is untested by the plugin author.
- List the Keycloak client settings and the exact redirect URI.

If the provider requires PKCE, stop and propose a backend-for-frontend instead.
```

## Debugging prompt

```text
Debug this OAuth++ login failure.

Facts:
- Engine version: <version>
- OAuth++ version: <version>
- Provider: <provider>
- Parameter class: <class>
- Redirect URI registered at provider: <uri>
- OAuth++ RedirectURL: <uri>
- ServerPort and route: <values>
- Browser behavior: <what happens>
- Provider error: <error code and description>
- Token endpoint response: <status and redacted body>
- Game log: <redacted lines>

Read https://taigi100.github.io/OpenID_Docs/docs/common_issues.html.
Produce the most likely causes in order, a minimal test for each, and the exact values to compare.
Do not ask for tokens, client secrets or personal data.
```

## Security review prompt

```text
Review this proposed OAuth++ integration for security issues.

Read:
https://taigi100.github.io/OpenID_Docs/docs/security.html
https://taigi100.github.io/OpenID_Docs/docs/choose_flow.html

Facts:
- Client type: <public/confidential>
- Is a client secret shipped in the game? <yes/no>
- Is PKCE required? <yes/no>
- Is a backend available? <yes/no>
- Token storage: <where>
- Token validation: <where>
- Logout/revocation requirements: <requirements>

Identify requirements OAuth++ does not meet and propose a backend or custom-flow solution.
Do not claim that OAuth++ provides security guarantees it does not document.
```

## Using `SKILL.md`

`SKILL.md` is a compact operational guide for a coding agent. Download it and place it where your agent loads skills, or include it in the agent's context. It contains:

- The public API surface.
- The provider dispatch behavior.
- A step-by-step integration workflow.
- Common failure modes.
- Security constraints.
- A checklist for determining whether a backend is required.

Do not treat the skill as a substitute for testing. It is documentation, not a runtime component.

## HTML and JavaScript

The documentation content is server-rendered by Jekyll. Page text, headings, tables and code blocks are present in the HTML response. The search box and Mermaid diagrams use JavaScript, but the technical content does not depend on them.

For agents that prefer Markdown, use [`llms-full.txt`](../llms-full.txt). For a compact index, use [`llms.txt`](../llms.txt).

## Limits of AI-assisted integration

- An agent can generate code that compiles but is insecure. Review the security decisions.
- An agent may assume a provider endpoint or token response shape. Check the provider's current documentation.
- An agent may copy a client secret into source control. Use environment-specific configuration and secret management.
- An agent may claim that a provider is "supported" because the endpoints look compatible. Use the support matrix and test.
- An agent cannot verify enterprise SSO policy, conditional access or tenant configuration.
- An agent cannot test a packaged build on your target platform.

## Related pages

- [Evaluate OAuth++](evaluation.html)
- [Provider support matrix](providers/providers.html)
- [Security Guide](security.html)
- [Troubleshooting](common_issues.html)
