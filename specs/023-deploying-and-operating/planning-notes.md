# FS-023 planning notes

Built from:

- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/031-base-image/planning-notes.md (all of it; it bears on both images and is also in FS-024)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/033-scheduled-backups/planning-notes.md (all of it)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/035-control-room/planning-notes.md (all of it)

The maintainer's notes for research and planning, in his words, grouped by topic. Each one was answered by name when the feature was planned.

## The base images and the start sequence

From 031.

Suggestions from the maintainer for research and planning. The plan answers each one by name.

### Tag the images by release, once #525 runs

"Would you also consider the issue described in fairdm 525 which asks for a github based release
workflow that host projects can pin to instead of commit. If this is up and running, the image
would reflect release number rather than commit."

## Scheduled backups and restoring

From 033.

Suggestions from the maintainer for research and planning. The plan answers each one by name.

### Ship the schedules as django-celery-beat entries

"We already include celery_beat which I'm pretty sure allows portal devs to set task schedules in
the admin site. We should be shipping items in celery_beat by default, then a dev can change it in
the admin site if required."

### Encrypt by default

"I think backups should be encrypted by default."

## The control room

From 035.

Suggestions from the maintainer for research and planning. The plan answers each one by name.

### Use Django Control Room

"Should we make Django-control-room a default part of fairdm? I think yes because it is extremely
useful, uses the same tech stack, keeps data private and secure."
