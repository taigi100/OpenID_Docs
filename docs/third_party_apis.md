---
title: Calling Authenticated APIs from Unreal Engine
layout: default
nav_order: 8
description: >-
  Use an OAuth++ access token to call Google, Facebook, Twitch, Keycloak,
  Microsoft Graph, Okta or a custom API from Unreal Engine Blueprint and C++.
  Per-request headers, global headers, token expiry and security.
---

# Calling Authenticated APIs from Unreal Engine

After a successful login, OAuth++ returns an access token. Your game uses that token as a bearer token in HTTP requests:

```text
Authorization: Bearer <access_token>
```

This page covers the practical integration. It does not replace the provider's API documentation.

## Set the header per request

Per-request headers are the recommended approach, especially when the game can have more than one session or identity provider.

### C++ with Unreal's HTTP module

```cpp
#include "HttpModule.h"
#include "Interfaces/IHttpRequest.h"
#include "Interfaces/IHttpResponse.h"

void UMyApiClient::RequestProfile(const FString& AccessToken)
{
    TSharedRef<IHttpRequest, ESPMode::ThreadSafe> Request = FHttpModule::Get().CreateRequest();
    Request->SetURL(TEXT("https://openidconnect.googleapis.com/v1/userinfo"));
    Request->SetVerb(TEXT("GET"));
    Request->SetHeader(TEXT("Authorization"), FString::Printf(TEXT("Bearer %s"), *AccessToken));

    Request->OnProcessRequestComplete().BindLambda(
        [](FHttpRequestPtr, FHttpResponsePtr Response, bool bSuccess)
        {
            if (!bSuccess || !Response.IsValid())
            {
                UE_LOG(LogTemp, Warning, TEXT("Profile request failed"));
                return;
            }

            if (Response->GetResponseCode() == 401)
            {
                // Token expired or invalid. Re-login or refresh through your backend.
                return;
            }

            UE_LOG(LogTemp, Log, TEXT("Profile response: %s"), *Response->GetContentAsString());
        });

    Request->ProcessRequest();
}
```

Do not log the token. In production, avoid logging the full profile response if it contains personal data.

### Blueprint

In your HTTP plugin of choice, set a header on the request before sending it:

| Header | Value |
| --- | --- |
| `Authorization` | `Bearer <AccessToken>` |

OAuth++ itself does not provide a Blueprint HTTP request node. The optional VaRest-based example project demonstrates calling APIs after login, but VaRest is not a dependency of OAuth++.

## Optional global default header

OAuth++ exposes:

```cpp
UOAuthPP_BPLibrary::OAuthPP_AddDefaultAuthorizationHeader(FString Token);
```

It adds `Authorization: Bearer <Token>` to all future requests made through Unreal's HTTP module. It is Blueprint-callable under **OAuth++ > ADVANCED**.

Use it only when:

- The game has exactly one identity provider and one active session.
- You understand that it affects every HTTP request in the process.
- You can tolerate the header remaining until the process exits.

Unreal's HTTP module does not provide a reliable API to remove a default header. Passing an empty token sets an empty `Authorization` value; it does not restore the previous state. Prefer per-request headers.

## Provider-specific examples

### Google

```text
GET https://openidconnect.googleapis.com/v1/userinfo
Authorization: Bearer <access_token>
```

This returns OIDC claims if the `openid`, `profile` and `email` scopes were granted.

### Facebook

```text
GET https://graph.facebook.com/v18.0/me?fields=id,name,email
Authorization: Bearer <access_token>
```

The email field requires a confirmed primary email and the appropriate permission.

### Twitch

```text
GET https://api.twitch.tv/helix/users
Authorization: Bearer <access_token>
Client-Id: <client_id>
```

Twitch Helix requires the `Client-Id` header in addition to the bearer token.

### Keycloak

```text
GET {baseUrl}/realms/{realm}/protocol/openid-connect/userinfo
Authorization: Bearer <access_token>
```

Use the realm's discovery document to confirm the exact user-info endpoint.

### Microsoft Graph

```text
GET https://graph.microsoft.com/v1.0/me
Authorization: Bearer <access_token>
```

The token audience must be Microsoft Graph. A token issued for a custom API will not work with Graph.

### Okta

```text
GET https://{yourOktaDomain}/oauth2/{authorizationServerId}/v1/userinfo
Authorization: Bearer <access_token>
```

Use the authorization server that issued the token.

### Custom API

```text
GET https://api.example.com/v1/player/profile
Authorization: Bearer <access_token>
```

The resource server must validate the token signature, issuer, audience, expiry and scopes. Do not trust a token merely because it is a JWT.

## Token expiry and 401 handling

OAuth++ does not expose the access token's expiry time or a refresh API. Handle expiry explicitly:

1. Treat HTTP `401 Unauthorized` as a signal that the token is invalid or expired.
2. Clear the token from memory.
3. Start a new interactive login, or ask your backend for a new session.
4. Do not retry the same request in a tight loop.

For production, a backend can own refresh tokens and return a short-lived game session token. See [Token Lifecycle and Multiple Sessions](token_lifecycle.html).

## Audience and scopes

A token is valid only for the API it was issued for:

- A Google token for the Google user-info endpoint is not a Twitch token.
- A Microsoft Graph token is not valid for a custom API unless the API accepts that audience.
- A Keycloak token for realm A may not be accepted by realm B.
- A Twitch Helix request needs Twitch scopes and the `Client-Id` header.

Request the correct scope and use the correct endpoint. A `401` or `403` after a successful login is often an audience or scope problem, not a login problem.

## Validate on the backend

The client can use a token to call an API, but the client cannot be the authority for entitlements. A backend or resource server should:

- Verify the token signature with the provider's JWKS.
- Verify the issuer, audience and expiry.
- Verify scopes and roles.
- Map the user to a game account or entitlement.
- Reject tokens from unexpected tenants or clients.
- Avoid logging the token.

OAuth++ does not do any of this validation.

## Security checklist

- [ ] Send tokens only over HTTPS.
- [ ] Use per-request headers where possible.
- [ ] Do not put tokens in URLs, logs, analytics or crash reports.
- [ ] Clear tokens from memory on logout and when no longer needed.
- [ ] Handle 401 without infinite retries.
- [ ] Request minimum scopes.
- [ ] Validate the token on the backend before privileged actions.
- [ ] Do not trust ID-token or access-token claims decoded in the client for authorization.
- [ ] Rotate client secrets and keep them out of source control where possible.

## Related pages

- [Token Lifecycle and Multiple Sessions](token_lifecycle.html)
- [Security Guide](security.html)
- [Troubleshooting](common_issues.html)
- [C++ API](api/cpp.html)
- [Blueprint API](api/blueprint.html)
