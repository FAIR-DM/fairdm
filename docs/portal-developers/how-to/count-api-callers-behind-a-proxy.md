# Count API callers behind a proxy

Behind a reverse proxy or a load balancer, the portal can only find a caller's address when it knows how many proxies stand in front of it. This page sets that number, which a production portal needs before it will start.

The [API guide](../guides/the-api.md#how-callers-are-limited) explains why an anonymous caller is counted by its address. The sediment portal sits behind one reverse proxy that ends TLS, as the [deployment guide](../guides/deployment.md#starting-the-portal) sets up.

## Set the number of proxies

1. Count the proxies between a visitor and the portal. A reverse proxy, a load balancer and a content delivery network each count as one, and each must add the address it received the request from to the end of the `X-Forwarded-For` header.

2. Set `NUM_PROXIES` to that count in `/etc/sediment-portal/portal.env`, or `0` if nothing stands in front of the portal:

   ```text
   NUM_PROXIES=1
   ```

   To set it in the settings instead, assign `REST_FRAMEWORK["NUM_PROXIES"] = 1` after `fairdm.setup()`.

3. Restart the containers and run the deployment checks:

   ```bash
   docker compose up -d
   docker compose exec web python manage.py check --deploy
   ```

   [`fairdm.E601`](../../administrators/reference/configuration-checks.md#fairdme601-the-number-of-proxies-in-front-of-the-api-is-not-set) no longer appears.

The API now takes the caller's address from the entry of `X-Forwarded-For` that many places from the right, the one your own proxy wrote. The limits on the search boxes in forms count callers the same way.

:::{admonition} Use the exact count
:class: warning

A number larger than the real count reaches an entry further left, which the caller wrote and can change, so a script that writes a new address on every request is never stopped. A smaller number counts every visitor as a proxy, so one busy visitor uses up everyone's allowance. Change the number whenever you add or remove a proxy.
:::
