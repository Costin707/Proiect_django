from django.shortcuts import render
from django.http import HttpResponse
from datetime import datetime

# Create your views here.
ZILE_SAPTAMANA = {
    0: "Luni", 1: "Marți", 2: "Miercuri", 3: "Joi",
    4: "Vineri", 5: "Sâmbătă", 6: "Duminică"
}

LUNI_AN = {
    1: "Ianuarie", 2: "Februarie", 3: "Martie", 4: "Aprilie",
    5: "Mai", 6: "Iunie", 7: "Iulie", 8: "August",
    9: "Septembrie", 10: "Octombrie", 11: "Noiembrie", 12: "Decembrie"
}

lista_accesari=[]
class Accesare:
    contor = 1
    
    def __init__(self, ip_client, parametri={}, url=""):
        self.id = Accesare.contor
        Accesare.contor += 1
        
        self.ip_client = ip_client
        self.url = url
        self.parametri = parametri
        self.data = datetime.now() 
    
    def lista_parametri(self):
        rezultat = []
        for cheie, valoare in self.parametri.items():
            rezultat.append((cheie, valoare))
        return rezultat

    def string_url(self):
        return self.url

    def pagina(self):
    #taiem ce este dupa ?        
        if "?" in self.url:
            return self.url.split("?")[0]
        return self.url
        
    
    def calculeaza_data(self, format="%A, %d %B %Y"):
        zi_sapt = ZILE_SAPTAMANA[self.data.weekday()]
        nume_luna = LUNI_AN[self.data.month]
        
        format_ro = format.replace("%A", zi_sapt).replace("%B", nume_luna)
        return self.data.strftime(format_ro)
    
    def __str__(self):
        return (
            f"id: {self.id}\n"
            f"ip_client: {self.ip_client}\n"
            f"pagina: {self.pagina()}\n"
            f"string_url: {self.string_url()}\n"
            f"data: {self.calculeaza_data()}\n"
            f"lista_parametri: {self.lista_parametri()}\n"
            f"----------------------------------------"
        )
        
def detalii_accesare(request, id_accesare):
    acc = Accesare(
        ip_client=getattr(request, 'ip', '127.0.0.1'),
        url=request.get_full_path(),
        parametri=dict(request.GET.lists())
    )
    lista_accesari.append(acc)
    print(acc)

    id_cautat = int(id_accesare)
    accesare_gasita = next((item for item in lista_accesari if item.id == id_cautat), None)

    return render(request, "aplicatie_Magazin_Suplimente/detalii_accesare.html", {
        "id_cautat": id_cautat,
        "accesare_gasita": accesare_gasita,
    })
    
def index(request):
    acc = Accesare(
        ip_client=getattr(request, 'ip', '127.0.0.1'),
        url=request.get_full_path(),
        parametri=dict(request.GET.lists())
    )
    lista_accesari.append(acc)
    print(acc)

    # task permisiuni
    mesaj_permisiune = None

    if request.user.is_authenticated:
        are_perm_grup = request.user.has_perm('aplicatie_Magazin_Suplimente.change_produs')
        are_perm_proprie = request.user.has_perm('aplicatie_Magazin_Suplimente.add_produs')

        if are_perm_grup or are_perm_proprie:
            mesaj_permisiune = (
                f"Confirmare: Utilizatorul '{request.user.username}' are permisiunile active "
                f"(permisiune grup 'change_produs': {are_perm_grup}, "
                f"permisiune proprie 'add_produs': {are_perm_proprie})."
            )
        else:
            mesaj_permisiune = f"Utilizatorul '{request.user.username}' nu are permisiunile necesare."
    else:
        mesaj_permisiune = "Nu ești autentificat."

    return render(request, "aplicatie_Magazin_Suplimente/index.html", {
        "mesaj_permisiune": mesaj_permisiune,
    })


def info(request):
    acc = Accesare(
        ip_client=getattr(request, 'ip', '127.0.0.1'),
        url=request.get_full_path(),
        parametri=dict(request.GET.lists())
    )
    lista_accesari.append(acc)
    print(acc)

    data_romana = acc.calculeaza_data()
    ora = acc.calculeaza_data("%H:%M:%S")
    param_data = request.GET.get("data")

    titlu_sectiune = None
    valoare_afisata = None
    if param_data == "zi":
        titlu_sectiune = "Data"
        valoare_afisata = acc.calculeaza_data("%A, %d %B %Y")
    elif param_data == "timp":
        titlu_sectiune = "Ora"
        valoare_afisata = acc.calculeaza_data("%H:%M:%S")

    return render(request, "aplicatie_Magazin_Suplimente/info.html", {
        "data_romana": data_romana,
        "ora": ora,
        "titlu_sectiune": titlu_sectiune,
        "valoare_afisata": valoare_afisata,
    })
    

def log(request):
    acc = Accesare(
        ip_client=getattr(request, 'ip', '127.0.0.1'),
        url=request.get_full_path(),
        parametri=dict(request.GET.lists())
    )
    lista_accesari.append(acc)  
    print(acc)

    accesari_de_afisat = lista_accesari
    mesaj_eroare = ""

    # Parametrul 'ultimele'
    ultimele_param = request.GET.get('ultimele')
    if ultimele_param is not None:
        try:
            n = int(ultimele_param)
            if n < 0:
                raise ValueError
        except ValueError:
            return render(request, "aplicatie_Magazin_Suplimente/log.html", {
                "eroare_critica": "Eroare: Parametrul 'ultimele' trebuie să fie un număr întreg pozitiv!"
            })

        k = len(lista_accesari)
        if n > k:
            accesari_de_afisat = lista_accesari
            mesaj_eroare = f"Exista doar {k} accesari fata de {n} accesari cerute"
        elif n == 0:
            accesari_de_afisat = []
        else:
            accesari_de_afisat = lista_accesari[-n:]

    # Parametrul 'iduri' și 'dubluri'
    lista_iduri_param = request.GET.getlist('iduri')
    if lista_iduri_param:
        dubluri = request.GET.get('dubluri', 'false').lower() == 'true'
        iduri_cerute = []
        for grup in lista_iduri_param:
            for bucata in grup.split(','):
                bucata = bucata.strip()
                if bucata.isdigit():
                    id_int = int(bucata) #conversia in numar intreg
                    if dubluri or id_int not in iduri_cerute:
                        iduri_cerute.append(id_int)

        dict_accesari = {item.id: item for item in lista_accesari}
        accesari_de_afisat = []
        for id_cautat in iduri_cerute:
            if id_cautat in dict_accesari:
                accesari_de_afisat.append(dict_accesari[id_cautat])
    
    # Secțiunea "Parametri"
    nume_parametri = []
    for nume, valori in request.GET.lists():
        for _ in valori:
            nume_parametri.append(nume)
    nr_parametri = len(nume_parametri)
    if nr_parametri > 0:
        lista_nume_str = ", ".join(nume_parametri)
    else:
        lista_nume_str = "Niciun parametru primit"

    # Parametrul 'accesari' (nr / detalii)
    accesari_param = request.GET.get('accesari')
    detalii_data_ora = []
    if accesari_param == "detalii":
        for item in accesari_de_afisat:
            data_ora = item.calculeaza_data("%A, %d %B %Y ora %H:%M:%S")
            detalii_data_ora.append(f"Accesarea #{item.id}: {data_ora}")

    # Parametrul 'tabel'
    tabel_param = request.GET.get('tabel')
    este_tabel = tabel_param is not None
    eroare_tabel = None
    coloane = []
    randuri_tabel = []

    if este_tabel:
        proprietati_disponibile = {
            'id': lambda x: x.id,
            'ip_client': lambda x: x.ip_client,
            'url': lambda x: x.string_url(),
            'pagina': lambda x: x.pagina(),
            'data': lambda x: x.calculeaza_data("%A, %d %B %Y ora %H:%M:%S"),
            'parametri': lambda x: x.lista_parametri(),
        }

        if tabel_param.strip() == "tot":
            coloane = list(proprietati_disponibile.keys())
        else:
            coloane = [col.strip() for col in tabel_param.split(',') if col.strip() in proprietati_disponibile]

        if not coloane:
            eroare_tabel = "Eroare: Nu ați specificat coloane valide pentru tabel!"
        else:
            for item in accesari_de_afisat:
                celule = [proprietati_disponibile[col](item) for col in coloane]
                randuri_tabel.append(celule)

    # Statistica: pagina cel mai putin si cel mai mult accesata
    frecventa_pagini = {}
    for item in lista_accesari:
        pag = item.pagina()
        frecventa_pagini[pag] = frecventa_pagini.get(pag, 0) + 1

    pagina_min = min(frecventa_pagini, key=frecventa_pagini.get)
    pagina_max = max(frecventa_pagini, key=frecventa_pagini.get)

    return render(request, "aplicatie_Magazin_Suplimente/log.html", {
        "nr_parametri": nr_parametri,
        "lista_nume_str": lista_nume_str,
        "accesari_de_afisat": accesari_de_afisat,
        "mesaj_eroare": mesaj_eroare,
        "accesari_param": accesari_param,
        "total_accesari": len(lista_accesari),
        "detalii_data_ora": detalii_data_ora,
        "este_tabel": este_tabel,
        "eroare_tabel": eroare_tabel,
        "coloane": coloane,
        "randuri_tabel": randuri_tabel,
        "pagina_min": pagina_min,
        "nr_min": frecventa_pagini[pagina_min],
        "pagina_max": pagina_max,
        "nr_max": frecventa_pagini[pagina_max],
    })

def istoric(request):
    acc = Accesare(
        ip_client=getattr(request, 'ip', '127.0.0.1'),
        url=request.get_full_path(),
        parametri=dict(request.GET.lists())
    )
    lista_accesari.append(acc)
    print(acc)
    return render(request, "aplicatie_Magazin_Suplimente/istoric.html")


def despre(request):
    acc = Accesare(
        ip_client=getattr(request, 'ip', '127.0.0.1'),
        url=request.get_full_path(),
        parametri=dict(request.GET.lists())
    )
    lista_accesari.append(acc)
    print(acc)
    return render(request, "aplicatie_Magazin_Suplimente/despre.html")


def in_lucru(request):
    return render(request, "aplicatie_Magazin_Suplimente/in_lucru.html")
# //def index(request):
#     a=1000
#     return HttpResponse(f"""<html><p>(a)</p></html>""")


# def info(request):
#     a=400
#     return HttpResponse(f"""<html><p>(a)</p></html>""")//

def exemplu_template(request):
    return render(request,".html",
        {
            "titlu_tab":"Titlu fereastra",
            "titlu_articol":"Titlu afisat",
            "continut_articol":"Continut text"
        }
    )

def exemplu_template2(request):
    return render(request,"template2.html")

from .models import Ambalaj
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
def afis_ambalaje(request):
    nrPagina=request.GET.get("pagina")
    # veti trata situatia in care nu e dat un numar intreg
    produse=Ambalaj.objects.all()
    paginator = Paginator(produse, 10)
    mesajEroare=None
    try:
        obPagina = paginator.page(nrPagina)
    except EmptyPage:
        obPagina=None
        mesajEroare = "Nu mai sunt produse"
    return render(request, 'ambalaje.html',
                    {
                        'pagina': obPagina,
                        'eroare': mesajEroare
                    }
    )



import os
import logging
from django.http import HttpResponse, FileResponse
from django.template.loader import render_to_string

if os.name == 'nt' and os.path.exists(r"C:\Program Files\GTK3-Runtime Win64\bin"):
    os.add_dll_directory(r"C:\Program Files\GTK3-Runtime Win64\bin")

from weasyprint import HTML

logger = logging.getLogger(__name__)


def fisier_pdf():
    try:
        cod_html = render_to_string(
            "aplicatie_Magazin_Suplimente/template_pdf.html",
            {
                "mesaj": "Buna ziua!"
            }
        )
        html = HTML(string=cod_html)
        print(cod_html)
        html.write_pdf("temp.pdf")
        return True
    except Exception as e:
        print(f"Eroare: {e}")
        logger.error(f"Eroare generare PDF: {e}")
        return False


def pdf_generare(request):
    succes = fisier_pdf()
    if succes and os.path.exists("temp.pdf"):
        return FileResponse(open("temp.pdf", "rb"), content_type="application/pdf")
    return HttpResponse("Eroare la generarea PDF-ului.", status=500)

