"""Generic portal views."""

from django.apps import apps
from django.conf import settings
from django.contrib.contenttypes.models import ContentType
from django.db.models import CharField, Count, Exists, OuterRef, Q
from django.db.models.base import Model as Model
from django.db.models.functions import Cast
from django.templatetags.static import static
from django.urls import NoReverseMatch, reverse
from django.utils.translation import gettext as _
from django.utils.translation import gettext_lazy
from mvp.views import MVPHomeView

from fairdm.contrib.identity.models import Authority, Identity
from fairdm.contrib.onboarding.models import Onboarding
from fairdm.contributors.choices import ContributionLevel
from fairdm.contributors.models import Contribution, Organization, Person
from fairdm.core.dataset.models import Dataset
from fairdm.core.measurement.models import Measurement
from fairdm.core.overview import safe_reverse
from fairdm.core.project.models import Project
from fairdm.core.sample.models import Sample
from fairdm.registry import registry
from fairdm.utils.choices import Visibility


class FairDMHomeView(MVPHomeView):
    """Portal home page, a landing page for visitors and a dashboard for users.

    Each landing page section reads its data from one ``get_*`` method, and every one returns
    only what somebody who has not signed in may see. Subclass the view and override a method
    or a limit to change what a section shows.

    Attributes:
        hero_defaults: The hero's content where ``HOME_PAGE_CONFIG`` leaves a key out.
        latest_limit: How many datasets and how many projects the page shows.
        record_type_limit: How many sample types and how many measurement types are listed.
        people_limit: How many people's faces are shown.
        organization_limit: How many organizations are named.
        dashboard_work_limit: How many datasets and how many projects a signed-in
            person's dashboard lists.
    """

    page_lead = gettext_lazy("Welcome")
    page_title = gettext_lazy("Getting started")
    dashboard_template_name = "fairdm/dashboard.html"
    landing_template_name = "fairdm/landing.html"

    hero_defaults = {
        "logo": True,
        "eyebrow": gettext_lazy("Research data portal"),
        "title": gettext_lazy("Welcome to {site_name}"),
        "lead": gettext_lazy(
            "Discover, explore and contribute to FAIR research data. "
            "This platform is FAIR by design, not as an afterthought."
        ),
        "image": None,
    }
    latest_limit = 3
    record_type_limit = 5
    people_limit = 8
    organization_limit = 6
    dashboard_work_limit = 5

    def get_landing_context(self, context):
        """Add what the landing page's sections read."""
        context.update(
            hero=self.get_hero(),
            about=self.get_about(),
            portal_counts=self.get_counts(),
            latest_datasets=self.get_latest_datasets(),
            latest_projects=self.get_latest_projects(),
            sample_types=self.get_record_types(Sample, registry.samples),
            measurement_types=self.get_record_types(Measurement, registry.measurements),
            people=self.get_people(),
            people_count=Person.objects.real().active().count(),
            organizations=self.get_organizations(),
            allow_registration=settings.ACCOUNT_ALLOW_REGISTRATION,
        )
        return context

    def get_portal_name(self):
        """Return the portal's name.

        Returns:
            The name saved in the portal identity, or ``SITE_NAME`` when none has been saved.
        """
        return Identity.portal_name()

    def get_hero(self):
        """Return the hero's words and picture from ``HOME_PAGE_CONFIG``, over the defaults.

        Returns:
            A dict with ``eyebrow``, ``title`` and ``lead`` (``{site_name}`` filled in, empty
            where the setting is ``False``), ``image`` (an address, or empty) and ``logo``.
        """
        config = {**self.hero_defaults, **getattr(settings, "HOME_PAGE_CONFIG", {})}
        name = self.get_portal_name()
        content = {
            key: str(config[key]).format(site_name=name) if config[key] else ""
            for key in ("eyebrow", "title", "lead")
        }
        image = config["image"]
        if image and "://" not in image and not image.startswith("/"):
            image = static(image)
        content["image"] = image or ""
        content["logo"] = bool(config["logo"])
        return content

    def get_about(self):
        """Return what the portal says about itself, and who runs it.

        Returns:
            A dict with the portal's ``name``, ``description`` (the saved one, or
            ``PORTAL_DESCRIPTION``), ``keywords``, ``authority`` and ``authority_url``.
        """
        identity = Identity.get_solo()
        authority = Authority.get_solo()
        return {
            "name": self.get_portal_name(),
            "description": identity.safe_translation_getter("description")
            or getattr(settings, "PORTAL_DESCRIPTION", ""),
            "keywords": identity.keywords.all(),
            "authority": authority.safe_translation_getter("name") or "",
            "authority_url": authority.url or "",
        }

    def get_counts(self):
        """Return the headline figures, leaving out anything the portal has none of.

        Returns:
            A list of dicts, each with a ``title``, an ``icon`` name and a ``value``.
        """
        figures = [
            (gettext_lazy("Datasets"), "dataset", Dataset.objects.released()),
            (gettext_lazy("Samples"), "sample", Sample.all_objects.visible_to(None)),
            (
                gettext_lazy("Measurements"),
                "measurement",
                Measurement.all_objects.visible_to(None),
            ),
            (gettext_lazy("People"), "member", Person.objects.real().active()),
            (gettext_lazy("Organizations"), "organization", Organization.objects),
        ]
        counted = [
            {"title": title, "icon": icon, "value": records.count()}
            for title, icon, records in figures
        ]
        return [figure for figure in counted if figure["value"]]

    def get_latest_datasets(self):
        """Return the public datasets changed most recently.

        Returns:
            At most ``latest_limit`` datasets, loaded for their cards.
        """
        return (
            Dataset.objects.released()
            .with_list_data()
            .order_by("-modified")[: self.latest_limit]
        )

    def get_latest_projects(self):
        """Return the public projects added most recently.

        Returns:
            At most ``latest_limit`` projects, loaded for their cards.
        """
        return (
            Project.objects.released()
            .with_list_data()
            .with_contributors()
            .order_by("-added")[: self.latest_limit]
        )

    def get_record_types(self, base, models):
        """Return the registered types of sample or measurement holding the most public records.

        Args:
            base: ``Sample`` or ``Measurement``.
            models: The registered subclasses of ``base``.

        Returns:
            A dict with ``shown``, at most ``record_type_limit`` types each with a ``name``,
            ``description``, ``count`` and ``url``, and ``more``, how many were left out.
        """
        seen = dict(
            base.all_objects.visible_to(None)
            .non_polymorphic()
            .order_by()
            .values_list("polymorphic_ctype__model")
            .annotate(count=Count("pk"))
        )
        types = []
        for model in models:
            config = registry.get_for_model(model)
            description = config.description
            if config.metadata and config.metadata.description:
                description = config.metadata.description
            try:
                url = reverse(f"{config.get_slug()}-list")
            except NoReverseMatch:
                url = ""
            types.append(
                {
                    "name": config.get_verbose_name_plural(),
                    "description": description,
                    "count": seen.get(model._meta.model_name, 0),
                    "url": url,
                }
            )
        types.sort(key=lambda kind: -kind["count"])
        limit = self.record_type_limit
        return {"shown": types[:limit], "more": max(len(types) - limit, 0)}

    def public_credits(self):
        """Select the credits on the records everyone may see.

        A credit on a private record, or on one that is not yet published, is left out,
        so the page never reveals that private work exists.

        Returns:
            A ``Contribution`` queryset.
        """
        visible = Q()
        for base in (Project, Dataset, Sample, Measurement):
            content_types = [
                ContentType.objects.get_for_model(model)
                for model in apps.get_models()
                if issubclass(model, base)
            ]
            released = (
                base.all_objects.released()
                .annotate(pk_text=Cast("pk", CharField()))
                .filter(pk_text=OuterRef("object_id"))
            )
            visible |= Q(content_type__in=content_types) & Exists(released)
        return Contribution.objects.filter(visible)

    def most_credited(self, contributors, limit):
        """Return the contributors credited on the most public records first.

        Args:
            contributors: The queryset to choose from.
            limit: How many to return.

        Returns:
            A list of at most ``limit`` contributors, those with no public credit last.
        """
        ranked = list(
            self.public_credits()
            .filter(contributor__in=contributors.values("pk"))
            .values("contributor")
            .annotate(credits=Count("pk"))
            .order_by("-credits", "contributor")[:limit]
        )
        first = list(
            contributors.in_bulk([row["contributor"] for row in ranked]).values()
        )
        order = {row["contributor"]: n for n, row in enumerate(ranked)}
        first.sort(key=lambda contributor: order[contributor.pk])
        rest = contributors.exclude(pk__in=[c.pk for c in first]).order_by("pk")
        return first + list(rest[: limit - len(first)])

    def get_people(self):
        """Return people for the row of faces.

        Those credited on the most public records come first.

        Leaves out deactivated accounts and profiles whose name is withheld.

        Returns:
            At most ``people_limit`` people.
        """
        listed = Person.objects.real().active().filter(withheld__isnull=True)
        return self.most_credited(listed, self.people_limit)

    def get_organizations(self):
        """Return organizations to name.

        Those credited on the most public records come first.

        Returns:
            At most ``organization_limit`` organizations.
        """
        return self.most_credited(Organization.objects.all(), self.organization_limit)

    def get_dashboard_context(self, context):
        """Add what the dashboard's panels read, under ``dash``."""
        work = self.get_work()
        holds_records = work["dataset_count"] + work["project_count"] > 0
        context["dash"] = {
            "welcome": self.get_welcome(holds_records),
            "start": self.get_start(),
            "work": work,
            "organizations": self.get_memberships(),
            "tools": self.get_tools(),
        }
        setting_up = self.get_setting_up()
        if setting_up:
            context["dash"]["setting_up"] = setting_up
        return context

    def get_setting_up(self):
        """Return what the person has left before their profile is set up.

        Returns:
            None for a visitor, a person who never started setting up and one who
            has confirmed. Otherwise a dict with ``parts`` (each a ``label`` and the
            ``url_name`` of its step), ``done`` and ``total``.
        """
        if not self.request.user.is_authenticated:
            return None
        return Onboarding.objects.status_for(self.request.user)

    def get_welcome(self, holds_records):
        """Return the dashboard's greeting.

        Args:
            holds_records: Whether the person holds any dataset or project.

        Returns:
            A dict with the ``title``, naming the person by first name, else full
            name, else email address, and ``profile_url``, the person's public
            profile.
        """
        person = self.request.user
        name = person.first_name or person.get_full_name() or person.email
        greeting = (
            _("Welcome back, %(name)s") if holds_records else _("Welcome, %(name)s")
        )
        return {
            "title": greeting % {"name": name},
            "profile_url": person.get_absolute_url(),
        }

    def get_work(self):
        """Return the datasets and projects the person holds a level on.

        They are listed newest change first.

        Returns:
            A dict with ``datasets`` and ``projects``, each at most
            ``dashboard_work_limit`` records, ``dataset_count`` and
            ``project_count``, how many are held in all. A dataset carries ``access``
            (``manage``, ``edit`` or ``view``), ``state`` (``published``,
            ``public`` or ``private``), ``n_samples`` and ``n_measurements``. A
            project carries ``access``, ``state`` (``public`` or ``private``) and
            ``n_datasets``.
        """
        person = self.request.user
        limit = self.dashboard_work_limit
        held_datasets = Dataset.all_objects.with_level(person, ContributionLevel.VIEW)
        held_projects = Project.all_objects.with_level(person, ContributionLevel.VIEW)
        datasets = list(
            held_datasets.select_related("project")
            .annotate(
                n_samples=Count("samples", distinct=True),
                n_measurements=Count("measurements", distinct=True),
            )
            .order_by("-modified", "-pk")[:limit]
        )
        projects = list(
            held_projects.annotate(
                n_datasets=Count("datasets", distinct=True)
            ).order_by("-modified", "-pk")[:limit]
        )
        self.label_access(Dataset.all_objects, datasets)
        self.label_access(Project.all_objects, projects)
        for dataset in datasets:
            if dataset.data_is_public:
                dataset.state = "published"
            else:
                dataset.state = (
                    "public" if dataset.visibility == Visibility.PUBLIC else "private"
                )
        for project in projects:
            project.state = (
                "public" if project.visibility == Visibility.PUBLIC else "private"
            )
        return {
            "datasets": datasets,
            "dataset_count": held_datasets.count(),
            "projects": projects,
            "project_count": held_projects.count(),
        }

    def label_access(self, manager, records):
        """Set ``access`` on each record to the highest level the person holds on it.

        Args:
            manager: The manager of the records' model, reaching every one of them.
            records: The records listed, datasets or projects.
        """
        person = self.request.user
        ids = [record.pk for record in records]
        manage = set(
            manager.with_level(person, ContributionLevel.MANAGE)
            .filter(pk__in=ids)
            .values_list("pk", flat=True)
        )
        edit = set(
            manager.with_level(person, ContributionLevel.EDIT)
            .filter(pk__in=ids)
            .values_list("pk", flat=True)
        )
        for record in records:
            record.access = (
                "manage"
                if record.pk in manage
                else "edit"
                if record.pk in edit
                else "view"
            )

    def get_start(self):
        """Return the addresses that start new work.

        Returns:
            A dict with ``create_project`` and ``create_dataset``, each an address
            or ``None`` where the portal does not route it, and ``importable``, every
            dataset the person may import into, most recently changed first. Each is
            a dict with the dataset's ``name``, its ``project`` name, the ``url`` of
            its imports page and ``search``, the lower-cased names the dialog
            narrows on.
        """
        editable = (
            Dataset.all_objects.with_level(self.request.user, ContributionLevel.EDIT)
            .select_related("project")
            .order_by("-modified", "-pk")
        )
        importable = []
        for dataset in editable:
            url = safe_reverse("dataset:imports", uuid=dataset.uuid)
            if url is None:
                continue
            project = dataset.project.name if dataset.project else ""
            importable.append(
                {
                    "name": dataset.name,
                    "project": project,
                    "url": url,
                    "search": f"{dataset.name} {project}".strip().lower(),
                }
            )
        return {
            "create_project": safe_reverse("project-create"),
            "create_dataset": safe_reverse("dataset-create"),
            "importable": importable,
        }

    def get_memberships(self):
        """Return the organizations the person is a current member of, primary first.

        Returns:
            A list of dicts, each with the ``organization``, the membership
            ``type`` as text and whether it is the person's ``primary``
            affiliation.
        """
        affiliations = self.request.user.current_affiliations().order_by(
            "-is_primary", "-type", "organization__name"
        )
        return [
            {
                "organization": affiliation.organization,
                "type": affiliation.get_type_display(),
                "primary": affiliation.is_primary,
            }
            for affiliation in affiliations
        ]

    def get_tools(self):
        """Return the addresses of the tools a signed-in person may use.

        Returns:
            A dict with ``tokens_url``, ``docs_url``, ``account_url`` and
            ``control_room_url``, each ``None`` where the portal does not route it.
            The control room is offered to a superuser only.
        """
        control_room = None
        if self.request.user.is_superuser:
            control_room = safe_reverse(
                "admin:dj_control_room_djcontrolroomdashboard_changelist"
            )
        return {
            "tokens_url": safe_reverse("account_api_tokens"),
            "docs_url": safe_reverse("api:api-docs"),
            "account_url": safe_reverse("account-center"),
            "control_room_url": control_room,
        }

    def get_page_lead(self):
        """Leave a signed-in person's page without a lead: the welcome greets them."""
        if self.request.user.is_authenticated:
            return ""
        return self.page_lead

    def get_page_title(self):
        """Title a signed-in user's page as their dashboard."""
        if self.request.user.is_authenticated:
            return _("Dashboard")
        return self.page_title
