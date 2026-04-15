from django.db import models
from patients.models import Patient

class MedicalRecord(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name="records")
    diagnosis = models.TextField(blank=True, verbose_name="Diagnostic")
    treatment = models.TextField(blank=True, verbose_name="Traitement")
    prescription = models.TextField(blank=True, verbose_name="Prescription")
    notes = models.TextField(blank=True, verbose_name="Notes")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Dossier - {self.patient}"