# 5. Check the configuration

You finish by checking your portal's configuration for the mistakes that make a portal unsafe or broken. One command runs every check and tells you what is left to fix.

In this part you run the configuration checks on the server where your portal runs. You finish with the checks reporting no errors, or with a list of what to fix and where to read about each item.

## Run the checks

On the server, in the folder the portal was deployed from, run:

```bash
docker compose exec django python manage.py check --deploy
```

## See the result

You see what the command finds under **ERRORS** and **WARNINGS**. A portal deployed as the portal developers' tutorial describes has no errors. When nothing at all is left, it prints "System check identified no issues" and the number of messages it silenced.

Each problem starts with an id. You find a FairDM id, such as `fairdm.E801`, explained on the [Configuration checks](../reference/configuration-checks.md) reference page with how to fix it, and one from Django, such as `security.W004`, in Django's own documentation. Fix each one and run the command again until it reports no errors. A portal that stops at start-up names its problems the same way, and [Fix a portal that will not start](../how-to/fix-a-portal-that-will-not-start.md) goes through them.

## What you have done

Your sediment cores portal now introduces itself by name, accepts sign-ups, has a Community Manager and a Data Curator, asks everyone to agree to its terms and passes its checks.

Your Community Manager's first work is usually the profiles of people who were credited before they joined, which they look after as [People and profiles](../guides/people-and-profiles.md) describes. Yours as Data Curator comes when a dataset's team is ready to [release its data](../guides/projects-and-datasets.md#releasing-a-datasets-data).
