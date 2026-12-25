from django.apps import AppConfig
from django.db.models.signals import post_migrate


class CoresConfig(AppConfig):
    name = "cores"

    def ready(self):
        from .roles import install_core_librarian_role

        post_migrate.connect(
            install_core_librarian_role,
            dispatch_uid="cores.install_core_librarian_role",
        )
