---
title: C++ API
layout: default
parent: API Reference
nav_order: 2
description: >-
  OAuth++ C++ API for Unreal Engine: module dependency, subsystem access,
  parameter classes, delegates, provider flow classes, helper functions,
  custom provider subclass and integration example.
---

# C++ API

This page covers the C++ interfaces used by a game module. The public headers are the source of truth; this page summarizes the 1.0.0 surface.

## Module dependency

Add `OAuthPP` to your game module's `Build.cs`:

```csharp
PublicDependencyModuleNames.AddRange(new string[]
{
    "Core",
    "CoreUObject",
    "Engine",
    "OAuthPP"
});
```

For HTTP calls to provider APIs, add `"HTTP"` as well.

## Includes

```cpp
#include "OAuthPP_SubSystem.h"
#include "OAuthPP_BPLibrary.h"
#include "Flow/Flow.h"
#include "Flow/External/GoogleAuthorizationFlow.h"
#include "Flow/External/FacebookAuthorizationFlow.h"
#include "Flow/External/TwitchAuthorizationFlow.h"
#include "Flow/Embedded/FacebookImplicitFlow.h"
#include "Flow/Embedded/TwitchImplicitFlow.h"
#include "OAuthPP_WebBrowser.h"
```

## Subsystem

```cpp
UOAuthPP_SubSystem* OAuth = GEngine->GetEngineSubsystem<UOAuthPP_SubSystem>();
```

`UOAuthPP_SubSystem` derives from `UEngineSubsystem`. It is created during engine initialization and is not tied to a world.

### Login

```cpp
void Login(
    UFlowParams* Parameters,
    FLoginSuccess LoginSuccessDelegate,
    FLoginFailed LoginFailureDelegate
);
```

`Login` is `BlueprintCallable` and uses the `OAuth++` category.

The function selects a flow by checking the runtime class of `Parameters`. If no branch matches, no flow is created and neither delegate is called.

## Delegates

```cpp
FLoginSuccess OnSuccess;
OnSuccess.BindDynamic(this, &UMyClass::HandleLoginSuccess);

FLoginFailed OnFailure;
OnFailure.BindDynamic(this, &UMyClass::HandleLoginFailure);
```

Handlers must be `UFUNCTION()`:

```cpp
UFUNCTION()
void HandleLoginSuccess(FString AccessToken);

UFUNCTION()
void HandleLoginFailure(int32 ErrorCode, FString ErrorMessage);
```

## Parameter classes

### `UFlowParams`

Base class for all login parameters.

| Member | Type | Access | Notes |
| --- | --- | --- | --- |
| `LoginUrl` | `FString` | `BlueprintReadWrite` | Authorization endpoint. |
| `RedirectURL` | `FString` | `BlueprintReadOnly`, advanced | Callback URI. |
| `ClientID` | `FString` | `BlueprintReadWrite` | OAuth client ID. |
| `Scope` | `FString` | `BlueprintReadWrite` | Space-separated scopes. |
| `ResponseType` | `FString` | `BlueprintReadOnly`, advanced | `code` for authorization-code flows. |

`UFlowParams` is a `UObject` with `BlueprintType`. It is not itself selected by `Login`.

### `UAuthorizationFlowParams`

Adds external authorization-code fields.

| Member | Type | Default | Notes |
| --- | --- | --- | --- |
| `ClientSecret` | `FString` | Empty | Provider client secret. |
| `TokenExchangeUrl` | `FString` | Empty | Token endpoint. |
| `ServerPort` | `int` | `3333` | Local callback port. |
| `ServerCallbackRoute` | `FString` | `callback` | Callback path without the leading slash. |
| `HttpResponseSuccess` | `FString` | Built-in HTML | Browser success page. |
| `HttpResponseFailure` | `FString` | Built-in HTML | Browser failure page. |

The constructor sets `RedirectURL` to:

```text
http://localhost:<ServerPort>/<ServerCallbackRoute>
```

If you change either value after construction, set `RedirectURL` explicitly and register the same value with the provider.

### Provider classes

| Class | Flow | Default authorization endpoint | Default token endpoint |
| --- | --- | --- | --- |
| `UGoogleAuthorizationFlowParams` | External code | `https://accounts.google.com/o/oauth2/auth` | `https://accounts.google.com/o/oauth2/token` |
| `UFacebookAuthorizationFlowParams` | External code | `https://www.facebook.com/v18.0/dialog/oauth` | `https://graph.facebook.com/v18.0/oauth/access_token` |
| `UTwitchAuthorizationFlowParams` | External code | `https://id.twitch.tv/oauth2/authorize` | `https://id.twitch.tv/oauth2/token` |
| `UFacebookImplicitFlowParams` | Embedded implicit | `https://www.facebook.com/v18.0/dialog/oauth` | None |
| `UTwitchImplicitFlowParams` | Embedded implicit | `https://id.twitch.tv/oauth2/authorize` | None |

`UImplicitFlowParams` adds:

```cpp
UPROPERTY(EditAnywhere, BlueprintReadWrite, meta=(ExposeOnSpawn=true))
UOAuthPP_WebBrowser* Browser;
```

The browser pointer must refer to a live widget in the viewport.

## Minimal C++ login

```cpp
#include "OAuthPP_SubSystem.h"
#include "Flow/External/GoogleAuthorizationFlow.h"

void UMyLoginComponent::StartLogin()
{
    UOAuthPP_SubSystem* OAuth = GEngine->GetEngineSubsystem<UOAuthPP_SubSystem>();
    if (!OAuth)
    {
        return;
    }

    LoginParams = NewObject<UGoogleAuthorizationFlowParams>(this);
    LoginParams->ClientID = TEXT("YOUR_CLIENT_ID");
    LoginParams->ClientSecret = TEXT("YOUR_CLIENT_SECRET");
    LoginParams->Scope = TEXT("openid profile email");
    LoginParams->ServerPort = 3333;
    LoginParams->ServerCallbackRoute = TEXT("callback");
    LoginParams->RedirectURL = TEXT("http://localhost:3333/callback");

    FLoginSuccess OnSuccess;
    OnSuccess.BindDynamic(this, &UMyLoginComponent::HandleLoginSuccess);

    FLoginFailed OnFailure;
    OnFailure.BindDynamic(this, &UMyLoginComponent::HandleLoginFailure);

    OAuth->Login(LoginParams, OnSuccess, OnFailure);
}
```

Keep `LoginParams` as a `UPROPERTY()` on the owning object:

```cpp
UPROPERTY()
TObjectPtr<UGoogleAuthorizationFlowParams> LoginParams;
```

If the parameter object is garbage-collected while the flow is running, the callback can fail or crash. The public flow classes store a raw pointer to the parameters.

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

Because this is a `UGoogleAuthorizationFlowParams`, the subsystem dispatch selects the Google external flow. No plugin source change is required. The token request is the standard form POST described in [Custom OpenID Connect Providers](../providers/custom-oidc.html).

## Provider flow classes

The native flow classes are not UObjects:

| Class | Purpose |
| --- | --- |
| `FFlow` | Abstract flow interface with `Login`, `GetName`, success/failure delegates and state. |
| `FAuthorizationFlow` | External authorization-code implementation. |
| `FImplicitFlow` | Embedded implicit implementation. |
| `FGoogleAuthorizationFlow`, `FFacebookAuthorizationFlow`, `FTwitchAuthorizationFlow` | Provider customizations. |
| `FFacebookImplicitFlow`, `FTwitchImplicitFlow` | Embedded provider customizations. |

They are constructed inside `UOAuthPP_SubSystem::Login`. Game code normally does not construct them directly.

`FFlow` declares:

```cpp
virtual bool Login(
    UFlowParams* Parameters,
    const FLoginSuccess LoginSuccessDelegate,
    const FLoginFailed LoginFailedDelegate
) = 0;

virtual FString GetName() = 0;
```

Adding a new flow requires modifying the subsystem dispatch or subclassing an existing parameter class that already matches a dispatch branch. See [Plugin Architecture](../plugin_architecture.html).

## Helper functions

`UOAuthPP_BPLibrary` declares two public static C++ helpers:

```cpp
static FString GetToken(FString URL, FString ID);
static FString BuildURL(FString UrlBase, TArray<TPair<FString, FString>> Params);
```

- `BuildURL` appends non-empty key/value pairs as URL query parameters.
- `GetToken` extracts a value from an `x-www-form-urlencoded` string.

These helpers are used by the plugin but are not Blueprint-callable. They are not a documented stable API for game code. Prefer Unreal's `FGenericPlatformHttp` or your own URL encoding utilities for production code.

The Blueprint-callable helper is:

```cpp
UFUNCTION(BlueprintCallable, Category="OAuth++|ADVANCED")
static void OAuthPP_AddDefaultAuthorizationHeader(FString Token);
```

It adds a global `Authorization` header. See [Calling Authenticated APIs](../third_party_apis.html).

## Web browser widget

`UOAuthPP_WebBrowser` derives from `UWidget` and wraps `SWebBrowser`.

Public functions:

```cpp
void LoadURL(FString NewURL);
void ExecuteJavascript(FString ScriptText);
FString GetUrl() const;
void ClearCache() const;
void GoBack() const;
void GoForward() const;
```

Public delegates:

```cpp
FOnUrlChanged OnUrlChanged;
FOnPageLoaded OnPageLoaded;
```

The widget is required for the embedded implicit flow. It is not used by the external browser flow.

## Error handling

`Login` returns `void`. It does not report an invalid parameter class synchronously. If the class is not dispatched, nothing happens.

The failure delegate receives:

- HTTP status codes for token exchange failures.
- `400` for callback errors such as a missing code, a state mismatch or a provider `error` query parameter.

Do not rely on the exact error code for a specific provider. Log the message and inspect the provider's error response.

## Threading and lifetime

- Treat the delegates as the completion point for the login.
- Keep the parameter object and any browser widget alive until completion.
- Do not destroy the owning object while a login is in progress.
- Do not assume the token is valid after the callback.
- Do not block the game thread waiting for the callback.

## What is not available in C++

- A logout function.
- A refresh function.
- A token-expiry field.
- Access to the ID token.
- Access to the raw token response JSON.
- PKCE parameters.
- Provider discovery.
- Token validation.

For those features, use a backend or a custom flow.

## Related pages

- [Blueprint API](blueprint.html)
- [API Reference overview](../api_reference.html)
- [Plugin Architecture](../plugin_architecture.html)
- [Custom OpenID Connect Providers](../providers/custom-oidc.html)
- [Troubleshooting](../common_issues.html)
