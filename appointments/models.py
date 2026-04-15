from django.db import models
from patients.models import Patient

class Appointment(models.Model):
    STATUS_CHOICES = [
        ("scheduled", "Planifié"),
        ("done", "Terminé"),
        ("cancelled", "Annulé"),
    ]

    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name="appointments")
    date = models.DateField(verbose_name="Date")
    time = models.TimeField(verbose_name="Heure")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="scheduled", verbose_name="Statut")
    reason = models.CharField(max_length=255, blank=True, verbose_name="Motif")
    notes = models.TextField(blank=True, verbose_name="Notes")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date", "-time"]

    def __str__(self):
        return f"{self.patient} - {self.date} {self.time}"