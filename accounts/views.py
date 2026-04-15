from django.shortcuts import render, redirect
from legacy_app.models import Utilisateur

try:
    import bcrypt
except ImportError:
    bcrypt = None


def normalize_role(role_label: str) -> str:
    value = (role_label or "").strip().lower()

    if value in ["admin", "administrateur"]:
        return "admin"
    if value in ["medecin", "médecin", "doctor"]:
        return "doctor"
    if value in ["secretaire", "secrétaire", "secretary"]:
        return "secretary"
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