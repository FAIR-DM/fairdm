from django.urls import include, path
from sediments.views import HomeView

urlpatterns = [
    path("", HomeView.as_view(), name="home"),
    path("", include("fairdm.conf.urls")),
]
