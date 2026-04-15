from django import forms

from legacy_app.models import Acte, Medicament


CONSULTATION_STATUS_CHOICES = [
    ("PLANIFIE", "Planifiée"),
    ("EN_COURS", "En cours"),
    ("TERMINE", "Terminée"),
]

RISQUE_CHOICES = [
    ("FAIBLE", "Faible"),
    ("MOYEN", "Moyen"),
    ("ELEVE", "Élevé"),
]

DOCUMENT_TYPE_CHOICES = [
    ("SCAN", "Scan"),
    ("RADIO", "Radio"),
    ("PDF", "PDF"),
    ("AUTRE", "Autre"),
]


class LegacyConsultationForm(forms.Form):
    date_consultation = forms.DateTimeField(widget=forms.DateTimeInput(attrs={"type": "datetime-local"}))
    statut = forms.ChoiceField(choices=CONSULTATION_STATUS_CHOICES, required=False)
    observation_medecin = forms.CharField(widget=forms.Textarea(attrs={"rows": 5}), required=False)
    dossier_notes = forms.CharField(widget=forms.Textarea(attrs={"rows": 4}), required=False)

    def __init__(self, *args, consultation_instance=None, dossier_instance=None, **kwargs):
        self.consultation_instance = consultation_instance
        self.dossier_instance = dossier_instance
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")

        if consultation_instance is not None:
            self.fields["date_consultation"].initial = consultation_instance.date_consultation
            self.fields["statut"].initial = consultation_instance.statut
            self.fields["observation_medecin"].initial = consultation_instance.observation_medecin
        if dossier_instance is not None:
            self.fields["dossier_notes"].initial = dossier_instance.notes


class LegacyAntecedentForm(forms.Form):
    nom = forms.CharField(max_length=255)
    categorie = forms.CharField(max_length=150, required=False)
    niveau_de_risque = forms.ChoiceField(choices=RISQUE_CHOICES, required=False)
    description = forms.CharField(widget=forms.Textarea(attrs={"rows": 4}), required=False)

    def __init__(self, *args, antecedent_instance=None, **kwargs):
        self.antecedent_instance = antecedent_instance
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")
        if antecedent_instance is not None:
            self.fields["nom"].initial = antecedent_instance.nom
            self.fields["categorie"].initial = antecedent_instance.categorie
            self.fields["niveau_de_risque"].initial = antecedent_instance.niveau_de_risque
            self.fields["description"].initial = antecedent_instance.description


class LegacyInterventionForm(forms.Form):
    acte = forms.ModelChoiceField(queryset=Acte.objects.all().order_by("libelle"), required=False)
    prix_patient = forms.DecimalField(max_digits=10, decimal_places=2, required=False)
    num_dent = forms.IntegerField(required=False)

    def __init__(self, *args, intervention_instance=None, **kwargs):
        self.intervention_instance = intervention_instance
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")
        self.fields["acte"].label_from_instance = lambda obj: obj.libelle
        if intervention_instance is not None:
            self.fields["acte"].initial = intervention_instance.acte
            self.fields["prix_patient"].initial = intervention_instance.prix_patient
            self.fields["num_dent"].initial = intervention_instance.num_dent


class LegacyOrdonnanceForm(forms.Form):
    date_ordo = forms.DateField(widget=forms.DateInput(attrs={"type": "date"}))
    medicament = forms.ModelChoiceField(queryset=Medicament.objects.all().order_by("nom"), required=False)
    quantite = forms.IntegerField(required=False)
    frequence = forms.CharField(max_length=100, required=False)
    duree_en_jours = forms.IntegerField(required=False)

    def __init__(self, *args, ordonnance_instance=None, prescription_instance=None, **kwargs):
        self.ordonnance_instance = ordonnance_instance
        self.prescription_instance = prescription_instance
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")
        self.fields["medicament"].label_from_instance = lambda obj: obj.nom
        if ordonnance_instance is not None:
            self.fields["date_ordo"].initial = ordonnance_instance.date_ordo
        if prescription_instance is not None:
            self.fields["medicament"].initial = prescription_instance.medicament
            self.fields["quantite"].initial = prescription_instance.quantite
            self.fields["frequence"].initial = prescription_instance.frequence
            self.fields["duree_en_jours"].initial = prescription_instance.duree_en_jours


class LegacyCertificatForm(forms.Form):
    date_debut = forms.DateField(required=False, widget=forms.DateInput(attrs={"type": "date"}))
    date_fin = forms.DateField(required=False, widget=forms.DateInput(attrs={"type": "date"}))
    duree = forms.IntegerField(required=False)
    note_medecin = forms.CharField(widget=forms.Textarea(attrs={"rows": 4}), required=False)

    def __init__(self, *args, certificat_instance=None, **kwargs):
        self.certificat_instance = certificat_instance
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")
        if certificat_instance is not None:
            self.fields["date_debut"].initial = certificat_instance.date_debut
            self.fields["date_fin"].initial = certificat_instance.date_fin
            self.fields["duree"].initial = certificat_instance.duree
            self.fields["note_medecin"].initial = certificat_instance.note_medecin


class LegacyDocumentForm(forms.Form):
    type_document = forms.ChoiceField(choices=DOCUMENT_TYPE_CHOICES, required=False)
    titre = forms.CharField(max_length=200, required=False)
    nom_fichier = forms.CharField(max_length=255, required=False)
    chemin_fichier = forms.CharField(max_length=500)
    taille_octets = forms.IntegerField(required=False)
    date_document = forms.DateTimeField(required=False, widget=forms.DateTimeInput(attrs={"type": "datetime-local"}))

    def __init__(self, *args, document_instance=None, **kwargs):
        self.document_instance = document_instance
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")
        if document_instance is not None:
            self.fields["type_document"].initial = document_instance.type_document
            self.fields["titre"].initial = document_instance.titre
            self.fields["nom_fichier"].initial = document_instance.nom_fichier
            self.fields["chemin_fichier"].initial = document_instance.chemin_fichier
            self.fields["taille_octets"].initial = document_instance.taille_octets
            self.fields["date_document"].initial = document_instance.date_document
