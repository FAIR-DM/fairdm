"""allauth's sign-up form, told that a profile credited under an email is not an account."""

from fairdm.contrib.contributors.forms.account import SignupForm as ContributorSignupForm

from .adapters import credited_profile


class SignupForm(ContributorSignupForm):
    def validate_unique_email(self, value):
        # A profile credited before its person joined holds the email but has never signed in.
        # allauth would count it as an account and refuse the sign-up. The adapter's ``new_user``
        # signs up as that profile instead.
        if credited_profile(value) is not None:
            self.account_already_exists = False
            return value
        return super().validate_unique_email(value)
