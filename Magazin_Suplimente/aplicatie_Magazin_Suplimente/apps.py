from django.apps import AppConfig


class AplicatieMagazinSuplimenteConfig(AppConfig):
    name = 'aplicatie_Magazin_Suplimente'

    def ready(self):
        from . import signals
        return super().ready()