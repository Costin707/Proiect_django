from django.db import models
from django.contrib.postgres.fields import ArrayField


class Categorie(models.Model):
    class Meta:
        ordering = ['nume'] #task4
        verbose_name = "Categorie"
        verbose_name_plural = "Categorii"

    nume = models.CharField(
        max_length=100,
        unique=True, #task2
        error_messages={ #task9
            'unique': "Această categorie există deja.",
            'blank': "Numele categoriei este obligatoriu.",
            'max_length': "Numele categoriei nu poate depăși 100 de caractere."
        }
    )
    descriere = models.TextField(
        null=True, #task1
        blank=True,
        help_text="Scurtă descriere a suplimentelor incluse în această categorie." #task7
    )
    culoare = models.CharField(
        max_length=20,
        default="#E63946",#task6
        blank=True,
        help_text="Cod HEX pentru afișarea badge-ului categoriei pe site (ex: #E63946)." #task7
    )
    sigla = models.CharField(
        max_length=100,
        default="fa-dumbbell", #task6
        blank=True,
        help_text="Clasa iconului FontAwesome (ex: fa-dumbbell) sau calea către pictogramă." #task7
    )
    tip_administrare = models.CharField(
        max_length=100,
        default="Zilnic", #task6
        blank=True
    )

    def __str__(self):
        return self.nume


class Brand(models.Model):
    class Meta:
        ordering = ['nume'] #task4
        verbose_name = "Brand"
        verbose_name_plural = "Branduri"
        indexes = [
            models.Index(fields=['nume'], name='brand_nume_idx'), #task11
        ]

    nume = models.CharField(
        max_length=100,
        unique=True, #task2
        error_messages={
            'unique': "Acest brand este deja înregistrat.",
            'blank': "Numele brandului nu poate fi gol." #task 9
        }
    )
    tara_origine = models.CharField(
        max_length=80,
        default="SUA", #task6
        blank=True
    )
    sigla = models.ImageField(#task12
        upload_to='branduri/',
        null=True,#task1
        blank=True,
        help_text="Încărcați logo-ul oficial al producătorului (PNG/JPG)."
    )
    website = models.URLField(#task3
        null=True,#task1
        blank=True,
        help_text="Link către site-ul oficial al producătorului."#task7
    )

    def __str__(self):
        return f"{self.nume} ({self.tara_origine})"


class Ambalaj(models.Model):
    class Meta:
        verbose_name = "Ambalaj"
        verbose_name_plural = "Ambalaje"

    tip_recipient = models.CharField(
        max_length=100,
        error_messages={#task9
            'blank': "Specificați tipul recipientului (ex: Cutie, Pungă, Flacon)."
        }
    )
    material = models.CharField(
        max_length=100,
        null=True,#task1
        blank=True
    )
    reciclabil = models.BooleanField(default=True)#task6

    def __str__(self):
        stare = "reciclabil" if self.reciclabil else "nereciclabi"
        return f"{self.tip_recipient} - {self.material or 'necunoscut'} ({stare})"


class Ingredient(models.Model):
    class Meta:
        ordering = ['nume']#task4
        verbose_name = "Ingredient"
        verbose_name_plural = "Ingrediente"

    nume = models.CharField(
        max_length=120,
        unique=True,#task2
        error_messages={#task9
            'unique': "Acest ingredient există deja în baza de date.",
            'blank': "Denumirea ingredientului este obligatorie."
        }
    )
    rol_principal = models.CharField(
        max_length=200,
        help_text="Efectul principal asupra organismului (ex: Refacere musculară)."#task7
    )

    def __str__(self):
        return self.nume


class Produs(models.Model):
    class FormaPrezentare(models.TextChoices):
        PUDRA = 'pudra', 'Pudră'
        CAPSULE = 'capsule', 'Capsule / Tablete'
        LICHID = 'lichid', 'Lichid / Shot'
        BATOANE = 'batoane', 'Batoane proteice'

    class Meta:
        ordering = ['nume']#task4
        verbose_name = "Produs"
        verbose_name_plural = "Produse"
        indexes = [
            models.Index(fields=['nume'], name='produs_nume_idx'),#task11
            models.Index(fields=['pret'], name='produs_pret_idx'),
            models.Index(
                fields=['stoc_disponibil'],
                name='produs_in_stoc_idx',
                condition=models.Q(stoc_disponibil__gt=0)
            ),
        ]
        constraints = [#task10
            models.CheckConstraint(
                condition=models.Q(pret__gt=0),
                name='produs_pret_pozitiv',
                violation_error_message="Prețul produsului trebuie să fie strict mai mare decât 0."
            ),
            models.CheckConstraint(
                condition=models.Q(gramaj_g__gte=10) & models.Q(gramaj_g__lte=10000),
                name='produs_gramaj_valid',
                violation_error_message="Gramajul trebuie să fie cuprins între 10g și 10.000g."
            ),
            models.CheckConstraint(
                condition=models.Q(stoc_disponibil__gte=0),
                name='produs_stoc_ne_negativ',
                violation_error_message="Stocul disponibil nu poate fi un număr negativ."
            ),
        ]

    nume = models.CharField(
        max_length=150,
        unique=True,#task2
        error_messages={#task9
            'unique': "Există deja un supliment cu acest nume.",
            'blank': "Introduceți numele suplimentului.",
            'max_length': "Numele nu poate depăși 150 de caractere."
        }
    )
    slug = models.SlugField(#task3
        max_length=160,
        unique=True,#task2
        help_text="Identificator URL unic (ex: whey-gold-standard-908g)."#task7
    )
    pret = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        error_messages={#task9
            'max_digits': "Prețul nu poate avea mai mult de 8 cifre în total.",
            'max_decimal_places': "Prețul poate avea maxim 2 zecimale.",
            'invalid': "Introduceți un preț valid (ex: 189.99)."
        }
    )
    gramaj_g = models.PositiveIntegerField(
        help_text="Greutatea netă a produsului exprimată în grame."#task7
    )
    forma_prezentare = models.CharField(
        max_length=20,
        choices=FormaPrezentare.choices,#task5
        default=FormaPrezentare.PUDRA,#task6
        error_messages={#task9
            'invalid_choice': "Alegeți o formă de prezentare validă din listă."
        }
    )
    stoc_disponibil = models.PositiveIntegerField(default=0)#task6
    arome_disponibile = ArrayField(
        models.CharField(max_length=50),
        default=list,
        blank=True,#task6
        help_text="Introduceți aromele separate prin virgulă (ex: ciocolata, vanilie)."#task7
    )
    imagine = models.ImageField(#task12
        upload_to='produse/',
        null=True,#task1
        blank=True
    )
    data_adaugare = models.DateTimeField(auto_now_add=True, null=True)#task8

    # Relații (1:N și M:N conform diagramei ER)
    categorie = models.ForeignKey(
        Categorie,
        on_delete=models.CASCADE,
        related_name='produse'
    )
    brand = models.ForeignKey(
        Brand,
        on_delete=models.CASCADE,
        related_name='produse'
    )
    ambalaj = models.ForeignKey(
        Ambalaj,
        on_delete=models.SET_NULL,
        null=True,#task1
        blank=True,
        related_name='produse'
    )
    ingrediente = models.ManyToManyField(
        Ingredient,
        related_name='produse',
        blank=True
    )

    def __str__(self):
        return f"{self.nume} ({self.gramaj_g}g) - {self.pret} RON"


class TabelNutritional(models.Model):
    class Meta:
        verbose_name = "Tabel nutrițional"
        verbose_name_plural = "Tabele nutriționale"
        constraints = [
            models.CheckConstraint(#task10
                condition=models.Q(marime_portie_g__gt=0),
                name='nutri_portie_pozitiva',
                violation_error_message="Mărimea porției trebuie să fie mai mare decât 0 grame."
            ),
            models.CheckConstraint(
                condition=models.Q(calorii_kcal__gte=0) & models.Q(proteine_g__gte=0),
                name='nutri_valori_pozitive',
                violation_error_message="Caloriile și proteinele nu pot avea valori negative."
            ),
        ]

    # Legătura cu entitatea puternică PRODUS (entitate slabă)
    produs = models.ForeignKey(
        Produs,
        on_delete=models.CASCADE,
        related_name='valori_nutritionale'
    )
    marime_portie_g = models.PositiveIntegerField(#task7
        help_text="Gramajul unei singure porții (ex: 30)."
    )
    calorii_kcal = models.FloatField()
    proteine_g = models.FloatField()
    carbohidrati_g = models.FloatField()
    grasimi_g = models.FloatField(null=True, blank=True)#task1

    def __str__(self):
        return f"{self.produs.nume} - porție {self.marime_portie_g}g ({self.proteine_g}g proteine)"