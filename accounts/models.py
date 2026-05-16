from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    ROLE_CHOICES = [
        ("admin", "Admin"),
        ("doctor", "Médecin"),
        ("secretary", "Secrétaire"),
        ("patient", "Patient"),
    ]

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="secretary")

    def is_admin(self):
        return self.role == "admin"

    def is_doctor(self):
        return self.role == "doctor"

    def is_secretary(self):
        return self.role == "secretary"