from django import forms
from django.contrib.auth.forms import UserCreationForm
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Submit
from .models import User, StoredAccount

class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("first_name","last_name","company_name","department","job_title","email","phone_mobile","phone_internal","avatar")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = "post"
        self.helper.add_input(Submit("submit", "Save", css_class="btn btn-primary"))

class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=False)

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # کلاس‌ها و placeholder ها برای Bootstrap 5 + floating labels
        self.fields["username"].widget = forms.TextInput(attrs={
            "class": "form-control", "placeholder": "Username", "autocomplete": "username"
        })
        self.fields["email"].widget = forms.EmailInput(attrs={
            "class": "form-control", "placeholder": "Email (optional)", "autocomplete": "email"
        })
        self.fields["password1"].widget = forms.PasswordInput(attrs={
            "class": "form-control", "placeholder": "Password", "autocomplete": "new-password"
        })
        self.fields["password2"].widget = forms.PasswordInput(attrs={
            "class": "form-control", "placeholder": "Confirm password", "autocomplete": "new-password"
        })
class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("first_name","last_name","company_name","department","job_title","email","phone_mobile","phone_internal","avatar")

class StoredAccountForm(forms.ModelForm):
    class Meta:
        model = StoredAccount
        fields = ("category","label","username","address","secret","description")
        labels = {
            "label": "Title / Label",
            "address": "Host / URL / Address",
            "secret": "Password / Token / API Key",
        }
        help_texts = {
            "label": "A short title to recognize this account.",
            "secret": "Will be stored encrypted (Fernet). Leave blank to keep current secret.",
        }
        widgets = {
            "category": forms.Select(attrs={"class":"form-select"}),
            "label": forms.TextInput(attrs={"class":"form-control", "placeholder":"e.g. Personal Gmail"}),
            "username": forms.TextInput(attrs={"class":"form-control", "placeholder":"e.g. user@example.com"}),
            "address": forms.TextInput(attrs={"class":"form-control", "placeholder":"e.g. gmail.com or https://..."}),
            "secret": forms.PasswordInput(render_value=False, attrs={"class":"form-control", "placeholder":"Enter secret"}),
            "description": forms.Textarea(attrs={"class":"form-control", "rows":4, "placeholder":"Optional notes..."}),
        }


class ConfirmPasswordForm(forms.Form):
    password = forms.CharField(widget=forms.PasswordInput, label="Confirm your password")

