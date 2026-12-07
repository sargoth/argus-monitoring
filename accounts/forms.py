from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm, AdminUserCreationForm, UserChangeForm, PasswordResetForm, \
    SetPasswordForm
from django.forms import ModelForm, EmailField

from accounts.mixins import CleanEmailMixin

UserModel = get_user_model()


class UserRegistrationForm(CleanEmailMixin, UserCreationForm):
    email = EmailField(required=True)

    class Meta(UserCreationForm.Meta):
        model = UserModel
        fields = UserCreationForm.Meta.fields + ("email", "timezone")


class CustomAdminUserCreationForm(CleanEmailMixin, AdminUserCreationForm):
    pass


class CustomAdminUserChangeForm(CleanEmailMixin, UserChangeForm):
    pass


class UserProfileUpdateForm(CleanEmailMixin, ModelForm):
    class Meta:
        model = UserModel
        fields = ["username", "email", "display_name", "timezone"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].disabled = True
        self.fields["username"].help_text = "Username cannot be changed."


class UserPasswordResetForm(PasswordResetForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["email"].widget.attrs.update({
            "placeholder": "Enter the email you registered with"
        })


class UserSetPasswordForm(SetPasswordForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["new_password1"].widget.attrs.update({
            "placeholder": "Enter your new password"
        })
        self.fields["new_password2"].widget.attrs.update({
            "placeholder": "Confirm your new password"
        })


class ResendActivationEmailForm(forms.Form):
    email = forms.EmailField(required=True)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["email"].widget.attrs.update({
            "placeholder": "Enter your email address",
            "autocomplete": "email"
        })
        self.fields["email"].help_text = "Activation links expire after 24 hours."
