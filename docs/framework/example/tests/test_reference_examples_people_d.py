"""The examples on the profile forms and contribution levels reference pages run
and give the values the pages quote."""

import pytest
from reference import contribution_levels_and_record_access as levels
from reference import profile_forms
from sediments.factories import SedimentSampleFactory

from fairdm.contributors.choices import ContributionLevel
from fairdm.contributors.services.crediting import Crediting
from fairdm.factories import OrganizationFactory, PersonFactory


def credit(record, level):
    """A person credited on ``record`` at ``level``."""
    person = PersonFactory()
    crediting = Crediting(record)
    contribution = crediting.add(person)
    crediting.update(contribution, roles=[], level=level)
    return person


@pytest.mark.django_db
class TestProfileFormsExamples:
    def test_the_setting_names_the_form_of_each_kind(self):
        forms = profile_forms.configured_forms()

        assert forms.endswith("PersonProfileForm")

    def test_the_editing_page_ships_the_person_form(self):
        form = profile_forms.shipped_person_form()

        assert form.__name__ == "PersonProfileForm"

    def test_a_link_must_be_https(self):
        assert profile_forms.check_a_link() == (3, "insecure")

    def test_lines_are_trimmed_and_deduplicated(self):
        assert profile_forms.clean_lines() == ["Ada Lovelace", "A. Lovelace"]

    def test_the_person_form_has_an_unnamed_section_and_one_about_you(self):
        assert profile_forms.person_sections() == [None, "About you"]

    def test_an_insecure_link_is_refused(self):
        ada = PersonFactory(name="Ada Lovelace", is_claimed=True)

        errors = profile_forms.insecure_link(ada)

        assert len(errors) == 1
        assert "https://" in errors[0]

    def test_the_website_is_dropped_from_the_links_it_repeats(self):
        gfz = OrganizationFactory(name="GFZ Helmholtz Centre")

        links = profile_forms.website_and_links(gfz)

        assert links == ["https://gfz.de", "https://ror.org/04aj4c181"]


@pytest.mark.django_db
class TestContributionLevelsExamples:
    def test_levels_compare_and_carry_a_label(self):
        assert levels.compare_levels() == (True, "Can manage")

    def test_a_permission_needs_a_level(self):
        assert levels.level_a_permission_needs() == "EDIT"

    def test_a_record_reports_what_a_user_holds(self):
        sample = SedimentSampleFactory()
        editor = credit(sample.dataset, ContributionLevel.EDIT)

        above, level, needed, can_manage = levels.ask_a_record(sample, editor)

        assert above[0] == sample.dataset
        assert level == ContributionLevel.EDIT
        assert needed == ContributionLevel.EDIT
        assert can_manage is False

    def test_permissions_follow_the_level(self):
        sample = SedimentSampleFactory()
        editor = credit(sample.dataset, ContributionLevel.EDIT)

        can_edit, can_delete = levels.ask_permissions(editor, sample.dataset, sample)

        assert (can_edit, can_delete) == (True, False)

    def test_filters_keep_what_the_level_allows(self):
        sample = SedimentSampleFactory()
        editor = credit(sample.dataset, ContributionLevel.EDIT)

        held, offered, visible = levels.filter_by_level(editor)

        assert sample.dataset in set(held)
        assert sample.dataset in set(offered)
        assert sample in set(visible)

    def test_a_sample_says_who_may_see_it(self):
        sample = SedimentSampleFactory()
        editor = credit(sample.dataset, ContributionLevel.EDIT)

        assert levels.ask_who_may_see(editor, sample) == (True, False)
        assert levels.ask_who_may_see(None, sample) == (False, False)
