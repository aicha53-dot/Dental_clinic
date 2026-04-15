from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from accounts.decorators import legacy_login_required as login_required, role_required
from legacy_app.models import (
    Antecedent,
    Certificat,
    Consultation,
    DocumentMedical,
    DossierMedical,
    InterventionMedecin,
    Medecin,
    Ordonnance,
    Patient,
    Prescription,
    SituationFinanciere,
)

from .forms import (
    LegacyAntecedentForm,
    LegacyCertificatForm,
    LegacyConsultationForm,
    LegacyDocumentForm,
    LegacyInterventionForm,
    LegacyOrdonnanceForm,
)


def _actor_label(request):
    return request.session.get("legacy_username") or request.session.get("legacy_full_name") or "SYSTEM"


def _current_medecin(request):
    legacy_user_id = request.session.get("legacy_user_id")
    if not legacy_user_id:
        return None
    return Medecin.objects.filter(pk=legacy_user_id).first()


def _get_or_create_dossier(patient, request):
    dossier = DossierMedical.objects.filter(patient=patient).order_by("-date_creation", "-id").first()
    if dossier:
        return dossier

    medecin = _current_medecin(request)
    return DossierMedical.objects.create(
        patient=patient,
        medecin=medecin,
        date_creation=timezone.now(),
        date_modification=timezone.now(),
        cree_par=_actor_label(request),
        modifie_par=_actor_label(request),
    )


def _doctor_navigation_context(section):
    return {"doctor_nav_section": section}


@login_required
@role_required("doctor", "admin")
def record_list(request):
    records = DossierMedical.objects.select_related("patient", "medecin").order_by("-date_creation", "-id")[:50]
    latest_consultations = {}
    consultations = Consultation.objects.select_related("dossier__patient").order_by("-date_consultation", "-id")
    for consultation in consultations:
        latest_consultations.setdefault(consultation.dossier_id, consultation)

    record_rows = []
    for record in records:
        latest_consultation = latest_consultations.get(record.id)
        record_rows.append(
            {
                "record": record,
                "latest_consultation": latest_consultation,
                "antecedents_count": Antecedent.objects.filter(patient=record.patient).count(),
                "certificats_count": Certificat.objects.filter(dossier=record).count(),
                "documents_count": DocumentMedical.objects.filter(dossier=record).count(),
            }
        )

    return render(
        request,
        "records/list.html",
        {
            "record_rows": record_rows,
            **_doctor_navigation_context("records"),
        },
    )


@login_required
@role_required("doctor", "admin")
def record_create(request):
    return redirect("record_list")


@login_required
@role_required("doctor", "admin")
def record_update(request, pk):
    return redirect("record_list")


@login_required
@role_required("doctor", "admin")
def record_delete(request, pk):
    return redirect("record_list")


@login_required
@role_required("doctor", "admin")
def consultation_create_view(request, patient_id):
    patient = get_object_or_404(Patient, pk=patient_id)
    dossier = _get_or_create_dossier(patient, request)
    if request.method == "POST":
        form = LegacyConsultationForm(request.POST, dossier_instance=dossier)
        if form.is_valid():
            consultation = Consultation.objects.create(
                dossier=dossier,
                date_consultation=form.cleaned_data["date_consultation"],
                statut=form.cleaned_data.get("statut") or "PLANIFIE",
                observation_medecin=form.cleaned_data.get("observation_medecin") or None,
                date_creation=timezone.now(),
                date_modification=timezone.now(),
                cree_par=_actor_label(request),
                modifie_par=_actor_label(request),
            )
            dossier.notes = form.cleaned_data.get("dossier_notes") or dossier.notes
            dossier.medecin = dossier.medecin or _current_medecin(request)
            dossier.date_modification = timezone.now()
            dossier.modifie_par = _actor_label(request)
            dossier.save()
            messages.success(request, "Consultation créée avec succès.")
            return redirect("patient_detail", pk=patient.pk)
    else:
        form = LegacyConsultationForm(dossier_instance=dossier)

    return render(
        request,
        "records/consultation_form.html",
        {
            "form": form,
            "patient": patient,
            "dossier": dossier,
            "page_title": "Nouvelle consultation",
            **_doctor_navigation_context("consultations"),
        },
    )


@login_required
@role_required("doctor", "admin")
def consultation_edit_view(request, pk):
    consultation = get_object_or_404(Consultation.objects.select_related("dossier__patient"), pk=pk)
    dossier = consultation.dossier
    patient = dossier.patient
    if request.method == "POST":
        form = LegacyConsultationForm(request.POST, consultation_instance=consultation, dossier_instance=dossier)
        if form.is_valid():
            consultation.date_consultation = form.cleaned_data["date_consultation"]
            consultation.statut = form.cleaned_data.get("statut") or "PLANIFIE"
            consultation.observation_medecin = form.cleaned_data.get("observation_medecin") or None
            consultation.date_modification = timezone.now()
            consultation.modifie_par = _actor_label(request)
            consultation.save()
            dossier.notes = form.cleaned_data.get("dossier_notes") or dossier.notes
            dossier.date_modification = timezone.now()
            dossier.modifie_par = _actor_label(request)
            dossier.save()
            messages.success(request, "Consultation mise à jour.")
            return redirect("patient_detail", pk=patient.pk)
    else:
        form = LegacyConsultationForm(consultation_instance=consultation, dossier_instance=dossier)

    return render(
        request,
        "records/consultation_form.html",
        {
            "form": form,
            "patient": patient,
            "dossier": dossier,
            "consultation": consultation,
            "page_title": "Modifier la consultation",
            **_doctor_navigation_context("consultations"),
        },
    )


@login_required
@role_required("doctor", "admin")
def antecedent_create_view(request, patient_id):
    patient = get_object_or_404(Patient, pk=patient_id)
    if request.method == "POST":
        form = LegacyAntecedentForm(request.POST)
        if form.is_valid():
            Antecedent.objects.create(
                patient=patient,
                nom=form.cleaned_data["nom"],
                categorie=form.cleaned_data.get("categorie") or None,
                niveau_de_risque=form.cleaned_data.get("niveau_de_risque") or None,
                description=form.cleaned_data.get("description") or None,
                date_creation=timezone.now(),
                date_modification=timezone.now(),
                cree_par=_actor_label(request),
                modifie_par=_actor_label(request),
            )
            messages.success(request, "Antécédent ajouté.")
            return redirect("patient_detail", pk=patient.pk)
    else:
        form = LegacyAntecedentForm()

    return render(
        request,
        "records/antecedent_form.html",
        {
            "form": form,
            "patient": patient,
            "page_title": "Ajouter un antécédent",
            **_doctor_navigation_context("records"),
        },
    )


@login_required
@role_required("doctor", "admin")
def antecedent_edit_view(request, pk):
    antecedent = get_object_or_404(Antecedent.objects.select_related("patient"), pk=pk)
    patient = antecedent.patient
    if request.method == "POST":
        form = LegacyAntecedentForm(request.POST, antecedent_instance=antecedent)
        if form.is_valid():
            antecedent.nom = form.cleaned_data["nom"]
            antecedent.categorie = form.cleaned_data.get("categorie") or None
            antecedent.niveau_de_risque = form.cleaned_data.get("niveau_de_risque") or None
            antecedent.description = form.cleaned_data.get("description") or None
            antecedent.date_modification = timezone.now()
            antecedent.modifie_par = _actor_label(request)
            antecedent.save()
            messages.success(request, "Antécédent mis à jour.")
            return redirect("patient_detail", pk=patient.pk)
    else:
        form = LegacyAntecedentForm(antecedent_instance=antecedent)

    return render(
        request,
        "records/antecedent_form.html",
        {
            "form": form,
            "patient": patient,
            "antecedent": antecedent,
            "page_title": "Modifier un antécédent",
            **_doctor_navigation_context("records"),
        },
    )


@login_required
@role_required("doctor", "admin")
def intervention_create_view(request, consultation_id):
    consultation = get_object_or_404(Consultation.objects.select_related("dossier__patient"), pk=consultation_id)
    if request.method == "POST":
        form = LegacyInterventionForm(request.POST)
        if form.is_valid():
            InterventionMedecin.objects.create(
                consultation=consultation,
                acte=form.cleaned_data.get("acte"),
                prix_patient=form.cleaned_data.get("prix_patient"),
                num_dent=form.cleaned_data.get("num_dent"),
                date_creation=timezone.now(),
                date_modification=timezone.now(),
                cree_par=_actor_label(request),
                modifie_par=_actor_label(request),
            )
            messages.success(request, "Intervention ajoutée.")
            return redirect("patient_detail", pk=consultation.dossier.patient.pk)
    else:
        form = LegacyInterventionForm()

    return render(
        request,
        "records/intervention_form.html",
        {
            "form": form,
            "consultation": consultation,
            "patient": consultation.dossier.patient,
            "page_title": "Ajouter un acte / intervention",
            **_doctor_navigation_context("consultations"),
        },
    )


@login_required
@role_required("doctor", "admin")
def intervention_edit_view(request, pk):
    intervention = get_object_or_404(InterventionMedecin.objects.select_related("consultation__dossier__patient"), pk=pk)
    if request.method == "POST":
        form = LegacyInterventionForm(request.POST, intervention_instance=intervention)
        if form.is_valid():
            intervention.acte = form.cleaned_data.get("acte")
            intervention.prix_patient = form.cleaned_data.get("prix_patient")
            intervention.num_dent = form.cleaned_data.get("num_dent")
            intervention.date_modification = timezone.now()
            intervention.modifie_par = _actor_label(request)
            intervention.save()
            messages.success(request, "Intervention mise à jour.")
            return redirect("patient_detail", pk=intervention.consultation.dossier.patient.pk)
    else:
        form = LegacyInterventionForm(intervention_instance=intervention)

    return render(
        request,
        "records/intervention_form.html",
        {
            "form": form,
            "consultation": intervention.consultation,
            "patient": intervention.consultation.dossier.patient,
            "intervention": intervention,
            "page_title": "Modifier un acte / intervention",
            **_doctor_navigation_context("consultations"),
        },
    )


@login_required
@role_required("doctor", "admin")
def ordonnance_create_view(request, consultation_id):
    consultation = get_object_or_404(Consultation.objects.select_related("dossier__patient"), pk=consultation_id)
    dossier = consultation.dossier
    if request.method == "POST":
        form = LegacyOrdonnanceForm(request.POST)
        if form.is_valid():
            ordonnance = Ordonnance.objects.create(
                dossier=dossier,
                consultation=consultation,
                date_ordo=form.cleaned_data["date_ordo"],
                date_creation=timezone.now(),
                date_modification=timezone.now(),
                cree_par=_actor_label(request),
                modifie_par=_actor_label(request),
            )
            if form.cleaned_data.get("medicament"):
                Prescription.objects.create(
                    ordonnance=ordonnance,
                    medicament=form.cleaned_data.get("medicament"),
                    quantite=form.cleaned_data.get("quantite"),
                    frequence=form.cleaned_data.get("frequence") or None,
                    duree_en_jours=form.cleaned_data.get("duree_en_jours"),
                    date_creation=timezone.now(),
                    date_modification=timezone.now(),
                    cree_par=_actor_label(request),
                    modifie_par=_actor_label(request),
                )
            messages.success(request, "Ordonnance créée.")
            return redirect("patient_detail", pk=dossier.patient.pk)
    else:
        form = LegacyOrdonnanceForm()

    return render(
        request,
        "records/ordonnance_form.html",
        {
            "form": form,
            "consultation": consultation,
            "patient": dossier.patient,
            "page_title": "Créer une ordonnance",
            **_doctor_navigation_context("prescriptions"),
        },
    )


@login_required
@role_required("doctor", "admin")
def ordonnance_edit_view(request, pk):
    ordonnance = get_object_or_404(Ordonnance.objects.select_related("dossier__patient", "consultation"), pk=pk)
    prescription = Prescription.objects.filter(ordonnance=ordonnance).order_by("-id").first()
    if request.method == "POST":
        form = LegacyOrdonnanceForm(request.POST, ordonnance_instance=ordonnance, prescription_instance=prescription)
        if form.is_valid():
            ordonnance.date_ordo = form.cleaned_data["date_ordo"]
            ordonnance.date_modification = timezone.now()
            ordonnance.modifie_par = _actor_label(request)
            ordonnance.save()

            if prescription is None and form.cleaned_data.get("medicament"):
                prescription = Prescription(ordonnance=ordonnance, cree_par=_actor_label(request), date_creation=timezone.now())

            if prescription is not None:
                prescription.medicament = form.cleaned_data.get("medicament")
                prescription.quantite = form.cleaned_data.get("quantite")
                prescription.frequence = form.cleaned_data.get("frequence") or None
                prescription.duree_en_jours = form.cleaned_data.get("duree_en_jours")
                prescription.date_modification = timezone.now()
                prescription.modifie_par = _actor_label(request)
                prescription.save()

            messages.success(request, "Ordonnance mise à jour.")
            return redirect("patient_detail", pk=ordonnance.dossier.patient.pk)
    else:
        form = LegacyOrdonnanceForm(ordonnance_instance=ordonnance, prescription_instance=prescription)

    return render(
        request,
        "records/ordonnance_form.html",
        {
            "form": form,
            "ordonnance": ordonnance,
            "patient": ordonnance.dossier.patient,
            "page_title": "Modifier une ordonnance",
            **_doctor_navigation_context("prescriptions"),
        },
    )


@login_required
@role_required("doctor", "admin")
def certificat_create_view(request, dossier_id):
    dossier = get_object_or_404(DossierMedical.objects.select_related("patient"), pk=dossier_id)
    if request.method == "POST":
        form = LegacyCertificatForm(request.POST)
        if form.is_valid():
            Certificat.objects.create(
                dossier=dossier,
                date_debut=form.cleaned_data.get("date_debut"),
                date_fin=form.cleaned_data.get("date_fin"),
                duree=form.cleaned_data.get("duree"),
                note_medecin=form.cleaned_data.get("note_medecin") or None,
                date_creation=timezone.now(),
                date_modification=timezone.now(),
                cree_par=_actor_label(request),
                modifie_par=_actor_label(request),
            )
            messages.success(request, "Certificat créé.")
            return redirect("patient_detail", pk=dossier.patient.pk)
    else:
        form = LegacyCertificatForm()

    return render(
        request,
        "records/certificat_form.html",
        {
            "form": form,
            "dossier": dossier,
            "patient": dossier.patient,
            "page_title": "Créer un certificat",
            **_doctor_navigation_context("certificats"),
        },
    )


@login_required
@role_required("doctor", "admin")
def certificat_edit_view(request, pk):
    certificat = get_object_or_404(Certificat.objects.select_related("dossier__patient"), pk=pk)
    if request.method == "POST":
        form = LegacyCertificatForm(request.POST, certificat_instance=certificat)
        if form.is_valid():
            certificat.date_debut = form.cleaned_data.get("date_debut")
            certificat.date_fin = form.cleaned_data.get("date_fin")
            certificat.duree = form.cleaned_data.get("duree")
            certificat.note_medecin = form.cleaned_data.get("note_medecin") or None
            certificat.date_modification = timezone.now()
            certificat.modifie_par = _actor_label(request)
            certificat.save()
            messages.success(request, "Certificat mis à jour.")
            return redirect("patient_detail", pk=certificat.dossier.patient.pk)
    else:
        form = LegacyCertificatForm(certificat_instance=certificat)

    return render(
        request,
        "records/certificat_form.html",
        {
            "form": form,
            "certificat": certificat,
            "patient": certificat.dossier.patient,
            "page_title": "Modifier un certificat",
            **_doctor_navigation_context("certificats"),
        },
    )


@login_required
@role_required("doctor", "admin")
def document_create_view(request, dossier_id):
    dossier = get_object_or_404(DossierMedical.objects.select_related("patient"), pk=dossier_id)
    if request.method == "POST":
        form = LegacyDocumentForm(request.POST)
        if form.is_valid():
            DocumentMedical.objects.create(
                dossier=dossier,
                type_document=form.cleaned_data.get("type_document") or None,
                titre=form.cleaned_data.get("titre") or None,
                nom_fichier=form.cleaned_data.get("nom_fichier") or None,
                chemin_fichier=form.cleaned_data["chemin_fichier"],
                taille_octets=form.cleaned_data.get("taille_octets"),
                date_document=form.cleaned_data.get("date_document"),
                date_creation=timezone.now(),
                date_modification=timezone.now(),
                cree_par=_actor_label(request),
                modifie_par=_actor_label(request),
            )
            messages.success(request, "Document médical ajouté.")
            return redirect("patient_detail", pk=dossier.patient.pk)
    else:
        form = LegacyDocumentForm()

    return render(
        request,
        "records/document_form.html",
        {
            "form": form,
            "dossier": dossier,
            "patient": dossier.patient,
            "page_title": "Ajouter un document médical",
            **_doctor_navigation_context("records"),
        },
    )


@login_required
@role_required("doctor", "admin")
def document_edit_view(request, pk):
    document = get_object_or_404(DocumentMedical.objects.select_related("dossier__patient"), pk=pk)
    if request.method == "POST":
        form = LegacyDocumentForm(request.POST, document_instance=document)
        if form.is_valid():
            document.type_document = form.cleaned_data.get("type_document") or None
            document.titre = form.cleaned_data.get("titre") or None
            document.nom_fichier = form.cleaned_data.get("nom_fichier") or None
            document.chemin_fichier = form.cleaned_data["chemin_fichier"]
            document.taille_octets = form.cleaned_data.get("taille_octets")
            document.date_document = form.cleaned_data.get("date_document")
            document.date_modification = timezone.now()
            document.modifie_par = _actor_label(request)
            document.save()
            messages.success(request, "Document médical mis à jour.")
            return redirect("patient_detail", pk=document.dossier.patient.pk)
    else:
        form = LegacyDocumentForm(document_instance=document)

    return render(
        request,
        "records/document_form.html",
        {
            "form": form,
            "document": document,
            "patient": document.dossier.patient,
            "page_title": "Modifier un document médical",
            **_doctor_navigation_context("records"),
        },
    )


@login_required
@role_required("doctor", "admin")
def consultation_list(request):
    consultations = Consultation.objects.select_related("dossier__patient").order_by("-date_consultation", "-id")[:50]
    consultation_rows = []
    for consultation in consultations:
        consultation_rows.append(
            {
                "consultation": consultation,
                "patient": consultation.dossier.patient,
                "dossier": consultation.dossier,
                "interventions_count": InterventionMedecin.objects.filter(consultation=consultation).count(),
                "ordonnances_count": Ordonnance.objects.filter(consultation=consultation).count(),
            }
        )

    return render(
        request,
        "records/doctor_module_list.html",
        {
            "page_title": "Consultations",
            "page_subtitle": "Liste réelle des consultations liées aux dossiers médicaux du cabinet.",
            "table_columns": ["Patient", "Dossier", "Date", "Statut", "Actes", "Ordonnances", "Action"],
            "rows": consultation_rows,
            "row_type": "consultations",
            "primary_action_label": "Voir les dossiers médicaux",
            "primary_action_url": "record_list",
            "secondary_action_label": "Voir les rendez-vous",
            "secondary_action_url": "appointment_list",
            **_doctor_navigation_context("consultations"),
        },
    )


@login_required
@role_required("doctor", "admin")
def prescription_list(request):
    ordonnances = Ordonnance.objects.select_related("dossier__patient", "consultation").order_by("-date_ordo", "-id")[:50]
    prescription_rows = []
    for ordonnance in ordonnances:
        prescription_rows.append(
            {
                "ordonnance": ordonnance,
                "patient": ordonnance.dossier.patient,
                "prescription": Prescription.objects.filter(ordonnance=ordonnance).order_by("-id").first(),
            }
        )

    return render(
        request,
        "records/doctor_module_list.html",
        {
            "page_title": "Prescriptions",
            "page_subtitle": "Suivi des ordonnances et prescriptions médicamenteuses créées depuis les consultations.",
            "table_columns": ["Patient", "Ordonnance", "Consultation", "Date", "Médicament", "Posologie", "Action"],
            "rows": prescription_rows,
            "row_type": "prescriptions",
            "primary_action_label": "Voir les consultations",
            "primary_action_url": "consultation_list",
            "secondary_action_label": "Voir les dossiers médicaux",
            "secondary_action_url": "record_list",
            **_doctor_navigation_context("prescriptions"),
        },
    )


@login_required
@role_required("doctor", "admin")
def certificat_list(request):
    certificats = Certificat.objects.select_related("dossier__patient").order_by("-date_debut", "-id")[:50]
    certificat_rows = []
    for certificat in certificats:
        certificat_rows.append(
            {
                "certificat": certificat,
                "patient": certificat.dossier.patient,
                "dossier": certificat.dossier,
            }
        )

    return render(
        request,
        "records/doctor_module_list.html",
        {
            "page_title": "Certificats",
            "page_subtitle": "Liste réelle des certificats médicaux associés aux dossiers patients.",
            "table_columns": ["Patient", "Dossier", "Certificat", "Début", "Fin", "Durée", "Action"],
            "rows": certificat_rows,
            "row_type": "certificats",
            "primary_action_label": "Voir les dossiers médicaux",
            "primary_action_url": "record_list",
            "secondary_action_label": "Voir les consultations",
            "secondary_action_url": "consultation_list",
            **_doctor_navigation_context("certificats"),
        },
    )


def doctor_patient_context(patient):
    dossier = DossierMedical.objects.filter(patient=patient).order_by("-date_creation", "-id").first()
    consultations = Consultation.objects.filter(dossier__patient=patient).order_by("-date_consultation", "-id")[:20]
    antecedents = Antecedent.objects.filter(patient=patient).order_by("categorie", "nom")[:20]
    ordonnances = Ordonnance.objects.filter(dossier__patient=patient).order_by("-date_ordo", "-id")[:20]
    certificats = Certificat.objects.filter(dossier__patient=patient).order_by("-date_debut", "-id")[:20]
    documents = DocumentMedical.objects.filter(dossier__patient=patient).order_by("-date_document", "-id")[:20]
    interventions = InterventionMedecin.objects.filter(consultation__dossier__patient=patient).select_related("acte", "consultation").order_by("-id")[:20]
    situation_financiere = SituationFinanciere.objects.filter(dossier__patient=patient).select_related("dossier").first()

    return {
        "doctor_dossier": dossier,
        "doctor_consultations": consultations,
        "doctor_antecedents": antecedents,
        "doctor_ordonnances": ordonnances,
        "doctor_certificats": certificats,
        "doctor_documents": documents,
        "doctor_interventions": interventions,
        "doctor_finance": situation_financiere,
    }
