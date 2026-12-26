# Count API callers behind a proxy

Behind a reverse proxy or a load balancer, the portal finds a caller's address only when it knows how many proxies stand in front of it.

This guide sets that number, which a production portal needs before it will start. It builds on the [API guide](../guides/the-api.md#how-callers-are-limited), where an anonymous caller is counted by its address, so the address has to be the caller's own and not the proxy's. The sediment portal sits behind one reverse proxy that ends TLS, as the [deployment guide](../guides/deployment.md#putting-it-on-a-server) sets up.

## Set the number of proxies

1. Count the proxies between a visitor and the portal. A reverse proxy, a load balancer and a content delivery network each count as one, and each must add the address it received the request from to the end of the `X-Forwarded-For` header.

2. Set `NUM_PROXIES` to that count in the stack's `.env`, or `0` if nothing stands in front of the portal. The portal template's `.env.example` sets it for the one reverse proxy of the production stack:

   ```{literalinclude} ../../../template/.env.example.jinja
   :language: text
   :caption: .env
   :start-at: "# The one proxy"
   :end-at: NUM_PROXIES=
   ```

   To set it in the settings instead, assign it after `fairdm.setup()` in `config/settings.py`:

   ```{literalinclude} ../example/how_to/num_proxies.py
   :language: python
   :start-at: REST_FRAMEWORK
   ```

3. Restart the containers and run the deployment checks:

   ```bash
   docker compose up --detach
   docker compose exec django python manage.py check --deploy
   ```

   [`fairdm.E601`](../../administrators/reference/configuration-checks.md#fairdme601-the-number-of-proxies-in-front-of-the-api-is-not-set) no longer appears.

The API now takes the caller's address from the entry of `X-Forwarded-For` that many places from the right, the one your own proxy wrote. The limits on the search boxes in forms count callers the same way.

:::{admonition} Use the exact count
:class: warning

A number larger than the real count reaches an entry further left, which the caller wrote and can change, so a script that writes a new address on every request is never stopped. A smaller number counts every visitor as a proxy, so one busy visitor uses up everyone's allowance. Change the number whenever you add or remove a proxy.
:::

## The result

The portal starts, and `check --deploy` no longer reports `fairdm.E601`. Each anonymous caller is counted by the address your own proxy recorded, so two callers behind the same proxy have separate allowances, and the search boxes in forms limit callers the same way.
