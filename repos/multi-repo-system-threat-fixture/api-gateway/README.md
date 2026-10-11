# api-gateway

Express gateway in front of `user-service` and `orders-api`. Verifies the JWT issued by `user-service` and forwards the caller identity as `X-User-Id` / `X-User-Role` headers.

**Deliberately vulnerable test fixture. Do not deploy.**
