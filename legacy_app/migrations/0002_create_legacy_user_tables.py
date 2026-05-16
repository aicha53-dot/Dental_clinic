from django.db import migrations, models


def create_legacy_role_and_user_tables(apps, schema_editor):
    existing_tables = {name.lower() for name in schema_editor.connection.introspection.table_names()}

    class TempRole(models.Model):
        id = models.BigAutoField(primary_key=True)
        libelle = models.CharField(max_length=10)
        privileges = models.CharField(max_length=255, blank=True, null=True)
        date_creation = models.DateTimeField(blank=True, null=True)
        date_modification = models.DateTimeField(blank=True, null=True)
        cree_par = models.CharField(max_length=100, blank=True, null=True)
        modifie_par = models.CharField(max_length=100, blank=True, null=True)

        class Meta:
            managed = True
            db_table = "role"

    class TempUtilisateur(models.Model):
        id = models.BigAutoField(primary_key=True)
        nom = models.CharField(max_length=100)
        prenom = models.CharField(max_length=100)
        email = models.CharField(max_length=150, unique=True)
        adresse = models.CharField(max_length=255, blank=True, null=True)
        cin = models.CharField(max_length=32, blank=True, null=True, unique=True)
        tel = models.CharField(max_length=40, blank=True, null=True)
        sexe = models.CharField(max_length=5, blank=True, null=True)
        login = models.CharField(max_length=64, unique=True)
        mot_de_passe = models.CharField(max_length=255)
        date_naissance = models.DateField(blank=True, null=True)
        last_login = models.DateTimeField(blank=True, null=True)
        actif = models.IntegerField()
        date_creation = models.DateTimeField(blank=True, null=True)
        date_modification = models.DateTimeField(blank=True, null=True)
        cree_par = models.CharField(max_length=100, blank=True, null=True)
        modifie_par = models.CharField(max_length=100, blank=True, null=True)
        role = models.ForeignKey(TempRole, models.DO_NOTHING, blank=True, null=True)

        class Meta:
            managed = True
            db_table = "utilisateur"

    if "role" not in existing_tables:
        schema_editor.create_model(TempRole)

    if "utilisateur" not in existing_tables:
        schema_editor.create_model(TempUtilisateur)

    # Seed default roles for registration and dashboard logic
    Role = apps.get_model("legacy_app", "Role")
    default_roles = ["admin", "secretary", "doctor", "patient"]
    for role_value in default_roles:
        Role.objects.get_or_create(libelle__iexact=role_value, defaults={
            "libelle": role_value,
            "privileges": "",
        })


def delete_legacy_role_and_user_tables(apps, schema_editor):
    schema_editor.execute("DROP TABLE IF EXISTS utilisateur")
    schema_editor.execute("DROP TABLE IF EXISTS role")


class Migration(migrations.Migration):

    dependencies = [
        ("legacy_app", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(create_legacy_role_and_user_tables, delete_legacy_role_and_user_tables),
    ]
