from datetime import date, datetime, time, timedelta

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone

from accounts.decorators import legacy_login_required as login_required, role_required
from legacy_app.models import (
    AgendaMensuel,
    DetailJournee,
    Facture,
    ListeAttente,
    Medecin,
    Patient,
    PlageHoraire,
    Rdv,
    SituationFinanciere,
)

from .forms import LegacyAppointmentForm, PaymentUpdateForm, WaitingListForm


def _get_current_medecin_id(request):
    legacy_user_id = request.session.get("legacy_user_id")
    if not legacy_user_id:
        return None

    medecin = Medecin.objects.filter(pk=legacy_user_id).first()
    return medecin.pk if medecin else None


def _actor_label(request):
    return request.session.get("legacy_username") or request.session.get("legacy_full_name") or "SYSTEM"


def _is_secretary(request):
    return request.session.get("legacy_role") == "secretary"


def _build_appointment_queryset(request):
    appointments = Rdv.objects.select_related("patient", "detail_journee__agenda").order_by("-date_rdv", "-heure")
    medecin_id = _get_current_medecin_id(request)
    if medecin_id:
        doctor_appointments = appointments.filter(detail_journee__agenda__medecin_id=medecin_id)
        if doctor_appointments.exists():
            appointments = doctor_appointments
    return appointments


def _is_slot_available(detail_journee, heure, current_id=None):
    has_slot = PlageHoraire.objects.filter(detail_journee=detail_journee, heure_debut=heure).exists()
    overlapping = Rdv.objects.filter(detail_journee=detail_journee, heure=heure).exclude(statut="ANNULE")
    if current_id is not None:
        overlapping = overlapping.exclude(pk=current_id)
    return has_slot and not overlapping.exists()


@login_required
def appointment_list(request):
    filter_key = request.GET.get("filter", "").strip()
    appointments = _build_appointment_queryset(request)
    today = date.today()

    if filter_key == "today":
        appointments = appointments.filter(date_rdv=today)
    elif filter_key == "tomorrow":
        appointments = appointments.filter(date_rdv=today + timedelta(days=1))
    elif filter_key == "week":
        appointments = appointments.filter(date_rdv__range=(today, today + timedelta(days=7)))

    context = {
        "appointments": appointments[:50],
        "page_subtitle": "Liste réelle des rendez-vous issue de la table MySQL rdv.",
        "filter_key": filter_key,
        "is_secretary": _is_secretary(request),
    }
    return render(request, "appointments/list.html", context)


@login_required
@role_required("secretary", "admin")
def appointment_create(request):
    initial = {}
    waiting_id = request.GET.get("waiting_id")
    patient_id = request.GET.get("patient_id")

    if waiting_id:
        waiting_item = ListeAttente.objects.filter(pk=waiting_id).first()
        if waiting_item:
            initial["liste_attente"] = waiting_item
            initial["motif"] = f"Depuis liste d'attente : {waiting_item.nom}"
    if patient_id:
        patient = Patient.objects.filter(pk=patient_id).first()
        if patient:
            initial["patient"] = patient

    if request.method == "POST":
        form = LegacyAppointmentForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            detail_journee = data["detail_journee"]
            heure = data["heure"]
            if not _is_slot_available(detail_journee, heure):
                messages.error(request, "Créneau occupé ou indisponible. Merci de choisir un autre horaire.")
            else:
                Rdv.objects.create(
                    patient=data["patient"],
                    detail_journee=detail_journee,
                    liste_attente=data.get("liste_attente"),
                    date_rdv=detail_journee.date_jour,
                    heure=heure,
                    motif=data.get("motif") or None,
                    statut=data.get("statut") or "PLANIFIE",
                    note_medecin=data.get("note_medecin") or None,
                    date_creation=timezone.now(),
                    date_modification=timezone.now(),
                    cree_par=_actor_label(request),
                    modifie_par=_actor_label(request),
                )
                messages.success(request, "Rendez-vous créé avec succès.")
                return redirect("appointment_list")
    else:
        form = LegacyAppointmentForm(initial=initial)

    return render(
        request,
        "appointments/form.html",
        {"form": form, "title": "Programmer un rendez-vous", "is_secretary": True},
    )


@login_required
@role_required("secretary", "admin")
def appointment_update(request, pk):
    appointment = get_object_or_404(Rdv, pk=pk)
    if request.method == "POST":
        form = LegacyAppointmentForm(request.POST, appointment_instance=appointment)
        if form.is_valid():
            data = form.cleaned_data
            detail_journee = data["detail_journee"]
            heure = data["heure"]
            if not _is_slot_available(detail_journee, heure, current_id=appointment.pk):
                messages.error(request, "Créneau occupé ou indisponible. Merci de choisir un autre horaire.")
            else:
                appointment.patient = data["patient"]
                appointment.detail_journee = detail_journee
                appointment.liste_attente = data.get("liste_attente")
                appointment.date_rdv = detail_journee.date_jour
                appointment.heure = heure
                appointment.motif = data.get("motif") or None
                appointment.statut = data.get("statut") or "PLANIFIE"
                appointment.note_medecin = data.get("note_medecin") or None
                appointment.date_modification = timezone.now()
                appointment.modifie_par = _actor_label(request)
                appointment.save()
                messages.success(request, "Rendez-vous modifié avec succès.")
                return redirect("appointment_list")
    else:
        form = LegacyAppointmentForm(appointment_instance=appointment)

    return render(
        request,
        "appointments/form.html",
        {"form": form, "title": "Modifier le rendez-vous", "appointment": appointment, "is_secretary": True},
    )


@login_required
@role_required("secretary", "admin")
def appointment_delete(request, pk):
    appointment = get_object_or_404(Rdv, pk=pk)
    if request.method == "POST":
        appointment.statut = "ANNULE"
        appointment.date_modification = timezone.now()
        appointment.modifie_par = _actor_label(request)
        appointment.save()
        messages.success(request, "Le rendez-vous a été annulé.")
    return redirect("appointment_list")


@login_required
@role_required("secretary", "admin")
def agenda_view(request):
    selected_date_raw = request.GET.get("date", "").strip()
    try:
        selected_date = datetime.strptime(selected_date_raw, "%Y-%m-%d").date() if selected_date_raw else date.today()
    except ValueError:
        selected_date = date.today()

    details = (
        DetailJournee.objects.select_related("agenda__medecin__id")
        .filter(date_jour=selected_date)
        .order_by("agenda__medecin")
    )

    detail_ids = list(details.values_list("id", flat=True))
    medecins = []
    detail_by_medecin = {}
    for detail in details:
        medecin = detail.agenda.medecin
        doctor_user = getattr(medecin, "id", None)
        full_name = f"{getattr(doctor_user, 'prenom', '')} {getattr(doctor_user, 'nom', '')}".strip()
        medecins.append(
            {
                "pk": medecin.pk,
                "label": full_name or f"Dr. #{medecin.pk}",
            }
        )
        detail_by_medecin[medecin.pk] = detail

    if not medecins:
        medecins = [{"pk": None, "label": "Aucun médecin planifié"}]

    slots = (
        PlageHoraire.objects.filter(detail_journee_id__in=detail_ids)
        .select_related("detail_journee__agenda__medecin__id")
        .order_by("heure_debut")
    )
    slot_map = {}
    slot_times = set()
    slot_duration_minutes = 30
    for slot in slots:
        medecin_pk = slot.detail_journee.agenda.medecin_id.pk
        slot_map[(medecin_pk, slot.heure_debut)] = slot
        slot_times.add(slot.heure_debut)
        if slot.heure_debut and slot.heure_fin:
            duration = int(
                (
                    datetime.combine(date.min, slot.heure_fin)
                    - datetime.combine(date.min, slot.heure_debut)
                ).total_seconds()
                / 60
            )
            if duration > 0:
                slot_duration_minutes = min(slot_duration_minutes, duration)

    appointments = (
        Rdv.objects.filter(detail_journee_id__in=detail_ids)
        .exclude(statut="ANNULE")
        .select_related("patient", "detail_journee__agenda__medecin__id")
        .order_by("heure")
    )

    if slot_times:
        ordered_times = sorted(slot_times)
    else:
        start_time = time(8, 0)
        ordered_times = [(datetime.combine(date.min, start_time) + timedelta(minutes=30 * index)).time() for index in range(20)]

    events = {}
    occupied = {}
    status_styles = {
        "CONFIRME": "schedule-event schedule-gold",
        "PLANIFIE": "schedule-event schedule-gold",
        "ATTENTE": "schedule-event schedule-blue",
        "EN_ATTENT": "schedule-event schedule-blue",
        "URGENT": "schedule-event schedule-green",
    }
    doctor_colors = ["dot-gold", "dot-blue", "dot-green", "dot-ivory"]

    medecin_meta = {}
    for index, medecin in enumerate(medecins):
        medecin_meta[medecin["pk"]] = {
            "label": medecin["label"],
            "dot_class": doctor_colors[index % len(doctor_colors)],
        }

    for appointment in appointments:
        medecin_pk = appointment.detail_journee.agenda.medecin_id.pk
        start_time = appointment.heure or ordered_times[0]
        slot = slot_map.get((medecin_pk, start_time))
        if slot and slot.heure_fin and slot.heure_debut:
            duration_minutes = int(
                (
                    datetime.combine(date.min, slot.heure_fin)
                    - datetime.combine(date.min, slot.heure_debut)
                ).total_seconds()
                / 60
            )
        else:
            duration_minutes = 60
        rowspan = max(duration_minutes // max(slot_duration_minutes, 30), 1)
        patient_name = "-"
        if appointment.patient:
            patient_name = f"{appointment.patient.prenom} {appointment.patient.nom}".strip()

        events[(medecin_pk, start_time)] = {
            "patient": patient_name,
            "motif": appointment.motif or "Consultation",
            "rowspan": rowspan,
            "css_class": status_styles.get((appointment.statut or "").upper(), "schedule-event schedule-gold"),
        }
        start_index = ordered_times.index(start_time) if start_time in ordered_times else None
        if start_index is not None:
            for offset in range(1, rowspan):
                if start_index + offset < len(ordered_times):
                    occupied[(medecin_pk, ordered_times[start_index + offset])] = True

    grid_rows = []
    for current_time in ordered_times:
        row = {"time": current_time, "cells": []}
        for medecin in medecins:
            medecin_pk = medecin["pk"]
            if occupied.get((medecin_pk, current_time)):
                continue
            row["cells"].append(
                {
                    "medecin_pk": medecin_pk,
                    "event": events.get((medecin_pk, current_time)),
                }
            )
        grid_rows.append(row)

    return render(
        request,
        "appointments/agenda.html",
        {
            "selected_date": selected_date,
            "previous_date": selected_date - timedelta(days=1),
            "next_date": selected_date + timedelta(days=1),
            "is_today": selected_date == date.today(),
            "medecins": [
                {
                    "pk": medecin["pk"],
                    "label": medecin["label"],
                    "dot_class": medecin_meta.get(medecin["pk"], {}).get("dot_class", "dot-gold"),
                }
                for medecin in medecins
            ],
            "grid_rows": grid_rows,
        },
    )


@login_required
@role_required("secretary", "admin")
def waiting_list_view(request):
    waiting_entries = ListeAttente.objects.order_by("-date_creation", "-id")[:50]
    return render(request, "appointments/waiting_list.html", {"waiting_entries": waiting_entries})


@login_required
@role_required("secretary", "admin")
def waiting_list_create(request):
    if request.method == "POST":
        form = WaitingListForm(request.POST)
        if form.is_valid():
            item = ListeAttente.objects.create(
                nom=form.cleaned_data["nom"],
                date_creation=timezone.now(),
                date_modification=timezone.now(),
                cree_par=_actor_label(request),
                modifie_par=_actor_label(request),
            )
            messages.success(request, "Entrée ajoutée à la liste d'attente.")
            return redirect("secretary_waiting_list")
    else:
        form = WaitingListForm()

    return render(request, "appointments/waiting_form.html", {"form": form})


@login_required
@role_required("secretary", "admin")
def waiting_list_convert_view(request, pk):
    waiting_item = get_object_or_404(ListeAttente, pk=pk)
    return redirect(f"{reverse('appointment_create')}?waiting_id={waiting_item.pk}")


@login_required
@role_required("secretary", "admin")
def finance_list_view(request):
    invoices = Facture.objects.select_related("consultation").order_by("-date_facture", "-id")[:50]
    situations = SituationFinanciere.objects.select_related("dossier").order_by("-id")[:50]
    return render(
        request,
        "appointments/finance.html",
        {
            "invoices": invoices,
            "situations": situations,
        },
    )


@login_required
@role_required("secretary", "admin")
def finance_payment_view(request, pk):
    invoice = get_object_or_404(Facture, pk=pk)
    if request.method == "POST":
        form = PaymentUpdateForm(request.POST, instance=invoice)
        if form.is_valid():
            invoice = form.save(commit=False)
            invoice.date_modification = timezone.now()
            invoice.modifie_par = _actor_label(request)
            invoice.save()
            messages.success(request, "Paiement mis à jour.")
            return redirect("secretary_finance")
    else:
        form = PaymentUpdateForm(instance=invoice)

    return render(
        request,
        "appointments/finance_payment.html",
        {
            "form": form,
            "invoice": invoice,
        },
    )
