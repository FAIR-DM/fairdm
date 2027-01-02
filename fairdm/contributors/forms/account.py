"""allauth forms customised for FairDM."""

from allauth.account import forms as account_forms
from allauth.account.adapter import get_adapter
from allauth.core import context
from allauth.socialaccount import forms as social_forms
from crispy_forms.helper import FormHelper
from django import forms
from django.utils.translation import gettext_lazy as _

from fairdm.contributors.adapters import profile_to_take_over


class LoginForm(account_forms.LoginForm):
    """allauth login form with a crispy helper.

    Args:
        *args: Passed to the allauth form.
        **kwargs: Passed to the allauth form.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = "post"
        self.helper.form_action = "account_login"
        self.helper.form_id = "login-form"


class UserTokenForm(account_forms.UserTokenForm):
    """allauth reset-link check that also applies ``can_reset_password``.

    The account adapter stops new mail. This stops a link sent before that, which
    stays valid for as long as the person's password is unchanged.
    """

    def clean(self):
        """Refuse the link as invalid when the person may not reset a password."""
        cleaned_data = super().clean()
        if not self.reset_user.can_reset_password():
            raise get_adapter().validation_error("invalid_password_reset")
        return cleaned_data


class SignupForm(account_forms.SignupForm):
    """allauth signup form with a crispy helper.

    Args:
        *args: Passed to the allauth form.
        **kwargs: Passed to the allauth form.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = "post"
        self.helper.form_action = "account_signup"
        self.helper.form_id = "signup-form"

    @staticmethod
    def refuse_uninvited_address(email):
        """Refuse a sign-up address other than the one an invitation went to.

        Accepting an invitation keeps its address in the session, which opens sign-up,
        by password or through ORCID, even where only invited people may sign up.
        Signing up with another address would use that opening for an address nobody
        invited.

        Args:
            email: The address entered, or None.

        Raises:
            ValidationError: The session holds an invitation's address and ``email`` is
                another.
        """
        request = context.request
        invited = request.session.get("account_verified_email") if request else None
        if invited and (email or "").strip().lower() != invited.lower():
            raise forms.ValidationError(
                _("Sign up with %(email)s, the address your invitation was sent to.")
                % {"email": invited}
            )

    def clean_email(self):
        """Refuse an address other than the one an invitation went to.

        Returns:
            The address.
        """
        self.refuse_uninvited_address(self.cleaned_data.get("email"))
        return super().clean_email()

    def validate_unique_email(self, value):
        """Accept an email an unclaimed profile was credited under.

        allauth would count the profile as an account and refuse the sign-up. The
        account adapter's ``new_user`` signs up as that profile instead.

        Args:
            value: The address entered.

        Returns:
            The address.
        """
        if profile_to_take_over(context.request, value) is not None:
            self.account_already_exists = False
            return value
        return super().validate_unique_email(value)


class SocialSignupForm(social_forms.SignupForm):
    """allauth social signup form with a display name and a crispy helper.

    Args:
        *args: Passed to the allauth form.
        **kwargs: Passed to the allauth form.

    Attributes:
        name: The display name.
    """

    name = forms.CharField(
        label=_("Display name"),
        max_length=255,
        required=False,
        help_text=_("How you would like to be addressed within the portal."),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = "post"
        self.helper.form_action = "socialaccount_signup"
        self.helper.form_id = "social-signup-form"

    def clean_email(self):
        """Refuse an address other than the one an invitation went to.

        Returns:
            The address.
        """
        SignupForm.refuse_uninvited_address(self.cleaned_data.get("email"))
        return super().clean_email()
