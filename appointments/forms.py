from django import forms

from legacy_app.models import DetailJournee, Facture, ListeAttente, Patient


RDV_STATUS_CHOICES = [
    ("PLANIFIE", "Planifié"),
    ("CONFIRME", "Confirmé"),
    ("ANNULE", "Annulé"),
    ("TERMINE", "Terminé"),
]


class LegacyAppointmentForm(forms.Form):
    patient = forms.ModelChoiceField(queryset=Patient.objects.all().order_by("nom", "prenom"))
    detail_journee = forms.ModelChoiceField(queryset=DetailJournee.objects.select_related("agenda").order_by("date_jour"))
    heure = forms.TimeField(widget=forms.TimeInput(attrs={"type": "time"}))
    statut = forms.ChoiceField(choices=RDV_STATUS_CHOICES, initial="PLANIFIE")
    motif = forms.CharField(max_length=255, required=False)
    note_medecin = forms.CharField(required=False, widget=forms.Textarea(attrs={"rows": 3}))
    liste_attente = forms.ModelChoiceField(
        queryset=ListeAttente.objects.all().order_by("-date_creation"),
        required=False,
        empty_label="Aucune entrée liste d'attente",
    )

    def __init__(self, *args, appointment_instance=None, **kwargs):
        self.appointment_instance = appointment_instance
        super().__init__(*args, **kwargs)

        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")

        self.fields["detail_journee"].label_from_instance = (
            lambda obj: f"{obj.date_jour:%d/%m/%Y} • Médecin #{obj.agenda.medecin_id}"
        )
        self.fields["patient"].label_from_instance = lambda obj: f"{obj.prenom} {obj.nom}"

        if appointment_instance is not None:
            self.fields["patient"].initial = appointment_instance.patient
            self.fields["detail_journee"].initial = appointment_instance.detail_journee
            self.fields["heure"].initial = appointment_instance.heure
            self.fields["statut"].initial = appointment_instance.statut or "PLANIFIE"
            self.fields["motif"].initial = appointment_instance.motif
            self.fields["note_medecin"].initial = appointment_instance.note_medecin
            self.fields["liste_attente"].initial = appointment_instance.liste_attente


class WaitingListForm(forms.Form):
    nom = forms.CharField(max_length=150)

    def __init__(self, *args, waiting_instance=None, **kwargs):
        self.waiting_instance = waiting_instance
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")
        if waiting_instance is not None:
            self.fields["nom"].initial = waiting_instance.nom


class PaymentUpdateForm(forms.ModelForm):
    class Meta:
        model = Facture
        fields = ["total_paye", "reste", "statut"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")
