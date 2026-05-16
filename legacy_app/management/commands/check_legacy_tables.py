from django.core.management.base import BaseCommand, CommandError
from django.db import connection

from legacy_app.models import (
    Acte,
    AgendaMensuel,
    Antecedent,
    CabinetMedical,
    Certificat,
    Charge,
    Consultation,
    DetailJournee,
    DocumentMedical,
    DossierMedical,
    Facture,
    InterventionMedecin,
    ListeAttente,
    Logs,
    Medecin,
    Medicament,
    Notification,
    Ordonnance,
    Patient,
    PlageHoraire,
    Prescription,
    Rdv,
    Revenu,
    Role,
    Secretaire,
    SituationFinanciere,
    Staff,
    Statistique,
    Utilisateur,
)


LEGACY_MODELS = [
    Role,
    Utilisateur,
    Patient,
    CabinetMedical,
    Staff,
    Medecin,
    Secretaire,
    AgendaMensuel,
    DetailJournee,
    PlageHoraire,
    Rdv,
    ListeAttente,
    DossierMedical,
    Consultation,
    Antecedent,
    Acte,
    InterventionMedecin,
    Medicament,
    Ordonnance,
    Prescription,
    Certificat,
    DocumentMedical,
    Facture,
    SituationFinanciere,
    Charge,
    Revenu,
    Logs,
    Notification,
    Statistique,
]


class Command(BaseCommand):
    help = "Check that every legacy table expected by the application exists."

    def handle(self, *args, **options):
        existing = {name.lower() for name in connection.introspection.table_names()}
        missing = []
        missing_columns = []

        for model in LEGACY_MODELS:
            table_name = model._meta.db_table
            if table_name.lower() in existing:
                self.stdout.write(self.style.SUCCESS(f"OK      {table_name}"))
            else:
                missing.append(table_name)
                self.stdout.write(self.style.ERROR(f"MISSING {table_name}"))
                continue

            existing_columns = {
                column.name.lower()
                for column in connection.introspection.get_table_description(connection.cursor(), table_name)
            }
            for field in model._meta.fields:
                if field.column.lower() not in existing_columns:
                    missing_columns.append(f"{table_name}.{field.column}")
                    self.stdout.write(self.style.ERROR(f"MISSING {table_name}.{field.column}"))

        if missing:
            raise CommandError(f"Missing legacy tables: {', '.join(missing)}")
        if missing_columns:
            raise CommandError(f"Missing legacy columns: {', '.join(missing_columns)}")

        self.stdout.write(self.style.SUCCESS("All expected legacy tables and columns exist."))
