---
title: Microsoft Entra ID Authentication in Unreal Engine
layout: default
parent: Providers
nav_order: 5
description: >-
  Integrate Microsoft Entra ID (Azure AD) with Unreal Engine using OAuth++.
  Covers app registration, tenant and redirect URI configuration, authorization
  code endpoints, Microsoft Graph scopes, Blueprint and C++ integration,
  troubleshooting and security limitations.
---

# Microsoft Entra ID Authentication in Unreal Engine

OAuth++ does not ship a Microsoft Entra ID-specific parameter class. Entra ID uses standard OpenID Connect and OAuth 2.0 endpoints, so the plugin's authorization-code flow can be pointed at a tenant-specific Entra endpoint. This page describes the compatibility path and the parts that need verification.

{: .warning }
Verification required: Microsoft Entra ID configuration is **not officially tested by the OAuth++ author**. Entra tenant policy, app registration platform type, conditional access and token request requirements vary. Test with a dedicated app registration in a test tenant before production. For production enterprise SSO, a backend-for-frontend is strongly preferred.

## Prerequisites

- A Microsoft Entra tenant.
- Permission to create app registrations, or an app registration created by an administrator.
- OAuth++ enabled in the Unreal Engine project.
- A desktop test machine with a system browser.
- A tenant ID, or a verified tenant domain.
- A decision on whether the application is single-tenant or multi-tenant.

## Entra app registration

1. Open the [Microsoft Entra admin center](https://entra.microsoft.com/).
2. Go to **Applications > App registrations > New registration**.
3. Enter a name, for example `Unreal Game`.
4. Choose the supported account types. For enterprise SSO, **Accounts in this organizational directory only (single tenant)** is the usual choice.
5. Add a redirect URI.
   - For a desktop/native test, choose the **Mobile and desktop applications** platform and add `http://localhost:3333/callback` if the portal accepts it.
   - For a web/confidential client, choose **Web** and add an allowed redirect URI. Microsoft generally requires HTTPS for web redirect URIs, with localhost exceptions; verify the current portal rules for your tenant.
6. Register the app.
7. Copy the **Application (client) ID** and **Directory (tenant) ID**.
8. If you will use a client secret, go to **Certificates & secrets** and create one. Copy the value immediately.
9. Under **Authentication**, confirm the platform and redirect URI.
10. Under **API permissions**, add the scopes your game needs. `openid`, `profile` and `email` are delegated OpenID permissions. Add Microsoft Graph or custom API permissions only if the game calls those APIs.
11. If the tenant uses conditional access, MFA or device compliance, confirm the test user and device meet the policy.

Microsoft documentation:

- [Microsoft identity platform and OAuth 2.0 authorization code flow](https://learn.microsoft.com/en-us/entra/identity-platform/v2-oauth2-auth-code-flow)
- [OpenID Connect on the Microsoft identity platform](https://learn.microsoft.com/en-us/entra/identity-platform/v2-protocols-oidc)
- [Register an application](https://learn.microsoft.com/en-us/entra/identity-platform/quickstart-register-app)

## Endpoints

Use the tenant-specific endpoints, not `common`, for a single-tenant enterprise deployment:

| Endpoint | URL |
| --- | --- |
| Authorization | `https://login.microsoftonline.com/{tenant-id}/oauth2/v2.0/authorize` |
| Token | `https://login.microsoftonline.com/{tenant-id}/oauth2/v2.0/token` |
| OIDC discovery | `https://login.microsoftonline.com/{tenant-id}/v2.0/.well-known/openid-configuration` |
| User info (OIDC) | `https://graph.microsoft.com/oidc/userinfo` |
| Microsoft Graph current user | `https://graph.microsoft.com/v1.0/me` |

`{tenant-id}` can be the directory ID or a verified domain. `common` and `organizations` allow multi-tenant sign-in but are usually the wrong choice for a corporate-only game.

## Scopes

For basic identity:

```text
openid profile email
```

For Microsoft Graph:

```text
openid profile email User.Read
```

For a custom API:

```text
openid profile email api://{api-client-id}/{scope-name}
```

The token request must be consistent with the scopes requested at the authorization endpoint. OAuth++'s Google-compatibility flow sends a standard authorization-code form POST but does **not** send a `scope` parameter in the token request. Entra may still accept the request because scopes were granted at the authorization endpoint, but verify this for your tenant and app registration. If Entra rejects the token request because `scope` is missing, use a backend or a custom flow.

## Compatibility path A: Blueprint-only endpoint override

Use this for a test or internal deployment where a confidential client and client secret are acceptable.

1. Get the **OAuth++ SubSystem**.
2. Construct `UGoogleAuthorizationFlowParams`.
3. Set `LoginUrl` to the tenant authorization endpoint.
4. Set `TokenExchangeUrl` to the tenant token endpoint.
5. Set `ClientID` to the application (client) ID.
6. Set `ClientSecret` to the secret value.
7. Set `Scope` to the delegated scopes.
8. Keep `ResponseType` at `code`.
9. Keep the redirect URI consistent with the app registration.
10. Call **Login**.

| OAuth++ field | Entra value |
| --- | --- |
| `ClientID` | Application (client) ID |
| `ClientSecret` | Client secret value |
| `Scope` | `openid profile email` plus API scopes |
| `LoginUrl` | `https://login.microsoftonline.com/{tenant-id}/oauth2/v2.0/authorize` |
| `TokenExchangeUrl` | `https://login.microsoftonline.com/{tenant-id}/oauth2/v2.0/token` |
| `ResponseType` | `code` |
| `RedirectURL` | The redirect URI registered in Entra |
| `ServerPort` | `3333` unless the redirect URI says otherwise |
| `ServerCallbackRoute` | `callback` unless the redirect URI says otherwise |

## Compatibility path B: C++ provider subclass

```cpp
// MyEntraFlowParams.h
#pragma once

#include "CoreMinimal.h"
#include "Flow/External/GoogleAuthorizationFlow.h"
#include "MyEntraFlowParams.generated.h"

UCLASS(BlueprintType, Blueprintable)
class MYGAME_API UMyEntraFlowParams : public UGoogleAuthorizationFlowParams
{
    GENERATED_BODY()

public:
    UMyEntraFlowParams()
    {
        LoginUrl = TEXT("https://login.microsoftonline.com/YOUR_TENANT_ID/oauth2/v2.0/authorize");
        TokenExchangeUrl = TEXT("https://login.microsoftonline.com/YOUR_TENANT_ID/oauth2/v2.0/token");
        ResponseType = TEXT("code");
        Scope = TEXT("openid profile email");
    }
};
```

The subclass is dispatched as a `UGoogleAuthorizationFlowParams`, so the plugin uses its standard external authorization-code flow. It does not add Entra-specific client assertions, PKCE or token validation.

## Blueprint integration

Follow the [external browser flow](../login_flows/external_browser.html):

1. Construct the parameter object.
2. Set the client ID, secret, scope and endpoints.
3. Keep the object referenced until the callback.
4. Call **Login** and bind the delegates.
5. Store the access token in memory.

Do not embed a production client secret in a Blueprint that ships with the game. A Blueprint value is still extractable from the package.

## C++ integration

```cpp
#include "OAuthPP_SubSystem.h"
#include "MyEntraFlowParams.h"

UOAuthPP_SubSystem* OAuth = GEngine->GetEngineSubsystem<UOAuthPP_SubSystem>();
UMyEntraFlowParams* Params = NewObject<UMyEntraFlowParams>(this);
Params->ClientID = TEXT("YOUR_APPLICATION_CLIENT_ID");
Params->ClientSecret = TEXT("YOUR_CLIENT_SECRET");
Params->Scope = TEXT("openid profile email");

FLoginSuccess OnSuccess;
OnSuccess.BindDynamic(this, &UMyClass::HandleLoginSuccess);

FLoginFailed OnFailure;
OnFailure.BindDynamic(this, &UMyClass::HandleLoginFailure);

OAuth->Login(Params, OnSuccess, OnFailure);
```

## Calling Microsoft Graph

Use the access token with the Graph endpoint that matches the granted scope:

```text
GET https://graph.microsoft.com/v1.0/me
Authorization: Bearer <access_token>
```

Depending on the scopes, the response can include `displayName`, `mail`, `userPrincipalName`, `id` and other fields. The OIDC user-info endpoint (`https://graph.microsoft.com/oidc/userinfo`) can also return standard claims.

The access token's audience must match the API. A token issued for Microsoft Graph is not valid for a custom API, and a custom API token is not valid for Graph. Request the correct resource scope.

## Enterprise SSO behavior

Entra handles the interactive part of SSO:

- The user signs in to the system browser.
- Existing Entra sessions can complete sign-in without a new password.
- MFA and conditional access prompts appear in the browser.
- Tenant restrictions, user assignment and device compliance remain enforced by Entra.

OAuth++ does not bypass or interpret those policies. It receives the result of the browser flow. If the tenant blocks the app, the user, the device or the redirect URI, the login fails before the game receives a token.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| `AADSTS50011` redirect URI mismatch | The redirect URI in the app registration must exactly match the plugin's `RedirectURL`. |
| `AADSTS700016` application not found | Wrong client ID or wrong tenant. Use the tenant-specific endpoint. |
| `AADSTS7000215` invalid client secret | Wrong secret value, expired secret, or the secret belongs to another app. |
| `AADSTS65001` consent required | An administrator or user must consent to the requested scopes. |
| `AADSTS9002326` cross-origin token redemption | The redirect URI platform or token request shape does not match the app registration. Check whether the app is registered as a web or native client. |
| `invalid_grant` | Code expired or reused, redirect URI changed, or PKCE/client authentication requirements differ. |
| Token request fails because `scope` is missing | The compatibility flow does not send `scope` at the token endpoint. Use a backend or custom flow. |
| Graph returns 401 | Wrong audience, expired token, or the token was issued for a different resource. |
| Graph returns 403 | Missing delegated permission or admin consent. |
| Conditional access blocks login | The user, device or location does not satisfy tenant policy. |
| Works for an admin but not a normal user | User assignment, consent or policy restrictions. |

## Security considerations

- A client secret embedded in a game is not confidential. For production, use a backend-for-frontend or a public-client flow with PKCE that OAuth++ does not provide.
- Entra supports PKCE for native apps. OAuth++ does not implement PKCE, so do not describe the plugin as a PKCE client.
- OAuth++ does not validate ID tokens, issuer, audience, nonce or signing keys. Validate tokens on a backend.
- Use tenant-specific endpoints for corporate apps. `common` allows accounts from other tenants unless the app is configured otherwise.
- Do not treat a client-side `displayName` or email as an authorization decision. Use server-side group, role or app-role checks.
- Do not log tokens or include them in telemetry.
- Keep client secrets in a secure secret store, not in source control or shipped config.

## Known limitations

- No Entra-specific parameter class.
- No PKCE.
- No client assertions or certificate-based client authentication.
- No token request `scope` parameter in the compatibility flow.
- No ID-token validation.
- No refresh, revocation or logout.
- No Microsoft Graph wrapper.
- No official test coverage by the plugin author.
- Conditional access and tenant policy can make a configuration that works in one tenant fail in another.

## Official Microsoft documentation

- [Microsoft identity platform authorization code flow](https://learn.microsoft.com/en-us/entra/identity-platform/v2-oauth2-auth-code-flow)
- [OpenID Connect on Microsoft identity platform](https://learn.microsoft.com/en-us/entra/identity-platform/v2-protocols-oidc)
- [Register an application](https://learn.microsoft.com/en-us/entra/identity-platform/quickstart-register-app)
- [Microsoft Graph permissions](https://learn.microsoft.com/en-us/graph/permissions-reference)
