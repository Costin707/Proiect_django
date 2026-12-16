from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from .models import Produs


@receiver(post_save, sender=Produs, dispatch_uid="log_salvare_produs")
def notifica_salvare_produs(sender, instance, created, **kwargs):
    if kwargs.get('raw'):
        return

    if created:
        print(f"[SEMNAL POST_SAVE] Produs NOU adăugat: '{instance.nume}' (ID: {instance.id}).")
    else:
        print(f"[SEMNAL POST_SAVE] Produs ACTUALIZAT: '{instance.nume}' (ID: {instance.id}).")


@receiver(post_delete, sender=Produs, dispatch_uid="log_stergere_produs")
def notifica_stergere_produs(sender, instance, **kwargs):
    print(f"[SEMNAL POST_DELETE] Produsul '{instance.nume}' a fost șters din baza de date.")