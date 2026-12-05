---
title: Getting Started
layout: default
nav_order: 2
description: >-
  Install OAuth++ in Unreal Engine and complete a first OAuth 2.0 or OpenID
  Connect login with a system browser, a localhost callback and a Blueprint or
  C++ login call.
---

# Getting Started

This guide takes you from an empty project to a working login. It uses the system-browser authorization-code flow because it is the recommended flow for the providers that OAuth++ supports directly. The example uses Google, but the same steps apply to Facebook, Twitch and the provider-compatibility paths described in the provider section.

The two halves of the setup are separate:

1. **Identity provider configuration**: register an application/client with the provider and configure its redirect URI.
2. **Unreal Engine configuration**: enable the plugin, create a parameter object and call `Login`.

Most failed first attempts are caused by a mismatch between those two halves, usually the redirect URI.

## Before you start

You need:

- An Unreal Engine project. The current Fab listing advertises UE 5.1 through UE 5.8; confirm the version you download supports your engine.
- OAuth++ installed from [Fab](https://www.fab.com/listings/ededcd3b-001b-4cf1-b23e-1aecd42d3842).
- The `WebBrowserWidget` plugin available. OAuth++ declares it as a dependency.
- A provider application/client. For the first test, use a provider you can configure quickly.
- A desktop platform for the first test. The existing documentation describes Windows testing; the Fab listing also lists Android. Verify other platforms before committing to them.

### Decide the redirect URI first

For the external-browser flow, OAuth++ starts a local HTTP server. With the default parameters the callback is:

```text
http://localhost:3333/callback
```

The identity provider must allow exactly that URI. Keep the following consistent:

- The provider's allowed redirect URI.
- `UAuthorizationFlowParams::RedirectURL`.
- `UAuthorizationFlowParams::ServerPort`.
- `UAuthorizationFlowParams::ServerCallbackRoute`.

The default constructor sets `RedirectURL` to `http://localhost:<ServerPort>/<ServerCallbackRoute>`. If you change the port or route, verify that `RedirectURL` also changes or set it explicitly in C++.

{: .warning }
Do not use a wildcard redirect URI or an open redirect. Use the exact loopback URI for development and a controlled HTTPS redirect for a backend-assisted production flow.

## Step 1: Install and enable OAuth++

1. Add OAuth++ to your project from Fab.
2. Open **Edit > Plugins** and enable **OAuth++**.
3. Confirm that **WebBrowserWidget** is enabled. OAuth++ uses it for the embedded browser flow and declares it as a plugin dependency.
4. Restart the editor.
5. If your project is a C++ project and you call the API from C++, add `"OAuthPP"` to your module's `Build.cs` dependencies.

```csharp
PublicDependencyModuleNames.AddRange(new string[]
{
    "Core",
    "CoreUObject",
    "Engine",
    "OAuthPP"
});
```

For a Blueprint-only project, no `Build.cs` change is required.

## Step 2: Configure the identity provider

The exact screens depend on the provider. The values you need are the same:

| Provider setting | Value for the first test | Where it goes in OAuth++ |
| --- | --- | --- |
| Client ID | The provider's application/client ID | `ClientID` |
| Client secret | The provider's client secret, if the client type requires one | `ClientSecret` |
| Redirect URI | `http://localhost:3333/callback` | Must match the callback server |
| Scopes | Provider-specific, for example `openid profile email` | `Scope` |
| Authorization endpoint | Provider login URL | `LoginUrl` |
| Token endpoint | Provider token exchange URL | `TokenExchangeUrl` |
| Response type | `code` for authorization code | `ResponseType` |

For Google, follow [Google's OAuth 2.0 web server guide](https://developers.google.com/identity/protocols/oauth2/web-server) and create a **Web application** client. Add `http://localhost:3333/callback` to **Authorized redirect URIs**.

For provider-specific setup, see:

- [Google](providers/google.html)
- [Facebook](providers/facebook.html)
- [Twitch](providers/twitch.html)
- [Keycloak](providers/keycloak.html)
- [Microsoft Entra ID](providers/entra-id.html)
- [Okta](providers/okta.html)
- [Custom OpenID Connect](providers/custom-oidc.html)

{: .note }
The built-in provider classes contain default authorization and token endpoints. If you use a different provider, you can override `LoginUrl` and `TokenExchangeUrl` with the provider's endpoints. That compatibility path is not officially tested for every provider. See [Built-in support versus compatibility](providers/providers.html#built-in-support-versus-compatibility).

## Step 3: Call Login from Blueprint

The Blueprint call has four parts:

1. Get the **OAuth++ SubSystem**.
2. Construct a provider-specific parameter object.
3. Fill in the client and redirect values.
4. Call **Login** and bind success and failure events.

### 3.1 Get the subsystem

Use **Get OAuth++ SubSystem**. In C++ this is an engine subsystem:

```cpp
UOAuthPP_SubSystem* OAuth = GEngine->GetEngineSubsystem<UOAuthPP_SubSystem>();
```

### 3.2 Construct the parameter object

Use **Construct Object from Class** with the provider-specific class:

| Provider/flow | Parameter class |
| --- | --- |
| Google authorization code | `UGoogleAuthorizationFlowParams` |
| Facebook authorization code | `UFacebookAuthorizationFlowParams` |
| Twitch authorization code | `UTwitchAuthorizationFlowParams` |
| Facebook embedded browser | `UFacebookImplicitFlowParams` |
| Twitch embedded browser | `UTwitchImplicitFlowParams` |

For a first test, use `UGoogleAuthorizationFlowParams` with Google. The class already sets the Google endpoints and `ResponseType` to `code`.

### 3.3 Fill in the public fields

Set at least:

- `ClientID`
- `ClientSecret` if the provider requires a secret
- `Scope`
- `ServerPort` and the callback route if you are not using `3333` and `callback`
- `LoginUrl` and `TokenExchangeUrl` if you are using a non-default provider

Keep the parameter object referenced by your game until the login callback completes. The plugin stores flow state in native objects; a temporary Blueprint object that is garbage-collected can break the callback. A Blueprint variable or a `UPROPERTY()` in C++ is sufficient.

### 3.4 Bind Login

Call **Login** on the OAuth++ SubSystem. It takes:

- `Parameters`: the parameter object.
- `Login Success Delegate`: receives `AccessToken` (`FString`).
- `Login Failure Delegate`: receives `LoginErrorCode` (`int32`) and `LoginError` (`FString`).

The success callback means the token exchange completed and the plugin found an `access_token` field in the provider's JSON response. It does not mean the token was validated, that the user has the expected role, or that the token is still valid later.

Existing Blueprint examples:

- [External browser example](login_flows/external_browser.html)
- [Embedded browser example](login_flows/embedded_browser.html)

## Step 4: Call Login from C++

The following example uses the Google authorization-code parameter class. It is a complete minimal call; replace the IDs and scopes.

```cpp
// MyLoginComponent.h
#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "MyLoginComponent.generated.h"

class UGoogleAuthorizationFlowParams;

UCLASS(ClassGroup=(Custom), meta=(BlueprintSpawnableComponent))
class MYGAME_API UMyLoginComponent : public UActorComponent
{
    GENERATED_BODY()

public:
    UFUNCTION(BlueprintCallable, Category = "Auth")
    void StartLogin();

private:
    UFUNCTION()
    void HandleLoginSuccess(FString AccessToken);

    UFUNCTION()
    void HandleLoginFailure(int32 ErrorCode, FString ErrorMessage);

    UPROPERTY()
    TObjectPtr<UGoogleAuthorizationFlowParams> LoginParams;
};
```

```cpp
// MyLoginComponent.cpp
#include "MyLoginComponent.h"

#include "OAuthPP_SubSystem.h"
#include "Flow/External/GoogleAuthorizationFlow.h"

void UMyLoginComponent::StartLogin()
{
    UOAuthPP_SubSystem* OAuth = GEngine->GetEngineSubsystem<UOAuthPP_SubSystem>();
    if (!OAuth)
    {
        UE_LOG(LogTemp, Error, TEXT("OAuth++ subsystem is unavailable"));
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

void UMyLoginComponent::HandleLoginSuccess(FString AccessToken)
{
    UE_LOG(LogTemp, Log, TEXT("Login succeeded; access token length: %d"), AccessToken.Len());
    // Store the token in memory and use it for HTTP requests.
    // Do not log the token itself.
}

void UMyLoginComponent::HandleLoginFailure(int32 ErrorCode, FString ErrorMessage)
{
    UE_LOG(LogTemp, Warning, TEXT("Login failed (%d): %s"), ErrorCode, *ErrorMessage);
}
```

`RedirectURL` is marked `BlueprintReadOnly` in the public header but is still an `EditAnywhere` property. In C++ you can set it explicitly. If you change the port, set both the port and the URI consistently.

## Step 5: Verify the login

Run the game in a development build and press the login control. The expected sequence is:

1. The system browser opens on the provider's authorization page.
2. The user signs in and consents.
3. The provider redirects to `http://localhost:3333/callback?code=...`.
4. OAuth++ exchanges the code for a token.
5. The browser shows the configured success page.
6. The success delegate fires with the access token.

If the browser never opens, the callback never arrives, or the token exchange fails, use [Troubleshooting](common_issues.html). The most common causes are:

- Redirect URI mismatch.
- Port 3333 already in use.
- The provider requires PKCE and the plugin did not send a code verifier.
- The provider returns an ID token but no `access_token`.
- The client is public but the plugin sent a client secret or the provider refuses the client type.
- A corporate proxy or TLS certificate is blocking the token request.

## Step 6: Use the token

### Recommended: set the header per request

Set the `Authorization` header on the HTTP request that needs it:

```text
Authorization: Bearer <access_token>
```

This is the safest option when you have more than one session or more than one provider.

### Optional: add a global default header

OAuth++ exposes a Blueprint-callable helper:

```cpp
UOAuthPP_BPLibrary::OAuthPP_AddDefaultAuthorizationHeader(AccessToken);
```

It adds `Authorization: Bearer <token>` to all future requests made through Unreal's HTTP module. Unreal does not provide a reliable API for removing a default header, so this is difficult to undo. Prefer per-request headers unless the project has exactly one identity and one session.

See [Calling Authenticated APIs](third_party_apis.html) for examples.

## What success does not mean

A successful `Login` callback does not prove:

- That the token is valid for your backend.
- That the user has the role or entitlement your game expects.
- That the token has not expired.
- That the token belongs to the tenant or audience you intended.
- That the user completed multi-factor authentication for the action you are about to authorize.

For any authority decision, validate the token on a backend or trusted service. If you only need a display name or email in the client, use the provider's user-info endpoint and treat the result as untrusted UI data.

## Next steps

- [Choose a flow](choose_flow.html) before moving from a prototype to production.
- Read the [Security Guide](security.html).
- Read [Token Lifecycle and Multiple Sessions](token_lifecycle.html).
- For a custom provider, read [Custom OpenID Connect Providers](providers/custom-oidc.html).
- For AI-assisted integration, download [`SKILL.md`](../SKILL.md) and use the prompts in [AI Agent Integration](agent_integration.html).
