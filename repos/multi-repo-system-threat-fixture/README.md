# AppSec Advisor Multi-Repo System Fixture

Five synthetic repositories that together form one shop system. The code is
intentionally vulnerable and must not be deployed outside an isolated test
environment. All credentials in it are fake placeholders.

| Directory | Stack | Role |
|---|---|---|
| `web-frontend` | static JS + nginx | Browser client; calls the gateway under `/api` |
| `api-gateway` | Node.js / Express | Verifies the JWT and forwards to the backends |
| `user-service` | Python / Flask / SQLite | Login, JWT issuance, user profiles |
| `orders-api` | Python / Flask / SQLite | Orders; publishes `order-created` to AMQP |
| `fulfillment-worker` | Python / AMQP consumer | Writes shipping labels |

Each directory becomes its own Git checkout for a combined assessment with a
repeated `--repo`. This file sits outside every scan target.
