from django import forms


ROLE_CHOICES = [
    ("admin", "Administrateur"),
    ("secretary", "Secrétaire"),
    ("doctor", "Médecin"),
    ("patient", "Patient"),
]


class RegisterForm(forms.Form):
    username = forms.CharField(max_length=64, label="Login")
    email = forms.EmailField(max_length=150, label="Email")
    password = forms.CharField(widget=forms.PasswordInput, min_length=4, label="Mot de passe")
    password2 = forms.CharField(widget=forms.PasswordInput, min_length=4, label="Confirmer le mot de passe")
    first_name = forms.CharField(max_length=100, required=False, label="Prénom")
    last_name = forms.CharField(max_length=100, required=False, label="Nom")
    role = forms.ChoiceField(choices=ROLE_CHOICES, label="Type de compte", initial="patient")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")

    def clean(self):
        cleaned = super().clean()
        p1 = cleaned.get("password")
        p2 = cleaned.get("password2")
        if p1 and p2 and p1 != p2:
            raise forms.ValidationError("Les mots de passe ne correspondent pas.")
        return cleaned
