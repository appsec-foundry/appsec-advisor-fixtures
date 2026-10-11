# user-service

Flask service for login, registration and user profiles. Issues the JWTs the `api-gateway` verifies. Trusts `X-User-Id` / `X-User-Role` set by the gateway. Publishes account events to Redis list `user.events`.

**Deliberately vulnerable test fixture. Do not deploy.**
