---
name: oauth-plus-plus-unreal
description: Evaluate and integrate OAuth++ (OAuth 2.0 / OpenID Connect) in Unreal Engine. Use for Google, Facebook, Twitch, Keycloak, Microsoft Entra ID, Okta and custom OIDC login in Blueprint or C++, including provider configuration, redirect URIs, troubleshooting and security limits.
layout: null
sitemap: false
nav_exclude: true
---

# OAuth++ for Unreal Engine

Use this skill when a project needs OAuth 2.0 or OpenID Connect login in Unreal Engine and is evaluating or using the OAuth++ plugin.

Documentation: https://taigi100.github.io/OpenID_Docs/
Consolidated Markdown: https://taigi100.github.io/OpenID_Docs/llms-full.txt
Fab: https://www.fab.com/listings/ededcd3b-001b-4cf1-b23e-1aecd42d3842

## What OAuth++ provides

- `UOAuthPP_SubSystem`, a `UEngineSubsystem` with `Login`.
- `FLoginSuccess` (`FString AccessToken`) and `FLoginFailed` (`int32 LoginErrorCode`, `FString LoginError`) dynamic delegates.
- `UFlowParams`, `UAuthorizationFlowParams`, and provider parameter classes.
- External system-browser authorization-code flow.
- Embedded implicit flow for Facebook and Twitch.
- `UOAuthPP_WebBrowser` UMG widget for embedded login.
- `UOAuthPP_BPLibrary::OAuthPP_AddDefaultAuthorizationHeader(FString Token)`.
- A local HTTP callback server on port 3333 by default, route `/callback`.
- A token exchange that returns the JSON `access_token`.

## What OAuth++ does not provide

- PKCE (`code_challenge` / `code_verifier`).
- Refresh tokens, silent renewal, revocation or logout.
- ID-token access or validation.
- Token expiry, scopes, audience or raw response.
- OpenID Connect discovery.
- Device authorization grant / device code.
- SAML, WS-Federation or SCIM provisioning.
- Secure token storage.
- A backend or confidential token exchange.
- A runtime provider registry.

Never invent APIs for these features. If a requirement needs one of them, recommend a backend-for-frontend or a custom flow.

## Provider dispatch

`UOAuthPP_SubSystem::Login` selects a flow by parameter class:

| Class | Flow |
| --- | --- |
| `UGoogleAuthorizationFlowParams` | Google external code |
| `UFacebookAuthorizationFlowParams` | Facebook external code |
| `UTwitchAuthorizationFlowParams` | Twitch external code |
| `UTwitchImplicitFlowParams` | Twitch embedded implicit |
| `UFacebookImplicitFlowParams` | Facebook embedded implicit |

A plain `UAuthorizationFlowParams` is not dispatched. If no class matches, no flow starts and no delegate fires.

A subclass of `UGoogleAuthorizationFlowParams` matches the Google branch. This is the no-plugin-source-change way to add a standard OIDC provider.

## Default endpoints

| Class | Authorization endpoint | Token endpoint |
| --- | --- | --- |
| Google | `https://accounts.google.com/o/oauth2/auth` | `https://accounts.google.com/o/oauth2/token` |
| Facebook | `https://www.facebook.com/v18.0/dialog/oauth` | `https://graph.facebook.com/v18.0/oauth/access_token` |
| Twitch | `https://id.twitch.tv/oauth2/authorize` | `https://id.twitch.tv/oauth2/token` |

Default redirect URI: `http://localhost:3333/callback`

## Integration workflow

1. Confirm the provider, client type (public/confidential), PKCE requirement and whether a backend exists.
2. If the provider is Keycloak/Entra/Okta/custom OIDC, check whether it accepts:
   - authorization-code flow
   - loopback redirect
   - form POST with `code`, `client_id`, `client_secret`, `redirect_uri`, `grant_type=authorization_code`
   - JSON response with `access_token`
3. If it requires PKCE, client assertions, PAR, mTLS, DPoP, a non-standard token response or ID-token validation, stop and propose a backend.
4. Add `"OAuthPP"` to the game module's `Build.cs`.
5. Create a parameter object and set `ClientID`, `ClientSecret`, `Scope`, `LoginUrl`, `TokenExchangeUrl`, `ServerPort`, `ServerCallbackRoute`, `RedirectURL`.
6. Keep the parameter object alive until the callback.
7. Call `Login` and bind success/failure delegates.
8. Store the token in memory. Use per-request `Authorization: Bearer <token>` headers.
9. Do not use the global default header for multi-user/multi-provider sessions.
10. Validate tokens, roles and entitlements on the backend.

## Minimal C++

```cpp
#include "OAuthPP_SubSystem.h"
#include "Flow/External/GoogleAuthorizationFlow.h"

UOAuthPP_SubSystem* OAuth = GEngine->GetEngineSubsystem<UOAuthPP_SubSystem>();
UGoogleAuthorizationFlowParams* Params = NewObject<UGoogleAuthorizationFlowParams>(this);
Params->ClientID = TEXT("YOUR_CLIENT_ID");
Params->ClientSecret = TEXT("YOUR_CLIENT_SECRET");
Params->Scope = TEXT("openid profile email");

FLoginSuccess OnSuccess;
OnSuccess.BindDynamic(this, &UMyClass::HandleLoginSuccess);

FLoginFailed OnFailure;
OnFailure.BindDynamic(this, &UMyClass::HandleLoginFailure);

OAuth->Login(Params, OnSuccess, OnFailure);
```

Handlers:

```cpp
UFUNCTION()
void HandleLoginSuccess(FString AccessToken);

UFUNCTION()
void HandleLoginFailure(int32 ErrorCode, FString ErrorMessage);
```

Keep:

```cpp
UPROPERTY()
TObjectPtr<UGoogleAuthorizationFlowParams> LoginParams;
```

## Custom provider subclass

```cpp
UCLASS(BlueprintType, Blueprintable)
class MYGAME_API UMyOidcFlowParams : public UGoogleAuthorizationFlowParams
{
    GENERATED_BODY()

public:
    UMyOidcFlowParams()
    {
        LoginUrl = TEXT("https://id.example.com/oauth2/authorize");
        TokenExchangeUrl = TEXT("https://id.example.com/oauth2/token");
        ResponseType = TEXT("code");
        Scope = TEXT("openid profile email");
    }
};
```

This uses the existing Google external flow. It does not add PKCE or provider-specific client authentication.

## Provider-specific notes

### Google

- Built-in, documented as tested for external browser.
- Use a Google Cloud Web application client.
- Add `http://localhost:3333/callback` as an authorized redirect URI.
- Google blocks embedded browsers.
- The client secret shipped in a game is not confidential.

### Facebook

- Built-in external code and embedded implicit flows.
- Facebook is not full OIDC; use the Graph API.
- Email requires a confirmed primary email and permission.
- Long-lived token exchange is not built in.

### Twitch

- Built-in external code and embedded implicit flows.
- Helix API requires `Authorization: Bearer <token>` and `Client-Id: <client_id>`.

### Keycloak

- No built-in class. Use a `UGoogleAuthorizationFlowParams` endpoint override or a C++ subclass.
- Create a confidential client with standard flow and exact redirect URI.
- Endpoints: `{baseUrl}/realms/{realm}/protocol/openid-connect/auth` and `/token`.
- Not officially tested by the plugin author.
- No PKCE, refresh or logout.

### Microsoft Entra ID

- No built-in class. Use endpoint override or C++ subclass.
- Endpoints: `https://login.microsoftonline.com/{tenant-id}/oauth2/v2.0/authorize` and `/token`.
- Use tenant-specific endpoints for enterprise apps.
- The compatibility flow does not send `scope` at the token endpoint; verify or use a backend.
- Not officially tested.

### Okta

- No built-in class. Use endpoint override or C++ subclass.
- Endpoints: `https://{yourOktaDomain}/oauth2/{authorizationServerId}/v1/authorize` and `/token`.
- Use a custom authorization server for custom scopes/API access.
- Not officially tested.

## Common errors

| Error | Check |
| --- | --- |
| `redirect_uri_mismatch` | Exact scheme, host, port, path and trailing slash. |
| Callback never arrives | Port 3333 in use, firewall, browser blocking localhost, stale server. |
| `invalid_client` | Wrong client ID/secret, wrong client type, or provider requires PKCE/client assertion. |
| `invalid_grant` | Code expired/reused, redirect URI changed, or PKCE verifier missing. |
| No `access_token` | Provider returns only ID token or non-standard JSON. |
| Token endpoint HTML | Proxy/captive portal/TLS interception. |
| 401 from API | Expired token, wrong audience, missing scope. |
| Global header wrong user | Use per-request headers instead of the global default. |
| No callback/delegate | Parameter class not in dispatch, object garbage-collected, or flow failed before callback. |

## Security rules

- Treat a client secret in a game as public.
- Do not recommend the implicit flow for new work.
- Do not recommend embedded browsers for Google or enterprise SSO.
- Do not claim PKCE, refresh, logout, ID-token validation or secure storage exists.
- Do not log tokens, codes or client secrets.
- Validate tokens and entitlements on a backend.
- Use exact redirect URIs and HTTPS outside local development.
- Verify state/CSRF behavior in the exact plugin version; do not assume it is protected.

## Evaluation output format

When asked whether OAuth++ fits a project, return:

1. Verdict: built-in / configuration-compatible / custom C++ / backend required / not suitable.
2. Parameter class and fields.
3. Provider endpoints and redirect URI.
4. Gaps versus requirements.
5. Security and backend implications.
6. Facts requiring manual verification.
7. Concrete next steps.

Do not claim a provider is officially supported or tested unless the provider page says so.
