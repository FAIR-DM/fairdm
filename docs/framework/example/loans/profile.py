from fairdm.contrib.contributors.forms.profile import (
    PersonProfileForm as ShippedPersonProfileForm,
)


class PersonProfileForm(ShippedPersonProfileForm):
    """The profile form of the sediment cores portal, without the languages field."""

    class Meta(ShippedPersonProfileForm.Meta):
        fields = [
            name for name in ShippedPersonProfileForm.Meta.fields if name != "lang"
        ]
