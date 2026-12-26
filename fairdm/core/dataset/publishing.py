"""Publishing a dataset through a checked process (FS-016 US-4).

Prototype. Someone who may publish a dataset chooses Publish beneath its "Ready to publish?"
checklist. A dataset missing a required item is refused and the page names what is missing. One
with every required item moves from working to in review, and the portal's Data Reviewers are
emailed. A reviewer approves it, which publishes it and makes it public, or returns it to working
with reasons the team reads on the dataset's page. Every change of state is kept, with who made
it and when, and the dataset's team and its reviewers read that history on the page.

The rebuild decides where this service lives, whether the transitions share a log with the
takedown request (FS-016 US-5) and how reviewers are notified.
"""

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from django.db import transaction
from django.http import Http404, HttpResponseNotAllowed
from django.shortcuts import redirect
from django.utils import timezone
from django.utils.translation import gettext
from django.utils.translation import gettext_lazy as _
from django.views import View

from fairdm import plugins
from fairdm.contrib.plugins.access import has_perm
from fairdm.portal_roles import PortalRoles
from fairdm.utils.choices import Visibility

from .models import Dataset, DatasetTransition

State = Dataset.ReviewState
Action = DatasetTransition.Action

#: Session key holding the labels of the required items a refused Publish found missing.
REFUSED_KEY = "publish_refused_{uuid}"
#: Session key set when a Return was sent with no reasons, so the dialog opens again.
RETURN_ERROR_KEY = "return_needs_reasons_{uuid}"


def may_publish(request, dataset):
    """Say whether the viewer may submit the dataset for publication.

    Args:
        request: The current request.
        dataset: The dataset.

    Returns:
        True for someone holding ``dataset.can_publish`` on it (the manage level, or the Data
        Curator) while it is working and its data is not public.
    """
    return (
        dataset.review_state == State.WORKING
        and not dataset.data_is_public
        and has_perm(request, "dataset.can_publish", dataset)
    )


def may_review(request, dataset):
    """Say whether the viewer may decide the dataset's review.

    Args:
        request: The current request.
        dataset: The dataset.

    Returns:
        True for a Data Reviewer while the dataset is in review.
    """
    return dataset.review_state == State.IN_REVIEW and has_perm(
        request, "dataset.review_dataset", dataset
    )


def missing_required(request, dataset):
    """List the required checklist items the dataset lacks, read from its overview page.

    Prototype: the checklist is built by the overview plugin from the page's context, so this
    renders that context. The rebuild moves the checklist into a function both call.

    Args:
        request: The current request.
        dataset: The dataset.

    Returns:
        The labels of the required items not yet in place.
    """
    from .plugins import Overview

    view = Overview()
    view.setup(request, uuid=dataset.uuid)
    view.object = dataset
    view.__dict__["base_object"] = dataset
    readiness = view.get_context_data().get("readiness") or {"items": []}
    return [
        str(item["label"])
        for item in readiness["items"]
        if item["required"] and not item["done"]
    ]


def record(dataset, action, from_state, to_state, actor, note=""):
    """Keep one change of state against the dataset.

    Args:
        dataset: The dataset.
        action: A ``DatasetTransition.Action``.
        from_state: The state it left.
        to_state: The state it entered.
        actor: Who made the change.
        note: The reviewer's reasons, for a return.

    Returns:
        The new transition.
    """
    return DatasetTransition.objects.create(
        dataset=dataset,
        action=action,
        from_state=from_state,
        to_state=to_state,
        actor=actor,
        at=timezone.now(),
        note=note,
    )


def mark_published_today(dataset):
    """Record today as the dataset's published date, which its Timeline shows."""
    from partial_dates import PartialDate

    from fairdm.core.vocabularies import DATE_TYPES

    from .models import DatasetDate

    DatasetDate.objects.update_or_create(
        related=dataset,
        type_id=f"{DATE_TYPES}/published",
        defaults={"value": PartialDate.fromisoformat(timezone.localdate().isoformat())},
    )


def reviewers():
    """Return the active people holding the Data Reviewer role."""
    return get_user_model().objects.filter(
        groups__name=PortalRoles.DATA_REVIEWER.name, is_active=True
    ).distinct()


def tell_reviewers(request, dataset, submitter):
    """Email every Data Reviewer that the dataset awaits them.

    Args:
        request: The current request, for the dataset's full address.
        dataset: The dataset submitted.
        submitter: Who submitted it.
    """
    addresses = [p.email for p in reviewers() if p.email]
    if not addresses:
        return
    url = request.build_absolute_uri(dataset.get_absolute_url())
    send_mail(
        gettext("A dataset awaits your review: %(name)s") % {"name": dataset.name},
        gettext(
            "%(who)s submitted %(name)s for publication.\n\n"
            "Review it here: %(url)s\n"
        )
        % {"who": submitter, "name": dataset.name, "url": url},
        None,
        addresses,
        fail_silently=True,
    )


def history(dataset):
    """Shape the dataset's changes of state for ``c-overview.history``, oldest first.

    Args:
        dataset: The dataset.

    Returns:
        ``[{label, day, people, note}]``.
    """
    steps = []
    for change in dataset.transitions.select_related("actor"):
        steps.append(
            {
                "label": change.get_action_display(),
                "day": timezone.localtime(change.at),
                "people": [change.actor] if change.actor else [],
                "note": change.note,
            }
        )
    return steps


def page_context(request, dataset, can_manage):
    """Gather what the dataset's page draws for the checked process.

    Args:
        request: The current request.
        dataset: The dataset.
        can_manage: Whether the viewer may change the dataset.

    Returns:
        A dict for the template's ``publication`` key.
    """
    can_review = may_review(request, dataset)
    responsible = can_manage or has_perm(request, "dataset.review_dataset", dataset)
    changes = list(dataset.transitions.select_related("actor"))
    last = changes[-1] if changes else None
    submitted = next(
        (c for c in reversed(changes) if c.action == Action.SUBMITTED), None
    )
    return {
        "state": dataset.review_state,
        "can_publish": may_publish(request, dataset),
        "can_review": can_review,
        "publish_url": plugins.reverse(dataset, "publish"),
        "review_url": plugins.reverse(dataset, "review"),
        "submitted": submitted if dataset.review_state == State.IN_REVIEW else None,
        "returned": (
            last
            if last
            and last.action == Action.RETURNED
            and dataset.review_state == State.WORKING
            and can_manage
            else None
        ),
        "refused": request.session.pop(REFUSED_KEY.format(uuid=dataset.uuid), None),
        "return_error": request.session.pop(
            RETURN_ERROR_KEY.format(uuid=dataset.uuid), False
        ),
        "history": history(dataset) if responsible and changes else None,
    }


class PostOnly(View):
    """Refuse a plain visit: each action is a form post from the dataset's page."""

    def get(self, request, *args, **kwargs):
        """Answer that only a post is allowed."""
        return HttpResponseNotAllowed(["POST"])


@plugins.register(Dataset, menu=False)
class PublishDataset(plugins.Plugin, PostOnly):
    """Publish beneath the checklist: refuse what is incomplete, else send it for review."""

    url_path = "publish"
    name = "publish"
    page_title = _("Publish")

    def post(self, request, *args, **kwargs):
        """Check the required items and move the dataset to in review."""
        dataset = self.base_object
        if not may_publish(request, dataset):
            raise Http404
        missing = missing_required(request, dataset)
        if missing:
            request.session[REFUSED_KEY.format(uuid=dataset.uuid)] = missing
            return redirect(dataset.get_absolute_url())
        with transaction.atomic():
            dataset.review_state = State.IN_REVIEW
            dataset.save(update_fields=["review_state"])
            record(dataset, Action.SUBMITTED, State.WORKING, State.IN_REVIEW, request.user)
        transaction.on_commit(lambda: tell_reviewers(request, dataset, request.user))
        messages.success(request, gettext("Sent for review."))
        return redirect(dataset.get_absolute_url())


@plugins.register(Dataset, menu=False)
class ReviewDataset(plugins.Plugin, PostOnly):
    """A reviewer's decision: approve and publish, or return to the team with reasons."""

    url_path = "review"
    name = "review"
    page_title = _("Review")

    def post(self, request, *args, **kwargs):
        """Record the decision and move the dataset on."""
        dataset = self.base_object
        if not may_review(request, dataset):
            raise Http404
        decision = request.POST.get("decision")
        if decision == "approve":
            with transaction.atomic():
                dataset.review_state = State.PUBLISHED
                dataset.published = True
                dataset.visibility = Visibility.PUBLIC
                dataset.save(update_fields=["review_state", "published", "visibility"])
                record(dataset, Action.APPROVED, State.IN_REVIEW, State.PUBLISHED, request.user)
                mark_published_today(dataset)
            messages.success(request, gettext("Published. The dataset and its data are public."))
        elif decision == "return":
            reasons = request.POST.get("reasons", "").strip()
            if not reasons:
                request.session[RETURN_ERROR_KEY.format(uuid=dataset.uuid)] = True
                return redirect(dataset.get_absolute_url())
            with transaction.atomic():
                dataset.review_state = State.WORKING
                dataset.save(update_fields=["review_state"])
                record(
                    dataset, Action.RETURNED, State.IN_REVIEW, State.WORKING, request.user, reasons
                )
            messages.success(request, gettext("Returned to the team with your reasons."))
        else:
            raise Http404
        return redirect(dataset.get_absolute_url())
