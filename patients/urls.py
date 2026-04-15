from django.urls import path
from .views import patient_list, patient_create, patient_update, patient_detail, patient_delete

urlpatterns = [
    path("", patient_list, name="patient_list"),
    path("add/", patient_create, name="patient_create"),
    path("<int:pk>/", patient_detail, name="patient_detail"),
    path("<int:pk>/edit/", patient_update, name="patient_update"),
    path("<int:pk>/delete/", patient_delete, name="patient_delete"),
]