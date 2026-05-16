from datetime import datetime

from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from legacy_app.models import (
    CabinetMedical,
    Logs,
    Medecin,
    Role,
    Secretaire,
    Staff,
    Utilisateur,
)

try:
    import bcrypt
except ImportError:
    bcrypt = None


def now_or_current():
    return timezone.now() if timezone.is_aware(timezone.now()) else datetime.now()


def hash_legacy_password(raw_password: str) -> str:
    if not raw_password:
        return ""
    if bcrypt is None:
        return raw_password
    return bcrypt.hashpw(raw_password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def get_actor_label(request):
    return request.session.get("legacy_username") or request.session.get("legacy_full_name") or "SYSTEM"


def get_default_cabinet():
    return CabinetMedical.objects.order_by("id").first()


def create_log(request, action, entity, description, user=None):
    actor_id = request.session.get("legacy_user_id")
    actor = Utilisateur.objects.filter(pk=actor_id).first()
    Logs.objects.create(
        utilisateur=actor,
        date_log=now_or_current(),
        entite_attribue=entity,
        action=action,
        description=description,
        date_creation=now_or_current(),
        date_modification=now_or_current(),
        cree_par=get_actor_label(request),
        modifie_par=get_actor_label(request),
    )


def sync_staff_role(user, role, cleaned_data, actor_label):
    role_name = (role.libelle or "").upper()
    if role_name == "DOCTOR":
        role_name = "MEDECIN"
    elif role_name == "SECRETARY":
        role_name = "SECRETAIRE"

    if role_name not in {"MEDECIN", "SECRETAIRE"}:
        return

    staff, _ = Staff.objects.get_or_create(
        id=user,
        defaults={
            "cabinet": get_default_cabinet(),
            "date_creation": now_or_current(),
            "date_modification": now_or_current(),
            "cree_par": actor_label,
            "modifie_par": actor_label,
        },
    )

    if role_name == "MEDECIN":
        Medecin.objects.get_or_create(
            id=staff,
            defaults={
                "specialite": cleaned_data.get("specialite") or "",
                "date_creation": now_or_current(),
                "date_modification": now_or_current(),
                "cree_par": actor_label,
                "modifie_par": actor_label,
            },
        )
    elif role_name == "SECRETAIRE":
        Secretaire.objects.get_or_create(
            id=staff,
            defaults={
                "num_cnss": cleaned_data.get("num_cnss") or "",
                "commission": cleaned_data.get("commission") or 0,
                "date_creation": now_or_current(),
                "date_modification": now_or_current(),
                "cree_par": actor_label,
                "modifie_par": actor_label,
            },
        )


@transaction.atomic
def save_legacy_user(form, request, user=None):
    data = form.cleaned_data
    actor_label = get_actor_label(request)
    timestamp = now_or_current()
    is_create = user is None

    if is_create:
        user = Utilisateur(
            date_creation=timestamp,
            cree_par=actor_label,
        )

    user.nom = data["nom"]
    user.prenom = data["prenom"]
    user.email = data["email"]
    user.login = data["login"]
    user.role = data["role"]
    user.actif = 1 if data.get("actif") else 0
    user.tel = data.get("tel") or None
    user.adresse = data.get("adresse") or None
    user.cin = data.get("cin") or None
    user.sexe = data.get("sexe") or None
    user.date_naissance = data.get("date_naissance") or None
    user.date_modification = timestamp
    user.modifie_par = actor_label

    if is_create:
        user.last_login = None

    password = data.get("password")
    if password:
        user.mot_de_passe = hash_legacy_password(password)

    user.save()
    sync_staff_role(user, user.role, data, actor_label)
    return user


def admin_role_counts():
    return {
        "admin": Utilisateur.objects.filter(role__libelle__iexact="ADMIN").count(),
        "doctor": Utilisateur.objects.filter(
            Q(role__libelle__iexact="MEDECIN") | Q(role__libelle__iexact="DOCTOR")
        ).count(),
        "secretary": Utilisateur.objects.filter(
            Q(role__libelle__iexact="SECRETAIRE") | Q(role__libelle__iexact="SECRETARY")
        ).count(),
    }
