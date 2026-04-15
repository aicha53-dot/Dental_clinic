from django import forms


SEXE_CHOICES = [
    ("", "Non renseigné"),
    ("F", "Femme"),
    ("M", "Homme"),
]


class LegacyPatientForm(forms.Form):
    nom = forms.CharField(max_length=100)
    prenom = forms.CharField(max_length=100)
    date_naissance = forms.DateField(required=False, widget=forms.DateInput(attrs={"type": "date"}))
    sexe = forms.ChoiceField(choices=SEXE_CHOICES, required=False)
    telephone = forms.CharField(max_length=40, required=False)
    adresse = forms.CharField(max_length=255, required=False)
    assurance = forms.CharField(max_length=8, required=False)
    num_affiliation = forms.CharField(max_length=50, required=False)
    etat_civil = forms.CharField(max_length=11, required=False)

    def __init__(self, *args, patient_instance=None, **kwargs):
        self.patient_instance = patient_instance
        super().__init__(*args, **kwargs)

        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")

        if patient_instance is not None:
            self.fields["nom"].initial = patient_instance.nom
            self.fields["prenom"].initial = patient_instance.prenom
            self.fields["date_naissance"].initial = patient_instance.date_naissance
            self.fields["sexe"].initial = patient_instance.sexe
            self.fields["telephone"].initial = patient_instance.telephone
            self.fields["adresse"].initial = patient_instance.adresse
            self.fields["assurance"].initial = patient_instance.assurance
            self.fields["num_affiliation"].initial = patient_instance.num_affiliation
            self.fields["etat_civil"].initial = patient_instance.etat_civil
