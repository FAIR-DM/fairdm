# 5. Check the configuration

Before your community arrives, one command tells you which mistakes in your portal's configuration would make it unsafe or broken.

In this part you run the configuration checks on the server where your portal runs. You finish with a list of what is left to fix, or with a list that holds no errors.

## Run the checks

On the server, in the folder your portal was deployed from, run:

```bash
docker compose exec django python manage.py check --deploy
```

## See the result

The command prints what it finds under **ERRORS**, **WARNINGS** and **INFOS**, and ends with a line such as "System check identified 1 issue (1 silenced).". A portal deployed as the portal developers' tutorial describes has no errors. The entry `fairdm.I400`, which lists the pages attached to each kind of record, is information and always appears.

Each problem starts with an id. You find a FairDM id, such as `fairdm.E801`, on the [Configuration checks](../reference/configuration-checks.md) reference page with how to fix it, and a Django id, such as `security.W004`, in Django's own documentation. Fix each error and run the command again until none is left. A portal that stops at start-up names its problems the same way, and [Fix a portal that will not start](../how-to/fix-a-portal-that-will-not-start.md) goes through them.

## What you have done

Your sediment cores portal now has its own name, accepts sign-ups, has a Community Manager and a Data Curator, asks everyone to agree to its terms and has no configuration errors.

Your Community Manager's first work is usually the profiles of people who were credited before they joined, which they look after as [People and profiles](../guides/people-and-profiles.md) describes. Yours as Data Curator comes when a dataset's team is ready to [release its data](../guides/projects-and-datasets.md#releasing-a-datasets-data).
