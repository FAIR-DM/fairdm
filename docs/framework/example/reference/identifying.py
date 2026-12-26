"""Examples for the Identifying reference page."""


def start(ada):
    from allauth.socialaccount.models import SocialAccount

    from fairdm.contrib.contributors.services.identifying import Identifying

    account = SocialAccount.objects.get(user=ada, provider="orcid")
    Identifying(ada).link_orcid(account)
    return Identifying(ada).orcid()  # "0000-0002-1825-0097"


def formats():
    from fairdm.contrib.contributors.services.identifying import Identifying
    from fairdm.core.vocabularies import RESEARCHER_ID

    return Identifying.FORMATS[RESEARCHER_ID]["example"]  # "A-1234-2008"


def normalise():
    from fairdm.contrib.contributors.services.identifying import Identifying
    from fairdm.core.vocabularies import RESEARCHER_ID

    return Identifying.normalise(RESEARCHER_ID, "a-1234-2008")  # "A-1234-2008"


def shown():
    from fairdm.contrib.contributors.services.identifying import Identifying
    from fairdm.core.vocabularies import ISNI

    return Identifying.shown(ISNI, "0000000123456789")  # "0000 0001 2345 6789"


def holder_of(ada):
    from fairdm.contrib.contributors.services.identifying import Identifying
    from fairdm.core.vocabularies import ORCID

    return Identifying.holder_of(ORCID, "0000-0002-1825-0097", exclude=ada)


def orcid_account(ada):
    from fairdm.contrib.contributors.services.identifying import Identifying

    return Identifying(ada).orcid_account()


def orcid(ada):
    from fairdm.contrib.contributors.services.identifying import Identifying

    return Identifying(ada).orcid()


def link_orcid(ada, account):
    from fairdm.contrib.contributors.services.identifying import Identifying

    Identifying(ada).link_orcid(account)


def unlink_orcid(ada, account):
    from fairdm.contrib.contributors.services.identifying import Identifying

    Identifying(ada).unlink_orcid(account)


def other_identifiers(ada):
    from fairdm.contrib.contributors.services.identifying import Identifying

    return Identifying(ada).other_identifiers()


def save_other_identifiers(ada):
    from fairdm.contrib.contributors.services.identifying import Identifying
    from fairdm.core.vocabularies import RESEARCHER_ID

    Identifying(ada).save_other_identifiers([(RESEARCHER_ID, "A-1234-2008")])


def offered_types():
    from fairdm.core.vocabularies import PERSON_IDENTIFIER_TYPES

    return PERSON_IDENTIFIER_TYPES


def connect_receiver(sociallogin):
    from fairdm.contrib.contributors.signals import link_orcid_on_connect

    link_orcid_on_connect(sender=None, sociallogin=sociallogin)


def disconnect_receiver(account):
    from fairdm.contrib.contributors.signals import unlink_orcid_on_disconnect

    unlink_orcid_on_disconnect(sender=None, socialaccount=account)
