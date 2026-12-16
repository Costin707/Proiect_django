import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Magazin_Suplimente.settings')
django.setup()


def task1():
    print("Buna ziua!")