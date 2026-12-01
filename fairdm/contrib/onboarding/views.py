"""Pages of the onboarding prototype.

Joining (signed out), setting up (the steps a new account goes through), the invitation a
credited person receives, the identity page in the Account Center, managing an organisation,
and the requests community managers review.
"""

from urllib.parse import urlencode

from allauth.account.models import EmailAddress
from allauth.socialaccount.models import SocialAccount
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Q
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views import View
from django.views.generic import TemplateView

from fairdm.contrib.contributors.models import (
    Affiliation,
    Contribution,
    ContributorIdentifier,
    Organization,
)
from fairdm.contrib.contributors.plugins.tab_people import PORTAL_RESULTS
from fairdm.core.vocabularies import ORCID
from fairdm.core.vocabularies import ROR as ROR_TYPE
from fairdm.portal_roles import PortalRoles
from fairdm.views import FairDMTemplateView

from . import services as s
from .forms import (
    MAX_LINKS,
    AboutForm,
    AffiliationDetailsForm,
    LinkFormSet,
    OtherNameFormSet,
    ProfilesForm,
    identifier_formset,
    other_names_initial,
    save_identifiers,
)
from .models import (
    OPTIONAL_STEPS,
    STEPS,
    Invitation,
    Onboarding,
    OrganizationRequest,
    ProfileClaim,
)
from .signals import INVITATION_SESSION_KEY


def portal_name():
    from django.conf import settings

    return getattr(settings, "FAIRDM_PORTAL_NAME", None) or "FairDM"


def onboarding_of(person):
    ob, _ = Onboarding.objects.get_or_create(person=person)
    return ob


def step_url(key, back_to=None):
    url = reverse(f"onboarding:welcome-{key}")
    return f"{url}?next={back_to}" if back_to else url


def is_community_manager(user):
    return user.is_authenticated and (
        user.is_superuser
        or user.groups.filter(
            name__in=[PortalRoles.COMMUNITY_MANAGER.label, PortalRoles.PORTAL_ADMINISTRATOR.label]
        ).exists()
    )


# --- The invitation ----------------------------------------------------------------------


class InvitationView(View):
    template = "onboarding/join/invitation.html"

    def context(self, invitation):
        profile = invitation.profile
        return {
            "invitation": invitation,
            "profile": profile,
            "credits": s.credits_of(profile),
            "affiliations": [a.organization for a in profile.affiliations.select_related("organization")],
            "orcid": profile.identifiers.filter(type_id=ORCID).values_list("value", flat=True).first(),
            "portal": portal_name(),
        }

    def get(self, request, token):
        invitation = get_object_or_404(Invitation, token=token)
        return render(request, self.template, self.context(invitation))

    def post(self, request, token):
        invitation = get_object_or_404(Invitation, token=token)
        answer = request.POST.get("answer")
        if answer == "join":
            # allauth's own sign-up, with the invited address already confirmed: allauth treats
            # an email it finds in ``account_verified_email`` as verified, since the invitation
            # reached it.
            request.session["account_verified_email"] = invitation.email
            request.session[INVITATION_SESSION_KEY] = str(invitation.token)
            return redirect(reverse("account_signup") + f"?email={invitation.email}")
        if answer == "not-me":
            invitation.answer = Invitation.Answer.NOT_ME
        elif answer == "object":
            invitation.answer = Invitation.Answer.OBJECTED
            invitation.objection = request.POST.get("objection", "")
            invitation.note = request.POST.get("note", "")
        else:
            raise Http404
        invitation.answered = timezone.now()
        invitation.save()
        return redirect("onboarding:invitation-answered", token=invitation.token)


class InvitationAnswered(TemplateView):
    template_name = "onboarding/join/invitation_answered.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["invitation"] = get_object_or_404(Invitation, token=kwargs["token"])
        return ctx


# --- Setting up --------------------------------------------------------------------------


class StepMixin(LoginRequiredMixin):
    step = None
    template_name = None

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        self.ob = onboarding_of(request.user)
        return super().dispatch(request, *args, **kwargs)

    def back_to(self):
        nxt = self.request.GET.get("next") or self.request.POST.get("next")
        return nxt if nxt == "check" else None

    def steps(self):
        keys = [k for k, _ in STEPS]
        here = keys.index(self.step) if self.step in keys else len(keys)
        return [
            {"key": k, "label": label, "url": step_url(k), "done": k in self.ob.done,
             "skipped": k in self.ob.skipped, "current": k == self.step, "number": i + 1,
             "reachable": k in self.ob.done or i <= here or self.ob.required_done}
            for i, (k, label) in enumerate(STEPS)
        ]

    def frame(self, **ctx):
        keys = [k for k, _ in STEPS]
        i = keys.index(self.step) if self.step in keys else None
        ctx.update({
            "ob": self.ob,
            "steps": self.steps(),
            "step": self.step,
            "number": i + 1 if i is not None else None,
            "total": len(STEPS),
            "back_url": step_url(keys[i - 1]) if i else None,
            "back_to": self.back_to(),
            "optional": self.step in OPTIONAL_STEPS,
            "person": self.request.user,
            "portal": portal_name(),
            "percent": int(100 * (i or 0) / len(STEPS)) if i is not None else 100,
        })
        return ctx

    def advance(self, skipped=False):
        self.ob.mark(self.step, skipped=skipped)
        if self.back_to():
            return redirect("onboarding:welcome-check")
        nxt = self.ob.next_step
        keys = [k for k, _ in STEPS]
        later = keys[keys.index(self.step) + 1 :] if self.step in keys else []
        target = later[0] if later else nxt
        return redirect(step_url(target) if target else "onboarding:welcome-check")

    def show(self, status=200, **ctx):
        return render(self.request, self.template_name, self.frame(**ctx), status=status)


class Welcome(StepMixin, View):
    def get(self, request):
        if self.ob.completed:
            return redirect("home")
        return redirect(step_url(self.ob.next_step or "check"))


class FinishLater(StepMixin, View):
    def post(self, request):
        if not self.ob.required_done:
            messages.error(request, "Tell us your name first. Everything after it can wait.")
            return redirect("onboarding:welcome-name")
        self.ob.later = True
        self.ob.save(update_fields=["later"])
        messages.info(request, "Your profile is saved as it is. Pick up where you left off from your home page.")
        return redirect("home")


class NameStep(StepMixin, View):
    step = "name"
    template_name = "onboarding/welcome/name.html"

    def get(self, request):
        p = request.user
        given, family = p.first_name, p.last_name
        if not given and not family and p.name and "@" not in p.name and p.name != p.email.split("@")[0]:
            given, family = s.split_name(p.name)
        record = None
        orcid = s.orcid_of(p)
        if orcid:
            record = s.ORCID_RECORDS.get(orcid)
        return self.show(
            given=given, family=family,
            called=p.name if p.name and p.name not in (
                p.email.split("@")[0], f"{given} {family}".strip(), given
            ) else "",
            others=OtherNameFormSet(prefix="others", initial=other_names_initial(p.alternative_names)),
            single=self.ob.single_name, orcid=orcid, orcid_record=record,
        )

    def post(self, request):
        p = request.user
        given = request.POST.get("given", "").strip()
        family = request.POST.get("family", "").strip()
        single = bool(request.POST.get("single"))
        called = request.POST.get("called", "").strip()
        others_set = OtherNameFormSet(request.POST, prefix="others")
        others = [f.as_text() for f in others_set.forms] if others_set.is_valid() else []
        others = [n for n in others if n]
        errors = {}
        if not given and not (single and family):
            errors["given"] = "Enter your given names" if not single else "Enter your name"
        if not single and not family:
            errors["family"] = "Enter your family name, or tick that you have only one name"
        if errors or not others_set.is_valid():
            return self.show(400, errors=errors, given=given, family=family, called=called,
                             others=others_set, single=single)
        if single:
            given, family = (given or family), ""
        p.first_name, p.last_name = given[:150], family[:150]
        p.name = called or (given if single else f"{given} {family}")
        p.alternative_names = others
        p.save(update_fields=["first_name", "last_name", "name", "alternative_names"])
        self.ob.single_name = single
        self.ob.save(update_fields=["single_name"])
        return self.advance()


CLAIM_DOCS_URL = "https://docs.fairdm.org/latest/explanation/how-a-profile-is-claimed.html"


class ProfilesStep(StepMixin, View):
    step = "profiles"
    template_name = "onboarding/welcome/profiles.html"

    def context(self, form):
        person = self.request.user
        return {
            "claim_docs_url": CLAIM_DOCS_URL,
            "form": form,
            "candidates": list(form.candidates.values()),
            "pending": ProfileClaim.objects.filter(claimant=person, status="pending"),
            "joined": ProfileClaim.objects.filter(claimant=person, status="approved"),
            "orcid": s.orcid_of(person),
        }

    def get(self, request):
        return self.show(**self.context(ProfilesForm(candidates=s.candidates_for(request.user))))

    def post(self, request):
        person = request.user
        form = ProfilesForm(request.POST, candidates=s.candidates_for(person))
        if not form.is_valid():
            return self.show(status=400, **self.context(form))
        joined, asked = 0, 0
        for c in form.chosen():
            if c["strong"]:
                s.join_profile(person, c["profile"], c["evidence"])
                joined += 1
            else:
                s.ask_to_join(person, c["profile"], form.cleaned_data["note"])
                asked += 1
        if joined:
            messages.success(request, f"{joined} profile{'s' if joined > 1 else ''} joined to yours. {'Their' if joined > 1 else 'Its'} credits are now yours.")
        if asked:
            messages.info(request, f"A community manager will check {'these profiles' if asked > 1 else 'that profile'} and tell you by email.")
        return self.advance()


class AffiliationsStep(StepMixin, View):
    step = "affiliations"
    template_name = "onboarding/welcome/affiliations.html"

    def rows(self):
        person = self.request.user
        out = []
        for aff in person.affiliations.select_related("organization").order_by("-is_primary", "end_date", "-start_date"):
            org = aff.organization
            email = s.domain_email(person, org)
            managers = s.managers_of(org).exclude(person=person)
            out.append({
                "aff": aff, "org": org, "ror": s.ror_id_of(org), "email": email,
                "has_managers": managers.exists(), "current": aff.end_date is None,
            })
        return out

    def show(self, status=200, **ctx):
        # The details form is swapped in later. Its scripts load with the page, once.
        return super().show(status, details_media=AffiliationDetailsForm().media, **ctx)

    def suggestions(self):
        orcid = s.orcid_of(self.request.user)
        record = s.ORCID_RECORDS.get(orcid or "")
        if not record:
            return []
        held = set(
            ContributorIdentifier.objects.filter(
                related__in=self.request.user.affiliations.values("organization")
            ).values_list("value", flat=True)
        )
        return [e for e in record["employments"] if e["ror"] not in held]

    def get(self, request):
        stage = request.GET.get("stage", "")
        if stage == "results":
            return render(request, "cotton/contributor/tab/affiliation_results.html", self.results())
        if stage == "details":
            return render(request, "onboarding/partials/affiliation_details.html", self.details())
        if stage == "search":
            return render(request, "onboarding/partials/affiliation_search.html", self.search_context())
        return self.show(rows=self.rows(), **self.search_context())

    # The picker is the contributors tab's affiliation step: a search kept at the top and the
    # portal's organisations listed under it from the start, so nothing moves when the reader
    # types. Here it also lists what ROR finds, each a New row, and picking any row leads to
    # a short details step instead of roles.

    def here(self):
        return self.request.path + "?x=1"

    def search_context(self):
        return {"here": self.here(), **self.results()}

    def results(self):
        person = self.request.user
        query = self.request.GET.get("aq", "").strip()
        needle = query.lower()
        here = self.here()
        mine = set(person.affiliations.values_list("organization_id", flat=True))
        held_rors = set(
            ContributorIdentifier.objects.filter(type_id=ROR_TYPE, related__in=mine).values_list("value", flat=True)
        )
        orcid = []
        for e in self.suggestions():
            if needle in e["name"].lower() and e["ror"] not in held_rors:
                picked = {"stage": "details", "ror": e["ror"], "start": e["start"] or "",
                          "end": e["end"] or "", "department": e.get("department") or ""}
                orcid.append({**e, "initials": Organization(name=e["name"]).get_initials()[:3],
                              "url": here + "&" + urlencode(picked)})
        others = Organization.objects.exclude(pk__in=mine).order_by("name")
        if query:
            others = others.filter(Q(name__icontains=query) | Q(alternative_names__icontains=query))
        others = list(others[:PORTAL_RESULTS])
        portal_rors = set()
        for org in others:
            rid = s.ror_id_of(org)
            if rid:
                portal_rors.add(rid)
        ror = []
        if len(query) >= 3:
            for r in s.ror_search(query) or []:
                if r["ror"] in portal_rors or r["ror"] in held_rors or any(r["ror"] == e["ror"] for e in orcid):
                    continue
                if ContributorIdentifier.objects.filter(type_id=ROR_TYPE, value__in=[r["ror"], f"https://ror.org/{r['ror']}"]).exists():
                    continue
                ror.append({**r, "initials": Organization(name=r["name"]).get_initials()[:3],
                            "detail": ", ".join(x for x in (r["city"], r["country"]) if x),
                            "url": here + "&" + urlencode({"stage": "details", "ror": r["ror"]})})
        shown = [o.name.lower() for o in others] + [r["name"].lower() for r in ror] + [e["name"].lower() for e in orcid]
        ctx = {
            "query": query,
            "orcid": orcid,
            "orcid_label": "From your ORCID record",
            "others": [(o, here + "&" + urlencode({"stage": "details", "org": o.uuid})) for o in others],
            "ror": ror,
            "pick_icon": "plus",
        }
        if len(query) > 1 and needle not in shown:
            ctx["new_row"] = {
                "name": query, "initials": Organization(name=query).get_initials()[:3], "organization": True,
                "detail": "Not in the portal or ROR. Add it by name, such as a research group.",
                "url": here + "&" + urlencode({"stage": "details", "org_name": query}),
            }
        return ctx

    def details(self, data=None, form=None):
        """The details step for the organisation picked, from the query or a posted form."""
        g = data if data is not None else self.request.GET
        org, record, name = None, None, ""
        if g.get("org"):
            org = get_object_or_404(Organization, uuid=g["org"])
        elif g.get("ror"):
            record = s.ror_record(g["ror"])
        else:
            name = g.get("org_name", "").strip()
        person = self.request.user
        first = not person.affiliations.filter(end_date__isnull=True).exists()
        if form is None:
            form = AffiliationDetailsForm(
                new_org=not (org or record), first=first,
                initial={k: g.get(k, "") for k in ("start", "end", "department")},
            )
        return {
            "org": org, "record": record, "name": name, "form": form,
            "initials": Organization(name=name or (record or {}).get("name", "")).get_initials()[:3],
            "foot": {"back": self.here() + "&stage=search", "submit": "Add", "icon": "plus", "form": "ob-affiliation-add"},
        }

    def post(self, request):
        person = request.user
        action = request.POST.get("action", "")
        if ":" in action:
            action, aff_pk = action.split(":", 1)
            request.POST = request.POST.copy()
            request.POST["aff"] = aff_pk
        if action == "add":
            new_org = not (request.POST.get("org") or request.POST.get("ror"))
            first = not person.affiliations.filter(end_date__isnull=True).exists()
            form = AffiliationDetailsForm(request.POST, new_org=new_org, first=first)
            if new_org and not request.POST.get("org_name", "").strip():
                messages.error(request, "Enter the organisation's name.")
                return redirect(request.path)
            if not form.is_valid():
                return render(request, "onboarding/partials/affiliation_details.html",
                              self.details(request.POST, form))
            if request.POST.get("org"):
                org = get_object_or_404(Organization, uuid=request.POST["org"])
                note = f"Added {org.name}."
            elif request.POST.get("ror"):
                record = s.ror_record(request.POST["ror"])
                if not record:
                    messages.error(request, "ROR didn't answer. Try again in a moment.")
                    return redirect(request.path)
                org = s.organization_for_ror(record)
                note = f"Added {org.name}."
            else:
                org = Organization.objects.create(
                    name=request.POST["org_name"].strip(), type=form.cleaned_data["type"],
                    city=form.cleaned_data["city"],
                )
                s.make_manager(person, org, Affiliation.MembershipType.OWNER)
                note = f"Added {org.name}. You look after its page in the portal until you hand it on."
            self.affiliate(person, org, form.cleaned_data)
            messages.success(request, note)
            if request.headers.get("HX-Request"):
                response = HttpResponse()
                response["HX-Redirect"] = request.path
                return response
            return redirect(request.path)
        if action == "primary":
            aff = get_object_or_404(Affiliation, pk=request.POST.get("aff"), person=person)
            person.affiliations.update(is_primary=False)
            aff.is_primary = True
            aff.save(update_fields=["is_primary"])
            return redirect(request.get_full_path())
        if action == "ended":
            aff = get_object_or_404(Affiliation, pk=request.POST.get("aff"), person=person)
            aff.end_date = request.POST.get("end") or str(timezone.now().year)
            aff.is_primary = False
            aff.save(update_fields=["end_date", "is_primary"])
            return redirect(request.get_full_path())
        if action == "remove":
            aff = get_object_or_404(Affiliation, pk=request.POST.get("aff"), person=person)
            if aff.type >= Affiliation.MembershipType.OWNER:
                messages.error(request, f"You look after {aff.organization.name}'s page. Hand it to someone else before you leave it.")
            else:
                aff.delete()
            return redirect(request.get_full_path())
        if action == "independent":
            self.ob.independent = True
            self.ob.save(update_fields=["independent"])
            return self.advance()
        if action == "continue":
            if not person.affiliations.exists() and not self.ob.independent:
                return self.show(400, rows=self.rows(), **self.search_context(),
                             error="Add where you work, or choose that you're not affiliated with an organisation.")
            self.ob.independent = False if person.affiliations.exists() else self.ob.independent
            self.ob.save(update_fields=["independent"])
            return self.advance()
        return redirect(request.get_full_path())

    def affiliate(self, person, org, data):
        # Membership in an organisation's list needs its managers, unless the person's
        # email shows they work there. Their own statement of where they work is theirs.
        managers = s.managers_of(org).exclude(person=person)
        kind = Affiliation.MembershipType.MEMBER
        if managers.exists() and not s.domain_email(person, org):
            kind = Affiliation.MembershipType.PENDING
        aff, created = Affiliation.objects.get_or_create(person=person, organization=org, defaults={"type": kind})
        aff.start_date = data.get("start") or aff.start_date
        if data.get("end"):
            aff.end_date = data.get("end")
        if data.get("main") and not data.get("end"):
            person.affiliations.exclude(pk=aff.pk).update(is_primary=False)
            aff.is_primary = True
        elif not person.affiliations.filter(is_primary=True).exclude(pk=aff.pk).exists() and not data.get("end"):
            aff.is_primary = True
        aff.save()
        dept = (data.get("department") or "").strip()
        if dept:
            cfg = person.config or {}
            cfg.setdefault("departments", {})[str(org.pk)] = dept
            person.config = cfg
            person.save(update_fields=["config"])
        self.ob.independent = False
        self.ob.save(update_fields=["independent"])


class OrganizationSearch(LoginRequiredMixin, View):
    """What the portal and ROR find for a typed name, for the affiliation and manage pages."""

    def get(self, request):
        q = request.GET.get("q", "").strip()
        mode = request.GET.get("mode", "affiliation")
        local, ror = [], None
        if len(q) >= 2:
            local_orgs = Organization.objects.filter(Q(name__icontains=q) | Q(alternative_names__icontains=q))[:6]
            held_rors = set()
            for org in local_orgs:
                rid = s.ror_id_of(org)
                held_rors.add(rid)
                local.append({"org": org, "ror": rid, "parent": org.parent.name if org.parent_id else "",
                              "managed": s.managers_of(org).exists()})
            found = s.ror_search(q)
            ror = [r for r in (found or []) if r["ror"] not in held_rors] if found is not None else None
        return render(request, "onboarding/partials/org_results.html", {
            "q": q, "local": local, "ror": ror, "mode": mode,
        })


class AccountsStep(StepMixin, View):
    step = "accounts"
    template_name = "onboarding/welcome/accounts.html"

    def get(self, request):
        return self.show(**identity_context(request))

    def post(self, request):
        if request.POST.get("action") == "skip":
            return self.advance(skipped=True)
        ids = identifier_formset(request.user, request.POST)
        if not ids.is_valid():
            return self.show(400, **{**identity_context(request), "ids": ids})
        save_identifiers(request.user, ids)
        return self.advance()


class AboutStep(StepMixin, View):
    step = "about"
    template_name = "onboarding/welcome/about.html"

    def get(self, request):
        p = request.user
        links = [{"url": u} for u in (p.links or [])][:MAX_LINKS] or [{"url": ""}]
        return self.show(form=AboutForm(instance=p), links=LinkFormSet(prefix="links", initial=links))

    def post(self, request):
        p = request.user
        if request.POST.get("action") == "skip":
            return self.advance(skipped=True)
        form = AboutForm(request.POST, request.FILES, instance=p)
        links = LinkFormSet(request.POST, prefix="links")
        if not (form.is_valid() and links.is_valid()):
            return self.show(400, form=form, links=links)
        form.save()
        p.links = [f.cleaned_data["url"] for f in links.forms
                   if f.cleaned_data.get("url") and not f.cleaned_data.get("DELETE")]
        p.save(update_fields=["links"])
        return self.advance()


class CheckStep(StepMixin, View):
    step = "check"
    template_name = "onboarding/welcome/check.html"

    def get(self, request):
        return self.show(**profile_summary(request.user, self.ob))

    def post(self, request):
        missing = [k for k, _ in STEPS if k not in self.ob.done and k not in ("check", *OPTIONAL_STEPS)]
        if missing:
            messages.error(request, "One part still needs an answer before your profile goes live.")
            return redirect(step_url(missing[0]))
        self.ob.mark("check")
        self.ob.completed = timezone.now()
        self.ob.later = False
        self.ob.save(update_fields=["completed", "later"])
        messages.success(request, "Your profile is live.")
        return redirect("home")


def profile_summary(person, ob):
    """What the Confirm page shows: only what everyone will see."""
    affs = [{"aff": aff, "org": aff.organization}
            for aff in person.affiliations.select_related("organization").order_by("-is_primary", "end_date")]
    return {
        "affs": affs,
        "orcid": s.orcid_of(person),
        "identifiers": person.identifiers.exclude(type_id=ORCID).select_related("type"),
        "ob": ob,
    }


# --- Your identity, shared by the accounts step and the Account Center page -------------


def identity_context(request):
    """What the identity panel shows. Every change to signing in is made on allauth's own pages:
    linking and unlinking accounts on its connections page, adding and confirming emails (by
    code) on its email page, passwords on its password pages."""
    person = request.user
    emails = EmailAddress.objects.filter(user=person).order_by("-primary", "email")
    rows_email = []
    for e in emails:
        orgs = [a.organization for a in person.affiliations.select_related("organization")
                if s.email_matches(e.email, s.domains_of(a.organization))]
        rows_email.append({"email": e, "orgs": orgs})
    orcid_account = s.orcid_social_account(person)
    return {
        "orcid": s.orcid_of(person),
        "orcid_account": orcid_account,
        "orcid_provider": orcid_provider_id(),
        "other_accounts": SocialAccount.objects.filter(user=person).exclude(
            pk=getattr(orcid_account, "pk", None)
        ),
        "has_password": person.has_usable_password(),
        "email_rows": rows_email,
        "ids": identifier_formset(person),
        "orcid_matches": [c for c in s.candidates_for(person) if c["evidence"] != "name"],
    }


def orcid_provider_id():
    """The allauth provider that signs in to ORCID: ``orcid`` with real credentials, the test
    provider on the dev server."""
    from django.conf import settings

    return "dummy" if "allauth.socialaccount.providers.dummy" in settings.INSTALLED_APPS else "orcid"


def handle_identity_post(request):
    """Saves the identifiers that go into published metadata. Nothing about signing in."""
    if request.POST.get("action") != "identifiers":
        return None
    ids = identifier_formset(request.user, request.POST)
    if not ids.is_valid():
        return ids
    save_identifiers(request.user, ids)
    messages.success(request, "Identifiers saved.")
    return redirect(request.get_full_path() + "#identifiers")


class IdentityView(LoginRequiredMixin, FairDMTemplateView):
    template_name = "onboarding/identity/identity.html"
    page_title = "Your identity"
    page_lead = "How you sign in, the identifiers that go into published metadata with your name, and your email addresses."

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update(identity_context(self.request))
        return ctx

    def post(self, request):
        result = handle_identity_post(request)
        if result is None:
            return redirect(request.path)
        if isinstance(result, HttpResponse):
            return result
        ctx = self.get_context_data()
        ctx["ids"] = result
        return self.render_to_response(ctx, status=400)


# --- Organisations -----------------------------------------------------------------------


class ManageOrganizations(LoginRequiredMixin, FairDMTemplateView):
    template_name = "onboarding/organizations/manage.html"
    page_title = "Manage an organisation"
    page_lead = "Look after an organisation's page in the portal: who belongs to it, and who else may manage it."

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        person = self.request.user
        managed = Affiliation.objects.filter(
            person=person, type__gte=Affiliation.MembershipType.ADMIN
        ).select_related("organization")
        ctx["managed"] = [
            {"aff": a, "org": a.organization, "ror": s.ror_id_of(a.organization),
             "waiting": a.organization.manage_requests.filter(status="pending", goes_to="managers").count()
             + a.organization.affiliations.filter(type=Affiliation.MembershipType.PENDING).count()}
            for a in managed
        ]
        ctx["requests"] = person.organization_requests.select_related("organization")
        ctx["types"] = s.ROR_TYPES
        return ctx


class ManageFromRor(LoginRequiredMixin, View):
    def post(self, request):
        record = s.ror_record(request.POST.get("ror", ""))
        if not record:
            messages.error(request, "ROR didn't answer. Try again in a moment.")
            return redirect("onboarding:org-manage")
        org = s.organization_for_ror(record)
        return redirect("onboarding:org-take-control", uuid=org.uuid)


class TakeControl(LoginRequiredMixin, FairDMTemplateView):
    template_name = "onboarding/organizations/take_control.html"

    def dispatch(self, request, *args, **kwargs):
        self.org = get_object_or_404(Organization, uuid=kwargs["uuid"])
        return super().dispatch(request, *args, **kwargs)

    def get_page_title(self):
        return f"Manage {self.org.name}"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        person = self.request.user
        ctx["org"] = self.org
        ctx["ror"] = s.ror_id_of(self.org)
        ctx["domains"] = s.domains_of(self.org)
        ctx["route"] = s.control_route(person, self.org)
        ctx["pending"] = person.organization_requests.filter(organization=self.org, status="pending").first()
        ctx["emails"] = sorted(s.verified_emails(person))
        return ctx

    def post(self, request, uuid):
        person = request.user
        route = s.control_route(person, self.org)
        if person.organization_requests.filter(organization=self.org, status="pending").exists():
            return redirect(request.path)
        if route["route"] == "domain":
            s.make_manager(person, self.org, Affiliation.MembershipType.OWNER)
            OrganizationRequest.objects.create(
                person=person, organization=self.org, evidence="email-domain",
                evidence_detail=route["email"], goes_to="domain", status="approved",
                decided=timezone.now(), position=request.POST.get("position", ""),
            )
            messages.success(request, f"You now manage {self.org.name}'s page. Your email {route['email']} showed you work there.")
            return redirect("onboarding:org-managers", uuid=self.org.uuid)
        if route["route"] in ("managers", "community"):
            OrganizationRequest.objects.create(
                person=person, organization=self.org,
                evidence="email-domain" if route["email"] else "none",
                evidence_detail=route["email"] or "",
                goes_to=route["route"], position=request.POST.get("position", ""),
                note=request.POST.get("note", ""),
            )
            who = "its managers" if route["route"] == "managers" else "a community manager"
            messages.success(request, f"Your request is with {who}. We'll email you when they answer.")
        return redirect(request.path)


class NewOrganization(LoginRequiredMixin, FairDMTemplateView):
    template_name = "onboarding/organizations/new.html"
    page_title = "Add an organisation"
    page_lead = "For a research group, lab or organisation the Research Organization Registry doesn't list."

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["types"] = s.ROR_TYPES
        ctx["name"] = self.request.GET.get("name", "")
        return ctx

    def post(self, request):
        name = request.POST.get("name", "").strip()
        if not name:
            messages.error(request, "Enter the organisation's name.")
            return redirect(request.path)
        parent = None
        kind, _, value = request.POST.get("parent", "").partition(":")
        if kind == "ror":
            record = s.ror_record(value)
            parent = s.organization_for_ror(record) if record else None
        elif kind == "org":
            parent = Organization.objects.filter(pk=value).first()
        org = Organization.objects.create(
            name=name, type=request.POST.get("type") or "other", parent=parent,
            city=request.POST.get("city", "")[:255], profile=request.POST.get("about", ""),
            links=[request.POST["website"]] if request.POST.get("website") else [],
        )
        s.make_manager(request.user, org, Affiliation.MembershipType.OWNER)
        messages.success(request, f"{org.name} is in the portal, and you manage its page.")
        return redirect("onboarding:org-managers", uuid=org.uuid)


class OrganizationManagers(LoginRequiredMixin, UserPassesTestMixin, FairDMTemplateView):
    template_name = "onboarding/organizations/managers.html"

    def dispatch(self, request, *args, **kwargs):
        self.org = get_object_or_404(Organization, uuid=kwargs["uuid"])
        return super().dispatch(request, *args, **kwargs)

    def test_func(self):
        role = s.role_in(self.request.user, self.org)
        return (role or 0) >= Affiliation.MembershipType.ADMIN or is_community_manager(self.request.user)

    def get_page_title(self):
        return f"{self.org.name}: people"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        org = self.org
        me = self.request.user
        affs = org.affiliations.select_related("person").order_by("-type", "person__name")
        ctx.update({
            "org": org,
            "ror": s.ror_id_of(org),
            "domains": s.domains_of(org),
            "my_role": s.role_in(me, org),
            "owner": affs.filter(type=Affiliation.MembershipType.OWNER).first(),
            "managers": [a for a in affs if a.type >= Affiliation.MembershipType.ADMIN],
            "members": [a for a in affs if a.type == Affiliation.MembershipType.MEMBER],
            "joining": [
                {"aff": a, "email": s.domain_email(a.person, org)}
                for a in affs if a.type == Affiliation.MembershipType.PENDING
            ],
            "manage_requests": org.manage_requests.filter(status="pending", goes_to="managers").select_related("person"),
            "children": Organization.objects.filter(parent=org),
            "Types": Affiliation.MembershipType,
        })
        return ctx

    def post(self, request, uuid):
        org = self.org
        me = request.user
        action = request.POST.get("action")
        my_role = s.role_in(me, org) or 0
        if action in ("approve-join", "decline-join"):
            aff = get_object_or_404(Affiliation, pk=request.POST.get("aff"), organization=org)
            if action == "approve-join":
                aff.type = Affiliation.MembershipType.MEMBER
                aff.save(update_fields=["type"])
                messages.success(request, f"{aff.person.name} is listed as a member.")
            else:
                aff.delete()
                messages.info(request, f"{aff.person.name} isn't listed. Their profile still says where they work.")
        elif action in ("approve-manage", "decline-manage"):
            req = get_object_or_404(OrganizationRequest, pk=request.POST.get("req"), organization=org)
            if action == "approve-manage":
                s.approve_request(req, me)
                messages.success(request, f"{req.person.name} can now manage {org.name}'s page.")
            else:
                req.status = "declined"
                req.decided_by, req.decided = me, timezone.now()
                req.decision_note = request.POST.get("reason", "")
                req.save()
                messages.info(request, f"Declined. {req.person.name} will be told.")
        elif action == "role":
            aff = get_object_or_404(Affiliation, pk=request.POST.get("aff"), organization=org)
            new = int(request.POST.get("role"))
            if aff.type == Affiliation.MembershipType.OWNER:
                messages.error(request, "Hand ownership to someone else first.")
            elif new in (Affiliation.MembershipType.MEMBER, Affiliation.MembershipType.ADMIN):
                aff.type = new
                aff.save(update_fields=["type"])
                messages.success(request, f"{aff.person.name} is now {'a manager' if new == Affiliation.MembershipType.ADMIN else 'a member'}.")
        elif action == "transfer" and my_role == Affiliation.MembershipType.OWNER:
            aff = get_object_or_404(Affiliation, pk=request.POST.get("aff"), organization=org)
            Affiliation.objects.filter(organization=org, person=me).update(type=Affiliation.MembershipType.ADMIN)
            aff.type = Affiliation.MembershipType.OWNER
            aff.save(update_fields=["type"])
            messages.success(request, f"{aff.person.name} now owns {org.name}'s page. You're still a manager.")
        elif action == "remove":
            aff = get_object_or_404(Affiliation, pk=request.POST.get("aff"), organization=org)
            if aff.type == Affiliation.MembershipType.OWNER:
                messages.error(request, "The owner can't be removed. Hand ownership on first.")
            else:
                aff.delete()
                messages.info(request, f"{aff.person.name} is no longer listed.")
        return redirect(request.path)


# --- Requests to review ------------------------------------------------------------------


def domain_emails(claimant, profile):
    """The claimant's confirmed emails at one of the profile's organisations, as (email, org) pairs.

    It doesn't decide the claim. It is evidence the community manager weighs, and it goes a long
    way: only someone who works there can confirm an address at that domain.
    """
    if not profile:
        return []
    orgs = {a.organization for a in profile.affiliations.select_related("organization")}
    orgs |= {c.affiliation for c in Contribution.objects.filter(contributor=profile, affiliation__isnull=False)
             .select_related("affiliation")}
    out = []
    for org in sorted(orgs, key=lambda o: o.name):
        email = s.domain_email(claimant, org)
        if email:
            out.append((email, org.name))
    return out


class ReviewRequests(UserPassesTestMixin, FairDMTemplateView):
    template_name = "onboarding/review/requests.html"
    page_title = "Requests to review"
    page_lead = "People asking to join a profile that matches only by name, to manage an organisation nobody manages yet, or not to be listed."

    def test_func(self):
        return is_community_manager(self.request.user)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        claims = []
        for c in ProfileClaim.objects.filter(status="pending").select_related("claimant", "profile"):
            claims.append({
                "claim": c,
                "credits": s.credits_of(c.profile) if c.profile else [],
                "claimant_orcid": s.orcid_of(c.claimant),
                "claimant_affs": [a.organization.name for a in c.claimant.affiliations.select_related("organization")],
                "claimant_emails": sorted(s.verified_emails(c.claimant)),
                "profile_affs": [a.organization.name for a in c.profile.affiliations.select_related("organization")] if c.profile else [],
                "domain_emails": domain_emails(c.claimant, c.profile),
            })
        ctx["claims"] = claims
        ctx["org_requests"] = OrganizationRequest.objects.filter(status="pending", goes_to="community").select_related("person", "organization")
        ctx["objections"] = Invitation.objects.filter(answer__in=["objected", "not-me"], reviewed=False).select_related("profile", "invited_by")
        return ctx

    def post(self, request):
        action = request.POST.get("action")
        me = request.user
        if action in ("approve-claim", "decline-claim"):
            claim = get_object_or_404(ProfileClaim, pk=request.POST.get("pk"), status="pending")
            if action == "approve-claim" and claim.profile:
                ghost = claim.profile
                claim.delete()
                s.join_profile(claim.claimant, ghost, ProfileClaim.Evidence.NAME, decided_by=me, note=claim.note)
                messages.success(request, f"Joined {claim.profile_name} to {claim.claimant.name}'s profile.")
            else:
                claim.status = "declined"
                claim.decided_by, claim.decided = me, timezone.now()
                claim.decision_note = request.POST.get("reason", "")
                claim.save()
                messages.info(request, f"Declined. {claim.claimant.name} will be told why.")
        elif action in ("approve-org", "decline-org"):
            req = get_object_or_404(OrganizationRequest, pk=request.POST.get("pk"), status="pending")
            if action == "approve-org":
                s.approve_request(req, me)
                messages.success(request, f"{req.person.name} now manages {req.organization.name}'s page.")
            else:
                req.status = "declined"
                req.decided_by, req.decided = me, timezone.now()
                req.decision_note = request.POST.get("reason", "")
                req.save()
                messages.info(request, "Declined.")
        elif action in ("hide-name", "keep", "done-not-me"):
            inv = get_object_or_404(Invitation, pk=request.POST.get("pk"))
            inv.reviewed, inv.reviewed_by = True, me
            inv.save(update_fields=["reviewed", "reviewed_by"])
            if action == "hide-name":
                p = inv.profile
                p.name = "Withheld at their request"
                p.alternative_names = []
                p.profile = ""
                p.links = []
                p.save()
                messages.success(request, "Their name is withheld on the portal's pages. Published DOIs keep the credit as it was.")
            else:
                messages.info(request, "Marked as dealt with.")
        return redirect(request.path)

