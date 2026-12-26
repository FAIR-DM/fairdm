"""Examples for the legal documents reference page."""


def publish_terms():
    from mvp_compliance.models import Document

    terms = Document.objects.create(name="Terms of use", slug="terms-of-use")
    terms.versions.create(
        markdown="# Terms of use\n\nLoans are returned within 30 days."
    ).publish()
    return terms


def terms_address():
    from django.urls import reverse

    return reverse("mvp_compliance:document", args=["terms-of-use"])


def enforced_outstanding(ada):
    from mvp_compliance.models import Document

    return Document.objects.enforced_outstanding_for(ada)


def publish_refused(version, editor):
    from mvp_compliance.exceptions import PublishError

    try:
        version.publish(publisher=editor)
    except PublishError as refused:
        return str(refused)
    return None


def may_skip_agreement(user):
    return user.has_perm("mvp_compliance.skip_agreement")
