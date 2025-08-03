from django import forms
from .models import UserModel


class CustomUserCreationForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)
    retype_password = forms.CharField(widget=forms.PasswordInput)

    class Meta:
        model = UserModel
        fields = ["username", "email", "password"]

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        retype_password = cleaned_data.get("retype_password")

        if password and retype_password and password != retype_password:
            self.add_error("retype_password", "Passwords do not match.")

        return cleaned_data
