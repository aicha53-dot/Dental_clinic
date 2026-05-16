from django.db import migrations


LEGACY_MODEL_ORDER = [
    "Role",
    "CabinetMedical",
    "Acte",
    "ListeAttente",
    "Medicament",
    "Patient",
    "Utilisateur",
    "Staff",
    "Medecin",
    "Secretaire",
    "AgendaMensuel",
    "DetailJournee",
    "PlageHoraire",
    "DossierMedical",
    "Consultation",
    "Charge",
    "Revenu",
    "Statistique",
    "Facture",
    "Logs",
    "Notification",
    "Antecedent",
    "Ordonnance",
    "Prescription",
    "InterventionMedecin",
    "DocumentMedical",
    "Certificat",
    "SituationFinanciere",
]


DEFAULT_ROLES = {
    "ADMIN": "Administration complete du cabinet",
    "SECRETAIRE": "Accueil, patients, rendez-vous et facturation",
    "MEDECIN": "Dossiers medicaux, consultations et prescriptions",
    "PATIENT": "Acces patient",
}


def create_missing_legacy_tables(apps, schema_editor):
    existing_tables = {name.lower() for name in schema_editor.connection.introspection.table_names()}

    for model_name in LEGACY_MODEL_ORDER:
        model = apps.get_model("legacy_app", model_name)
        table_name = model._meta.db_table
        if table_name.lower() not in existing_tables:
            schema_editor.create_model(model)
            existing_tables.add(table_name.lower())

    Role = apps.get_model("legacy_app", "Role")
    for libelle, privileges in DEFAULT_ROLES.items():
        if not Role.objects.filter(libelle__iexact=libelle).exists():
            Role.objects.create(libelle=libelle, privileges=privileges)


def reverse_noop(apps, schema_editor):
    # Existing deployments may contain real legacy data. Do not drop legacy tables on rollback.
    pass


class Migration(migrations.Migration):
    dependencies = [
        ("legacy_app", "0002_create_legacy_user_tables"),
    ]

    operations = [
        migrations.RunPython(create_missing_legacy_tables, reverse_noop),
    ]
