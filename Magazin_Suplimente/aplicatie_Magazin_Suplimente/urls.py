from django.urls import path
from . import views
from django.urls import path, re_path

urlpatterns = [
    path('', views.index, name="index"),
    path('info', views.info, name="info"),
    path('log', views.log, name="log"),
    path('istoric', views.istoric, name="istoric"),
    path('despre', views.despre, name="despre"),
    path('produse', views.in_lucru, name="produse"),
    path('contact', views.in_lucru, name="contact"),
    path('cos_virtual', views.in_lucru, name="cos_virtual"),
    path('ghid_suplimente', views.in_lucru, name="ghid_suplimente"),
    path('promotii', views.in_lucru, name="promotii"),
    re_path(r'^accesare(?P<id_accesare>\d+)$', views.detalii_accesare, name="detalii_accesare"),
    path('exemplu_template', views.exemplu_template, name='exemplu_template'),
    path('exemplu_template2', views.exemplu_template2, name='exemplu_template2'),
    path('ambalaje', views.afis_ambalaje, name='ambalaje'),
    path('pdf_generare', views.pdf_generare, name='pdf_generare'),
    
]