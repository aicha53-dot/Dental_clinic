from datetime import date, timedelta

from django.contrib import messages
from django.db.models import Q, Sum
from django.shortcuts import get_object_or_404, redirect, render

from accounts.decorators import legacy_login_required, role_required
from legacy_app.models import (
    Acte,
    Antecedent,
    CabinetMedical,
    Charge,
    DossierMedical,
    Facture,
    ListeAttente,
    Logs,
    Medicament,
    Notification,
    Patient,
    Rdv,
    Revenu,
    Role,
    Secretaire,
    Statistique,
    Utilisateur,
    Consultation,
)

from .forms import (
    ActeForm,
    CabinetMedicalForm,
    LegacyRoleForm,
    LegacyUserForm,
    MedicamentForm,
    PasswordResetForm,
)
from .services import admin_role_counts, create_log, hash_legacy_password, save_legacy_user


def _sum_or_zero(queryset, field_name):
    value = queryset.aggregate(total=Sum(field_name)).get("total")
    return value or 0


def _get_admin_context():
    role_counts = admin_role_counts()
    return {
        "admin_role_counts": role_counts,
        "active_users_count": Utilisateur.objects.filter(actif=1).count(),
        "inactive_users_count": Utilisateur.objects.filter(actif=0).count(),
    }


@legacy_login_required
def home(request):
    role = request.session.get("legacy_role", "")
    today = date.today()

    patients_count = Patient.objects.count()
    records_count = DossierMedical.objects.count()
    recent_appointments = Rdv.objects.select_related("patient").order_by("-date_rdv", "-heure")[:5]

    if role == "admin":
        financial_balance = _sum_or_zero(Revenu.objects.all(), "montant") - _sum_or_zero(Charge.objects.all(), "montant")
        total_billed = _sum_or_zero(Facture.objects.all(), "total_facture")
        dashboard_title = "Dashboard Administrateur"
        stats_cards = [
            {"label": "Utilisateurs", "value": Utilisateur.objects.count()},
            {"label": "Médecins", "value": admin_role_counts()["doctor"]},
            {"label": "Secrétaires", "value": admin_role_counts()["secretary"]},
            {"label": "Patients", "value": patients_count},
            {"label": "Facturation", "value": total_billed},
            {"label": "Solde global", "value": financial_balance},
        ]
        context = {
            "dashboard_title": dashboard_title,
            "stats_cards": stats_cards,
            "recent_appointments": recent_appointments,
            "cabinet": CabinetMedical.objects.order_by("id").first(),
            "recent_logs": Logs.objects.select_related("utilisateur").order_by("-date_log", "-id")[:5],
            "recent_notifications": Notification.objects.select_related("utilisateur").order_by(
                "-date_notification", "-id"
            )[:5],
            "financial_summary": {
                "revenus": _sum_or_zero(Revenu.objects.all(), "montant"),
                "charges": _sum_or_zero(Charge.objects.all(), "montant"),
                "factures": total_billed,
                "reste": _sum_or_zero(Facture.objects.all(), "reste"),
            },
        }
        context.update(_get_admin_context())
        return render(request, "dashboard/home.html", context)

    if role == "doctor":
        dashboard_title = "Dashboard Médecin"
        medecin_id = request.session.get("legacy_user_id")
        doctor_consultations = Consultation.objects.filter(dossier__medecin_id=medecin_id) if medecin_id else Consultation.objects.none()
        stats_cards = [
            {"label": "Patients", "value": patients_count},
            {"label": "RDV du jour", "value": Rdv.objects.filter(date_rdv=today).count()},
            {"label": "Dossiers", "value": records_count},
            {"label": "Consultations", "value": doctor_consultations.count() or Consultation.objects.count()},
        ]
    elif role == "patient":
        dashboard_title = "Dashboard Patient"
        stats_cards = [
            {"label": "Mes rendez-vous", "value": 0},
            {"label": "Mes dossiers", "value": 0},
            {"label": "Mes consultations", "value": 0},
            {"label": "Notifications", "value": Notification.objects.filter(utilisateur_id=request.session.get("legacy_user_id")).count()},
        ]
        recent_appointments = Rdv.objects.none()
    else:
        dashboard_title = "Dashboard Secrétaire"
        tomorrow = today + timedelta(days=1)
        stats_cards = [
            {"label": "Patients", "value": patients_count},
            {"label": "RDV du jour", "value": Rdv.objects.filter(date_rdv=today).count()},
            {"label": "RDV du lendemain", "value": Rdv.objects.filter(date_rdv=tomorrow).count()},
            {"label": "Liste d’attente", "value": ListeAttente.objects.count()},
            {"label": "Factures", "value": Facture.objects.count()},
        ]

    context = {
        "dashboard_title": dashboard_title,
        "stats_cards": stats_cards,
        "recent_appointments": recent_appointments,
    }
    if role == "secretary":
        tomorrow = today + timedelta(days=1)
        context["secretary_summary"] = {
            "waiting_entries": ListeAttente.objects.order_by("-date_creation", "-id")[:5],
            "upcoming_appointments": Rdv.objects.select_related("patient").filter(
                date_rdv__in=[today, tomorrow]
            ).order_by("date_rdv", "heure")[:8],
            "invoices_count": Facture.objects.count(),
        }
    return render(request, "dashboard/home.html", context)


@legacy_login_required
@role_required("admin")
def admin_users_view(request):
    query = request.GET.get("q", "").strip()
    role_filter = request.GET.get("role", "").strip()
    status_filter = request.GET.get("status", "").strip()

    users = Utilisateur.objects.select_related("role").order_by("nom", "prenom")

    if query:
        users = users.filter(
            Q(nom__icontains=query)
            | Q(prenom__icontains=query)
            | Q(login__icontains=query)
            | Q(email__icontains=query)
            | Q(tel__icontains=query)
        )
    if role_filter:
        users = users.filter(role__libelle__iexact=role_filter)
    if status_filter == "active":
        users = users.filter(actif=1)
    elif status_filter == "inactive":
        users = users.filter(actif=0)

    context = {
        "users": users[:100],
        "query": query,
        "role_filter": role_filter,
        "status_filter": status_filter,
        "roles": Role.objects.all().order_by("libelle"),
    }
    context.update(_get_admin_context())
    return render(request, "dashboard/admin_users.html", context)


@legacy_login_required
@role_required("admin")
def admin_user_detail_view(request, pk):
    user = get_object_or_404(Utilisateur.objects.select_related("role"), pk=pk)
    user_logs = Logs.objects.filter(utilisateur=user).order_by("-date_log", "-id")[:20]
    user_notifications = Notification.objects.filter(utilisateur=user).order_by("-date_notification", "-id")[:20]
    password_form = PasswordResetForm()
    return render(
        request,
        "dashboard/admin_user_detail.html",
        {
            "managed_user": user,
            "user_logs": user_logs,
            "user_notifications": user_notifications,
            "password_form": password_form,
        },
    )


@legacy_login_required
@role_required("admin")
def admin_user_create_view(request):
    if request.method == "POST":
        form = LegacyUserForm(request.POST)
        if form.is_valid():
            user = save_legacy_user(form, request)
            create_log(request, "CREATE", "UTILISATEUR", f"Création de l'utilisateur {user.login}")
            messages.success(request, "Utilisateur créé avec succès.")
            return redirect("admin_user_detail", pk=user.pk)
    else:
        form = LegacyUserForm()

    return render(
        request,
        "dashboard/admin_user_form.html",
        {
            "form": form,
            "page_title": "Créer un utilisateur",
            "submit_label": "Créer l'utilisateur",
        },
    )


@legacy_login_required
@role_required("admin")
def admin_user_edit_view(request, pk):
    user = get_object_or_404(Utilisateur.objects.select_related("role"), pk=pk)

    if request.method == "POST":
        form = LegacyUserForm(request.POST, user_instance=user)
        if form.is_valid():
            save_legacy_user(form, request, user=user)
            create_log(request, "UPDATE", "UTILISATEUR", f"Mise à jour de l'utilisateur {user.login}")
            messages.success(request, "Utilisateur mis à jour avec succès.")
            return redirect("admin_user_detail", pk=user.pk)
    else:
        form = LegacyUserForm(user_instance=user)

    return render(
        request,
        "dashboard/admin_user_form.html",
        {
            "form": form,
            "managed_user": user,
            "page_title": "Modifier un utilisateur",
            "submit_label": "Enregistrer les modifications",
        },
    )


@legacy_login_required
@role_required("admin")
def admin_user_toggle_active_view(request, pk):
    user = get_object_or_404(Utilisateur, pk=pk)
    user.actif = 0 if user.actif == 1 else 1
    user.modifie_par = request.session.get("legacy_username")
    user.save()
    create_log(request, "TOGGLE", "UTILISATEUR", f"Changement du statut actif pour {user.login}")
    messages.success(request, "Le statut de l'utilisateur a été mis à jour.")
    return redirect("admin_user_detail", pk=user.pk)


@legacy_login_required
@role_required("admin")
def admin_user_reset_password_view(request, pk):
    user = get_object_or_404(Utilisateur, pk=pk)
    form = PasswordResetForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user.mot_de_passe = hash_legacy_password(form.cleaned_data["new_password"])
        user.modifie_par = request.session.get("legacy_username")
        user.save()
        create_log(request, "PASSWORD_RESET", "UTILISATEUR", f"Réinitialisation du mot de passe de {user.login}")
        messages.success(request, "Mot de passe réinitialisé avec succès.")
        return redirect("admin_user_detail", pk=user.pk)

    return render(
        request,
        "dashboard/admin_user_detail.html",
        {
            "managed_user": user,
            "user_logs": Logs.objects.filter(utilisateur=user).order_by("-date_log", "-id")[:20],
            "user_notifications": Notification.objects.filter(utilisateur=user).order_by("-date_notification", "-id")[:20],
            "password_form": form,
        },
    )


@legacy_login_required
@role_required("admin")
def admin_roles_view(request):
    roles = Role.objects.all().order_by("libelle")
    return render(request, "dashboard/admin_roles.html", {"roles": roles})


@legacy_login_required
@role_required("admin")
def admin_role_edit_view(request, pk):
    role = get_object_or_404(Role, pk=pk)
    if request.method == "POST":
        form = LegacyRoleForm(request.POST, instance=role)
        if form.is_valid():
            role = form.save(commit=False)
            role.modifie_par = request.session.get("legacy_username")
            role.save()
            create_log(request, "UPDATE", "ROLE", f"Mise à jour du rôle {role.libelle}")
            messages.success(request, "Rôle mis à jour avec succès.")
            return redirect("admin_roles")
    else:
        form = LegacyRoleForm(instance=role)

    return render(
        request,
        "dashboard/admin_role_form.html",
        {
            "form": form,
            "role_obj": role,
        },
    )


@legacy_login_required
@role_required("admin")
def admin_referentials_view(request):
    query = request.GET.get("q", "").strip()
    actes = Acte.objects.all().order_by("libelle")
    medicaments = Medicament.objects.all().order_by("nom")
    antecedents = Antecedent.objects.select_related("patient").order_by("nom")

    if query:
        actes = actes.filter(Q(libelle__icontains=query) | Q(categorie__icontains=query))
        medicaments = medicaments.filter(Q(nom__icontains=query) | Q(laboratoire__icontains=query))
        antecedents = antecedents.filter(Q(nom__icontains=query) | Q(categorie__icontains=query))

    context = {
        "actes": actes[:50],
        "medicaments": medicaments[:50],
        "antecedents": antecedents[:50],
        "query": query,
    }
    return render(request, "dashboard/admin_referentials.html", context)


@legacy_login_required
@role_required("admin")
def admin_acte_create_view(request):
    if request.method == "POST":
        form = ActeForm(request.POST)
        if form.is_valid():
            acte = form.save(commit=False)
            acte.cree_par = request.session.get("legacy_username")
            acte.modifie_par = request.session.get("legacy_username")
            acte.save()
            create_log(request, "CREATE", "ACTE", f"Création de l'acte {acte.libelle}")
            messages.success(request, "Acte créé avec succès.")
            return redirect("admin_referentials")
    else:
        form = ActeForm()
    return render(request, "dashboard/admin_referential_form.html", {"form": form, "kind_label": "un acte"})


@legacy_login_required
@role_required("admin")
def admin_acte_edit_view(request, pk):
    acte = get_object_or_404(Acte, pk=pk)
    if request.method == "POST":
        form = ActeForm(request.POST, instance=acte)
        if form.is_valid():
            acte = form.save(commit=False)
            acte.modifie_par = request.session.get("legacy_username")
            acte.save()
            create_log(request, "UPDATE", "ACTE", f"Mise à jour de l'acte {acte.libelle}")
            messages.success(request, "Acte mis à jour avec succès.")
            return redirect("admin_referentials")
    else:
        form = ActeForm(instance=acte)
    return render(
        request,
        "dashboard/admin_referential_form.html",
        {"form": form, "kind_label": "un acte", "object_name": acte.libelle},
    )


@legacy_login_required
@role_required("admin")
def admin_medicament_create_view(request):
    if request.method == "POST":
        form = MedicamentForm(request.POST)
        if form.is_valid():
            medicament = form.save(commit=False)
            medicament.cree_par = request.session.get("legacy_username")
            medicament.modifie_par = request.session.get("legacy_username")
            medicament.save()
            create_log(request, "CREATE", "MEDICAMENT", f"Création du médicament {medicament.nom}")
            messages.success(request, "Médicament créé avec succès.")
            return redirect("admin_referentials")
    else:
        form = MedicamentForm()
    return render(
        request,
        "dashboard/admin_referential_form.html",
        {"form": form, "kind_label": "un médicament"},
    )


@legacy_login_required
@role_required("admin")
def admin_medicament_edit_view(request, pk):
    medicament = get_object_or_404(Medicament, pk=pk)
    if request.method == "POST":
        form = MedicamentForm(request.POST, instance=medicament)
        if form.is_valid():
            medicament = form.save(commit=False)
            medicament.modifie_par = request.session.get("legacy_username")
            medicament.save()
            create_log(request, "UPDATE", "MEDICAMENT", f"Mise à jour du médicament {medicament.nom}")
            messages.success(request, "Médicament mis à jour avec succès.")
            return redirect("admin_referentials")
    else:
        form = MedicamentForm(instance=medicament)
    return render(
        request,
        "dashboard/admin_referential_form.html",
        {"form": form, "kind_label": "un médicament", "object_name": medicament.nom},
    )


@legacy_login_required
@role_required("admin")
def admin_cabinet_view(request):
    cabinet = CabinetMedical.objects.order_by("id").first()
    if cabinet is None:
        cabinet = CabinetMedical()

    if request.method == "POST":
        form = CabinetMedicalForm(request.POST, instance=cabinet)
        if form.is_valid():
            cabinet = form.save(commit=False)
            if not cabinet.cree_par:
                cabinet.cree_par = request.session.get("legacy_username")
            cabinet.modifie_par = request.session.get("legacy_username")
            cabinet.save()
            create_log(request, "UPDATE", "CABINET", f"Mise à jour du cabinet {cabinet.nom}")
            messages.success(request, "Informations du cabinet enregistrées.")
            return redirect("admin_cabinet")
    else:
        form = CabinetMedicalForm(instance=cabinet)

    return render(request, "dashboard/admin_cabinet.html", {"form": form, "cabinet": cabinet})


@legacy_login_required
@role_required("admin")
def admin_supervision_view(request):
    recent_logs = Logs.objects.select_related("utilisateur").order_by("-date_log", "-id")[:30]
    recent_notifications = Notification.objects.select_related("utilisateur").order_by("-date_notification", "-id")[:20]
    statistiques = Statistique.objects.order_by("-date_calcul", "-id")[:20]
    recent_users = Utilisateur.objects.select_related("role").order_by("-last_login", "-date_modification")[:10]

    context = {
        "recent_logs": recent_logs,
        "recent_notifications": recent_notifications,
        "statistiques": statistiques,
        "recent_users": recent_users,
        "finance": {
            "revenus": _sum_or_zero(Revenu.objects.all(), "montant"),
            "charges": _sum_or_zero(Charge.objects.all(), "montant"),
            "factures": _sum_or_zero(Facture.objects.all(), "total_facture"),
            "restes": _sum_or_zero(Facture.objects.all(), "reste"),
        },
    }
    context.update(_get_admin_context())
    return render(request, "dashboard/admin_supervision.html", context)


@legacy_login_required
def notifications_view(request):
    role = (request.session.get("legacy_role") or "").lower()
    user_id = request.session.get("legacy_user_id")

    notifications = Notification.objects.select_related("utilisateur").order_by("-date_notification", "-id")
    if role != "admin" and user_id:
        notifications = notifications.filter(utilisateur_id=user_id)

    return render(
        request,
        "dashboard/notifications.html",
        {
            "notifications": notifications[:50],
        },
    )
