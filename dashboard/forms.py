from decimal import Decimal

from django import forms

from legacy_app.models import Acte, CabinetMedical, Medicament, Role, Utilisateur


SEXE_CHOICES = [
    ("", "Non renseigné"),
    ("F", "Femme"),
    ("M", "Homme"),
]


class LegacyUserForm(forms.Form):
    nom = forms.CharField(max_length=100)
    prenom = forms.CharField(max_length=100)
    email = forms.EmailField(max_length=150)
    login = forms.CharField(max_length=64)
    role = forms.ModelChoiceField(queryset=Role.objects.all().order_by("libelle"))
    actif = forms.BooleanField(required=False, initial=True)
    tel = forms.CharField(max_length=40, required=False)
    adresse = forms.CharField(max_length=255, required=False)
    cin = forms.CharField(max_length=32, required=False)
    sexe = forms.ChoiceField(choices=SEXE_CHOICES, required=False)
    date_naissance = forms.DateField(required=False, widget=forms.DateInput(attrs={"type": "date"}))
    password = forms.CharField(
        required=False,
        widget=forms.PasswordInput(render_value=False),
        help_text="Laisser vide en modification pour conserver le mot de passe actuel.",
    )
    specialite = forms.CharField(max_length=150, required=False)
    num_cnss = forms.CharField(max_length=100, required=False)
    commission = forms.DecimalField(max_digits=8, decimal_places=2, required=False, initial=Decimal("0.00"))

    def __init__(self, *args, user_instance=None, **kwargs):
        self.user_instance = user_instance
        super().__init__(*args, **kwargs)

        for field in self.fields.values():
            if isinstance(field.widget, forms.Textarea):
                field.widget.attrs.setdefault("rows", 3)
            field.widget.attrs.setdefault("class", "form-control")

        if user_instance is not None:
            self.fields["nom"].initial = user_instance.nom
            self.fields["prenom"].initial = user_instance.prenom
            self.fields["email"].initial = user_instance.email
            self.fields["login"].initial = user_instance.login
            self.fields["role"].initial = user_instance.role
            self.fields["actif"].initial = user_instance.actif == 1
            self.fields["tel"].initial = user_instance.tel
            self.fields["adresse"].initial = user_instance.adresse
            self.fields["cin"].initial = user_instance.cin
            self.fields["sexe"].initial = user_instance.sexe
            self.fields["date_naissance"].initial = user_instance.date_naissance

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        existing = Utilisateur.objects.filter(email=email)
        if self.user_instance is not None:
            existing = existing.exclude(pk=self.user_instance.pk)
        if existing.exists():
            raise forms.ValidationError("Cet email est déjà utilisé.")
        return email

    def clean_login(self):
        login = self.cleaned_data["login"].strip()
        existing = Utilisateur.objects.filter(login=login)
        if self.user_instance is not None:
            existing = existing.exclude(pk=self.user_instance.pk)
        if existing.exists():
            raise forms.ValidationError("Ce login est déjà utilisé.")
        return login

    def clean_password(self):
        password = self.cleaned_data.get("password", "").strip()
        if self.user_instance is None and not password:
            raise forms.ValidationError("Le mot de passe est requis pour créer un utilisateur.")
        return password


class PasswordResetForm(forms.Form):
    new_password = forms.CharField(
        label="Nouveau mot de passe",
        widget=forms.PasswordInput(render_value=False),
        min_length=4,
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["new_password"].widget.attrs.setdefault("class", "form-control")


class LegacyRoleForm(forms.ModelForm):
    class Meta:
        model = Role
        fields = ["libelle", "privileges"]
        widgets = {"privileges": forms.Textarea(attrs={"rows": 4})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")


class CabinetMedicalForm(forms.ModelForm):
    class Meta:
        model = CabinetMedical
        fields = [
            "nom",
            "nom_medecin",
            "logo",
            "slogan",
            "adresse",
            "telephone1",
            "telephone2",
            "email",
            "site_web",
            "instagram",
            "facebook",
            "description",
        ]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")


class ActeForm(forms.ModelForm):
    class Meta:
        model = Acte
        fields = ["libelle", "categorie", "prix_base", "description"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")


class MedicamentForm(forms.ModelForm):
    class Meta:
        model = Medicament
        fields = [
            "nom",
            "laboratoire",
            "type_medicament",
            "forme",
            "remboursable",
            "prix_unitaire",
            "description",
        ]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")
