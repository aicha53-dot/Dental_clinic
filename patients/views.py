from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from accounts.decorators import legacy_login_required as login_required, role_required
from legacy_app.models import Antecedent, Consultation, DossierMedical, Ordonnance, Patient, Rdv

from .forms import LegacyPatientForm
from records.views import doctor_patient_context


def _actor_label(request):
    return request.session.get("legacy_username") or request.session.get("legacy_full_name") or "SYSTEM"


@login_required
def patient_list(request):
    query = request.GET.get("q", "").strip()
    patients = Patient.objects.all().order_by("nom", "prenom")

    if query:
        patients = patients.filter(Q(nom__icontains=query) | Q(prenom__icontains=query) | Q(telephone__icontains=query))

    return render(
        request,
        "patients/list.html",
        {
            "patients": patients[:100],
            "query": query,
            "is_secretary": request.session.get("legacy_role") == "secretary",
        },
    )


@login_required
@role_required("secretary", "admin")
def patient_create(request):
    if request.method == "POST":
        form = LegacyPatientForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            patient = Patient.objects.create(
                nom=data["nom"],
                prenom=data["prenom"],
                date_naissance=data.get("date_naissance"),
                sexe=data.get("sexe") or None,
                telephone=data.get("telephone") or None,
                adresse=data.get("adresse") or None,
                assurance=data.get("assurance") or None,
                num_affiliation=data.get("num_affiliation") or None,
                etat_civil=data.get("etat_civil") or None,
                date_creation=timezone.now(),
                date_modification=timezone.now(),
                cree_par=_actor_label(request),
                modifie_par=_actor_label(request),
            )
            messages.success(request, "Patient créé avec succès.")
            return redirect("patient_detail", pk=patient.pk)
    else:
        form = LegacyPatientForm()

    return render(
        request,
        "patients/form.html",
        {"form": form, "title": "Créer un patient", "is_secretary": True},
    )


@login_required
@role_required("secretary", "admin")
def patient_update(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    if request.method == "POST":
        form = LegacyPatientForm(request.POST, patient_instance=patient)
        if form.is_valid():
            data = form.cleaned_data
            patient.nom = data["nom"]
            patient.prenom = data["prenom"]
            patient.date_naissance = data.get("date_naissance")
            patient.sexe = data.get("sexe") or None
            patient.telephone = data.get("telephone") or None
            patient.adresse = data.get("adresse") or None
            patient.assurance = data.get("assurance") or None
            patient.num_affiliation = data.get("num_affiliation") or None
            patient.etat_civil = data.get("etat_civil") or None
            patient.date_modification = timezone.now()
            patient.modifie_par = _actor_label(request)
            patient.save()
            messages.success(request, "Patient mis à jour avec succès.")
            return redirect("patient_detail", pk=patient.pk)
    else:
        form = LegacyPatientForm(patient_instance=patient)

    return render(
        request,
        "patients/form.html",
        {"form": form, "title": "Modifier le patient", "patient": patient, "is_secretary": True},
    )


@login_required
def patient_detail(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    appointments = Rdv.objects.filter(patient=patient).order_by("-date_rdv", "-heure")[:20]
    records = DossierMedical.objects.filter(patient=patient).select_related("medecin").order_by("-date_creation", "-id")
    consultations = Consultation.objects.filter(dossier__patient=patient).order_by("-date_consultation", "-id")[:20]
    ordonnances = Ordonnance.objects.filter(dossier__patient=patient).order_by("-date_ordo", "-id")[:20]
    antecedents = Antecedent.objects.filter(patient=patient).order_by("categorie", "nom")[:20]
    is_secretary = request.session.get("legacy_role") == "secretary"
    context = {
        "patient": patient,
        "appointments": appointments,
        "records": records,
        "consultations": consultations,
        "ordonnances": ordonnances,
        "antecedents": antecedents,
        "is_secretary": is_secretary,
    }
    if not is_secretary:
        context.update(doctor_patient_context(patient))
        context["doctor_nav_section"] = "records"

    return render(request, "patients/detail.html", context)


@login_required
@role_required("secretary", "admin")
def patient_delete(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    if request.method == "POST":
        has_rdv = Rdv.objects.filter(patient=patient).exists()
        has_records = DossierMedical.objects.filter(patient=patient).exists()
        has_consultations = Consultation.objects.filter(dossier__patient=patient).exists()

        if has_rdv or has_records or has_consultations:
            messages.error(request, "Suppression impossible : ce patient possède déjà des rendez-vous ou un historique médical.")
            return redirect("patient_detail", pk=patient.pk)

        patient.delete()
        messages.success(request, "Patient supprimé avec succès.")
        return redirect("patient_list")

    return redirect("patient_detail", pk=patient.pk)
