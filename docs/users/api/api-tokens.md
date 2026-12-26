# API tokens

A token lets a script use the portal as you, without your password, and you can take it back whenever you like.

Public records can be read without any account, but a script that reads private records, or that creates, changes or deletes records, has to say who it is. A token does that. It is a long string the portal makes for you, which a script sends with each request.

## Get a token

1. Open the [API tokens](../account/api-tokens-page.md) screen from its card on the Account Center, or go to `/account/tokens/` on your portal. If there is no **API tokens** card, your portal does not give tokens to your account, and public records can still be read without one. Ask your portal's administrator.
2. Choose **Create token**. If you have not signed in recently, the portal asks for your password first.
3. Under **Expires after**, choose **7 days**, **30 days**, **90 days**, **1 year** or **Never expires**. **30 days** is chosen to begin with. A token that expires limits the harm if it leaks, so choose the shortest time your script needs.
4. Choose **Create token** again. You return to the **API tokens** page, where **Your new token** shows the whole token.
5. Choose **Copy** and keep the token somewhere private, as you would a password. The portal shows it once and keeps only its first characters, so it cannot show you the rest later.
6. Choose **I have copied it**.

You can hold up to ten tokens unless your portal sets another limit, so a laptop and a server can each have their own. At the limit, the page says **You hold 10 tokens, the most this site allows. Revoke one before you create another.** and hides **Create token**.

## Use a token

A script sends the token in an `Authorization` header with the word `Token` and a space before it. Put the token in an environment variable so it stays out of your script and out of anything you share.

In a Linux or macOS terminal:

```bash
export FAIRDM_TOKEN="paste-your-token-here"
```

In Windows PowerShell:

```powershell
$env:FAIRDM_TOKEN = "paste-your-token-here"
```

Then check that the portal accepts it. This asks for the API's root, which lists every address the portal serves:

```bash
curl -s -o /dev/null -w "%{http_code}\n" \
  -H "Authorization: Token $FAIRDM_TOKEN" \
  https://portal.example.org/api/v1/
```

The same check in Python, which the other API guides use as their start:

```python
import os

import requests

PORTAL = "https://portal.example.org"  # your portal's address

session = requests.Session()
session.headers["Authorization"] = f"Token {os.environ['FAIRDM_TOKEN']}"

response = session.get(f"{PORTAL}/api/v1/", timeout=30)
print(response.status_code)
```

Either prints `200`. Install `requests` with `python -m pip install requests` if you do not have it. A `401` means the portal does not accept the token. It was copied incompletely, has expired or was revoked, so create another.

## What a token can do

A request with your token is treated as you, with the access you have. It reads the private records you hold a [level](../datasets/access.md#access-levels) on, and it creates, changes or deletes a record only where your level allows, the same as in the portal. A token carries no extra power and cannot be limited to part of what you may do, so guard it as you would your password.

A token does not renew when you use it. It stops working on its end date and then disappears from your list. The portal also limits how often you may send requests, which is more generous with a token than without one. The [API documentation](api-documentation.md) screen lists the limits your portal sets, and a request past a limit is answered `429` with a `Retry-After` header that says how many seconds to wait.

The screen's **Authorize** button takes the same token, so you can try requests from the browser before you write a script.

## Revoke a token

Revoke a token when a laptop is lost, a script is retired, or you think someone else has seen the token.

```{admonition} Revoking is permanent
:class: warning

Revoking cannot be undone. Anything that uses the token stops working at once, and you have to create a new token and give it to that script.
```

1. Open the **API tokens** screen from the Account Center.
2. Find the token in the **Your tokens** table. Each row shows the first characters of a token, so match them with the start of the token your script uses. If you are not sure which is which, compare the **Created** and **Expires** dates.
3. Choose **Revoke** on that row. The **Revoke this token?** page shows the token and its dates.
4. Choose **Revoke token**, or **Cancel** to change your mind.

The portal returns you to the list with the message `Token … was revoked.` and the token is gone from the table. Your other tokens keep working. To confirm, run the check above with the revoked token in `FAIRDM_TOKEN`. It now prints `401`.
