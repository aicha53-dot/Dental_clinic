from django.shortcuts import render, redirect
from django.contrib import messages

from legacy_app.models import Utilisateur, Role
from dashboard.services import hash_legacy_password, now_or_current, sync_staff_role
from accounts.forms import RegisterForm
from accounts.models import User as DjangoUser

try:
    import bcrypt
except ImportError:
    bcrypt = None


LEGACY_ROLE_LABELS = {
    "admin": "ADMIN",
    "secretary": "SECRETAIRE",
    "doctor": "MEDECIN",
    "patient": "PATIENT",
}


def normalize_role(role_label: str) -> str:
    value = (role_label or "").strip().lower()

    if value in ["admin", "administrateur"]:
        return "admin"
    if value in ["medecin", "médecin", "doctor"]:
        return "doctor"
    if value in ["secretaire", "secrétaire", "secretary"]:
        return "secretary"
    if value in ["patient"]:
        return "patient"
    return value


def verify_password(raw_password: str, stored_password: str) -> bool:
    if not stored_password:
        return False

    # Hash bcrypt du projet Java
    if stored_password.startswith("$2a$") or stored_password.startswith("$2b$") or stored_password.startswith("$2y$"):
        if bcrypt is None:
            return False
        return bcrypt.checkpw(raw_password.encode("utf-8"), stored_password.encode("utf-8"))

    # Fallback si mot de passe stocké en clair
    return raw_password == stored_password


def login_view(request):
    if request.session.get("legacy_user_id"):
        return redirect("dashboard_home")

    error = None

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "").strip()

        user = (
            Utilisateur.objects
            .select_related("role")
            .filter(login=username, actif=1)
            .first()
        )

        if user and verify_password(password, user.mot_de_passe):
            role_label = user.role.libelle if user.role else ""
            role_normalized = normalize_role(role_label)

            request.session["legacy_user_id"] = user.id
            request.session["legacy_username"] = user.login
            request.session["legacy_full_name"] = f"{user.prenom} {user.nom}".strip()
            request.session["legacy_role"] = role_normalized
            request.session["legacy_role_label"] = role_label or role_normalized

            return redirect("dashboard_home")

        error = "Identifiants invalides"

    return render(request, "accounts/login.html", {"error": error})


def logout_view(request):
    request.session.flush()
    return redirect("login")


def register_view(request):
    if request.session.get("legacy_user_id"):
        return redirect("dashboard_home")

    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        username = form.cleaned_data["username"].strip()
        email = form.cleaned_data["email"].strip().lower()
        password = form.cleaned_data["password"]
        first_name = form.cleaned_data.get("first_name", "").strip()
        last_name = form.cleaned_data.get("last_name", "").strip()
        role_key = form.cleaned_data.get("role", "patient").strip().lower()
        role_label = LEGACY_ROLE_LABELS.get(role_key, "PATIENT")

        # Check existing legacy user
        existing = Utilisateur.objects.filter(login=username)
        if existing.exists():
            form.add_error("username", "Ce login est déjà utilisé.")
        else:
            timestamp = now_or_current()
            legacy_role = Role.objects.filter(libelle=role_label).first()
            if legacy_role is None:
                legacy_role = Role.objects.filter(libelle__iexact=role_label).first()
            if legacy_role is None:
                legacy_role = Role.objects.create(
                    libelle=role_label,
                    privileges="",
                    date_creation=timestamp,
                    date_modification=timestamp,
                    cree_par=username,
                    modifie_par=username,
                )

            # Create legacy user record
            legacy_user = Utilisateur(
                nom=last_name or username,
                prenom=first_name or "",
                email=email,
                login=username,
                mot_de_passe=hash_legacy_password(password),
                actif=1,
                date_creation=timestamp,
                date_modification=timestamp,
                cree_par=username,
                modifie_par=username,
                role=legacy_role,
            )
            legacy_user.save()
            sync_staff_role(legacy_user, legacy_role, {}, username)

            # Also create a Django auth user for admin management (non-superuser)
            if not DjangoUser.objects.filter(username=username).exists():
                DjangoUser.objects.create_user(
                    username=username,
                    email=email,
                    password=password,
                    first_name=first_name,
                    last_name=last_name,
                    role=role_key,
                )

            # Log the user in using legacy session keys
            request.session["legacy_user_id"] = legacy_user.id
            request.session["legacy_username"] = legacy_user.login
            request.session["legacy_full_name"] = f"{legacy_user.prenom} {legacy_user.nom}".strip()
            request.session["legacy_role"] = normalize_role(legacy_role.libelle)
            request.session["legacy_role_label"] = legacy_role.libelle

            messages.success(request, "Compte créé et connecté.")
            return redirect("dashboard_home")

    return render(request, "accounts/register.html", {"form": form})
