from django.contrib import admin
from .models import Categorie, Brand, Ambalaj, Ingredient, Produs, TabelNutritional

admin.site.register(Categorie)
admin.site.register(Brand)
admin.site.register(Ambalaj)
admin.site.register(Ingredient)
admin.site.register(Produs)
admin.site.register(TabelNutritional)