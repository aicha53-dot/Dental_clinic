from django.db import migrations


LEGACY_FK_COLUMNS = [
    ("agenda_mensuel", "medecin_id"),
    ("antecedent", "patient_id"),
    ("certificat", "dossier_id"),
    ("charge", "cabinet_id"),
    ("consultation", "dossier_id"),
    ("detail_journee", "agenda_id"),
    ("document_medical", "consultation_id"),
    ("document_medical", "dossier_id"),
    ("dossier_medical", "medecin_id"),
    ("dossier_medical", "patient_id"),
    ("facture", "consultation_id"),
    ("intervention_medecin", "acte_id"),
    ("intervention_medecin", "consultation_id"),
    ("logs", "utilisateur_id"),
    ("notification", "utilisateur_id"),
    ("ordonnance", "consultation_id"),
    ("ordonnance", "dossier_id"),
    ("plage_horaire", "detail_journee_id"),
    ("prescription", "medicament_id"),
    ("prescription", "ordonnance_id"),
    ("revenu", "cabinet_id"),
    ("situation_financiere", "dossier_id"),
    ("situation_financiere", "medecin_id"),
    ("staff", "cabinet_id"),
    ("statistique", "cabinet_id"),
]


def ensure_fk_columns(apps, schema_editor):
    connection = schema_editor.connection

    for table_name, column_name in LEGACY_FK_COLUMNS:
        existing_columns = {
            column.name.lower()
            for column in connection.introspection.get_table_description(connection.cursor(), table_name)
        }
        if column_name.lower() in existing_columns:
            continue

        schema_editor.execute(
            "ALTER TABLE %s ADD COLUMN %s bigint NULL"
            % (schema_editor.quote_name(table_name), schema_editor.quote_name(column_name))
        )


def reverse_noop(apps, schema_editor):
    pass


class Migration(migrations.Migration):
    dependencies = [
        ("legacy_app", "0005_consolidate_legacy_roles"),
    ]

    operations = [
        migrations.RunPython(ensure_fk_columns, reverse_noop),
    ]
