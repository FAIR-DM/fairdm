from django.urls import path

from .my_loans import MyLoans

urlpatterns = [
    path("loans/", MyLoans.as_view(), name="my-loans"),
]
