from django.urls import path

from .views import (
    agenda_view,
    appointment_create,
    appointment_delete,
    appointment_list,
    appointment_update,
    finance_list_view,
    finance_payment_view,
    waiting_list_convert_view,
    waiting_list_create,
    waiting_list_view,
)

urlpatterns = [
    path("", appointment_list, name="appointment_list"),
    path("add/", appointment_create, name="appointment_create"),
    path("<int:pk>/edit/", appointment_update, name="appointment_update"),
    path("<int:pk>/delete/", appointment_delete, name="appointment_delete"),
    path("agenda/", agenda_view, name="secretary_agenda"),
    path("waiting-list/", waiting_list_view, name="secretary_waiting_list"),
    path("waiting-list/add/", waiting_list_create, name="secretary_waiting_create"),
    path("waiting-list/<int:pk>/convert/", waiting_list_convert_view, name="secretary_waiting_convert"),
    path("finance/", finance_list_view, name="secretary_finance"),
    path("finance/<int:pk>/payment/", finance_payment_view, name="secretary_finance_payment"),
]
