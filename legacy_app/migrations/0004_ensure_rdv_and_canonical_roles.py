from django.db import migrations, models


CANONICAL_ROLE_VARIANTS = {
    "ADMIN": ["admin", "administrateur"],
    "SECRETAIRE": ["secretary", "secretaire", "secrétaire"],
    "MEDECIN": ["doctor", "medecin", "médecin"],
    "PATIENT": ["patient"],
}


def ensure_rdv_table_and_roles(apps, schema_editor):
    existing_tables = {name.lower() for name in schema_editor.connection.introspection.table_names()}

    if "rdv" not in existing_tables:
        Patient = apps.get_model("legacy_app", "Patient")
        DetailJournee = apps.get_model("legacy_app", "DetailJournee")
        ListeAttente = apps.get_model("legacy_app", "ListeAttente")

        class TempRdv(models.Model):
            id = models.BigAutoField(primary_key=True)
            patient = models.ForeignKey(Patient, models.DO_NOTHING, blank=True, null=True)
            detail_journee = models.ForeignKey(DetailJournee, models.DO_NOTHING, blank=True, null=True)
            liste_attente = models.ForeignKey(ListeAttente, models.DO_NOTHING, blank=True, null=True)
            date_rdv = models.DateField()
            heure = models.TimeField(blank=True, null=True)
            motif = models.CharField(max_length=255, blank=True, null=True)
            statut = models.CharField(max_length=8, blank=True, null=True)
            note_medecin = models.TextField(blank=True, null=True)
            date_creation = models.DateTimeField(blank=True, null=True)
            date_modification = models.DateTimeField(blank=True, null=True)
            cree_par = models.CharField(max_length=100, blank=True, null=True)
            modifie_par = models.CharField(max_length=100, blank=True, null=True)

            class Meta:
                app_label = "legacy_app"
                db_table = "rdv"

        schema_editor.create_model(TempRdv)

    Role = apps.get_model("legacy_app", "Role")
    for canonical, variants in CANONICAL_ROLE_VARIANTS.items():
        matched = Role.objects.filter(libelle__iexact=canonical)
        for variant in variants:
            matched = matched | Role.objects.filter(libelle__iexact=variant)

        if matched.exists():
            matched.update(libelle=canonical)
        else:
            Role.objects.create(libelle=canonical, privileges="")


def reverse_noop(apps, schema_editor):
    pass


class Migration(migrations.Migration):
    dependencies = [
        ("legacy_app", "0003_create_complete_legacy_schema"),
    ]

    operations = [
        migrations.RunPython(ensure_rdv_table_and_roles, reverse_noop),
    ]
