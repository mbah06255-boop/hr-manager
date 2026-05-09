from django.db import models
from django.core.validators import MinValueValidator
from datetime import date
from django.contrib.auth.models import User


class Departement(models.Model):
    """Modèle représentant un département de l'entreprise"""
    
    nom_service = models.CharField(max_length=100, unique=True, verbose_name="Nom du service")
    responsable = models.ForeignKey(
        'Employe',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='departements_diriges',
        verbose_name="Responsable"
    )
    lieu = models.CharField(max_length=200, verbose_name="Lieu")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Département"
        verbose_name_plural = "Départements"
        ordering = ['nom_service']

    def __str__(self):
        return self.nom_service

    def get_nombre_employes(self):
        """Retourne le nombre d'employés dans le département"""
        return self.employes.count()

    def get_masse_salariale(self):
        """Calcule la masse salariale totale du département"""
        total = self.employes.aggregate(models.Sum('salaire'))['salaire__sum']
        return total if total else 0


class Employe(models.Model):
    """Modèle représentant un employé"""
    
    TYPE_POSTE_CHOICES = [
        ('MANAGER', 'Manager'),
        ('DEVELOPPEUR', 'Développeur'),
        ('RH', 'Ressources Humaines'),
        ('COMPTABLE', 'Comptable'),
        ('MARKETING', 'Marketing'),
        ('COMMERCIAL', 'Commercial'),
        ('SUPPORT', 'Support'),
        ('AUTRE', 'Autre'),
    ]

    NIVEAU_DIPLOME_CHOICES = [
        ('BAC', 'Baccalauréat'),
        ('BAC+2', 'Bac+2'),
        ('BAC+3', 'Licence (Bac+3)'),
        ('BAC+5', 'Master (Bac+5)'),
        ('DOCTORAT', 'Doctorat'),
        ('AUTRE', 'Autre'),
    ]

    # Informations personnelles
    nom = models.CharField(max_length=100, verbose_name="Nom")
    prenom = models.CharField(max_length=100, verbose_name="Prénom")
    email = models.EmailField(unique=True, verbose_name="Email")
    user = models.OneToOneField(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='employe_profile',
        verbose_name="Compte utilisateur"
    )
    telephone = models.CharField(max_length=20, blank=True, verbose_name="Téléphone")
    photo = models.ImageField(upload_to='photos/', null=True, blank=True, verbose_name="Photo")
    
    # Informations professionnelles
    type_poste = models.CharField(
        max_length=20,
        choices=TYPE_POSTE_CHOICES,
        verbose_name="Type de poste"
    )
    departement = models.ForeignKey(
        Departement,
        on_delete=models.SET_NULL,
        null=True,
        related_name='employes',
        verbose_name="Département"
    )
    salaire = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        verbose_name="Salaire mensuel (MAD)"
    )
    date_embauche = models.DateField(verbose_name="Date d'embauche")
    
    # Formation
    dernier_diplome = models.CharField(
        max_length=20,
        choices=NIVEAU_DIPLOME_CHOICES,
        verbose_name="Dernier diplôme"
    )
    document_diplome = models.FileField(
        upload_to='diplomes/',
        null=True,
        blank=True,
        verbose_name="Document diplôme (PDF)"
    )
    
    # Statut
    actif = models.BooleanField(default=True, verbose_name="Actif")
    date_sortie = models.DateField(null=True, blank=True, verbose_name="Date de sortie")
    
    # Métadonnées
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Employé"
        verbose_name_plural = "Employés"
        ordering = ['nom', 'prenom']

    def __str__(self):
        return f"{self.nom} {self.prenom}"

    @property
    def nom_complet(self):
        """Retourne le nom complet de l'employé"""
        return f"{self.prenom} {self.nom}"

    def get_anciennete(self):
        """Calcule l'ancienneté en années et mois"""
        if self.actif:
            date_fin = date.today()
        else:
            date_fin = self.date_sortie or date.today()
        
        delta = date_fin - self.date_embauche
        annees = delta.days // 365
        mois = (delta.days % 365) // 30
        
        return {
            'annees': annees,
            'mois': mois,
            'jours_total': delta.days
        }

    def get_anciennete_str(self):
        """Retourne l'ancienneté sous forme de chaîne"""
        anc = self.get_anciennete()
        if anc['annees'] > 0:
            return f"{anc['annees']} an(s) et {anc['mois']} mois"
        else:
            return f"{anc['mois']} mois"


class Contrat(models.Model):
    """Modèle représentant un contrat d'employé"""
    
    TYPE_CONTRAT_CHOICES = [
        ('CDI', 'Contrat à Durée Indéterminée'),
        ('CDD', 'Contrat à Durée Déterminée'),
        ('STAGE', 'Stage'),
        ('FREELANCE', 'Freelance'),
    ]

    employe = models.ForeignKey(
        Employe,
        on_delete=models.CASCADE,
        related_name='contrats',
        verbose_name="Employé"
    )
    type_contrat = models.CharField(
        max_length=20,
        choices=TYPE_CONTRAT_CHOICES,
        verbose_name="Type de contrat"
    )
    date_debut = models.DateField(verbose_name="Date de début")
    date_fin = models.DateField(
        null=True,
        blank=True,
        verbose_name="Date de fin"
    )
    salaire_initial = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        verbose_name="Salaire initial (MAD)"
    )
    document_contrat = models.FileField(
        upload_to='contrats/',
        null=True,
        blank=True,
        verbose_name="Document contrat (PDF)"
    )
    actif = models.BooleanField(default=True, verbose_name="Contrat actif")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Contrat"
        verbose_name_plural = "Contrats"
        ordering = ['-date_debut']

    def __str__(self):
        return f"{self.employe.nom_complet} - {self.get_type_contrat_display()}"

    def is_expire(self):
        """Vérifie si le contrat est expiré"""
        if self.type_contrat == 'CDI':
            return False
        if self.date_fin:
            return date.today() > self.date_fin
        return False


class HistoriqueSalaire(models.Model):
    """Modèle pour suivre l'évolution des salaires"""
    
    employe = models.ForeignKey(
        Employe,
        on_delete=models.CASCADE,
        related_name='historique_salaires',
        verbose_name="Employé"
    )
    ancien_salaire = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Ancien salaire"
    )
    nouveau_salaire = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Nouveau salaire"
    )
    date_modification = models.DateField(auto_now_add=True, verbose_name="Date de modification")
    raison = models.TextField(blank=True, verbose_name="Raison de la modification")
    
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Historique de salaire"
        verbose_name_plural = "Historique des salaires"
        ordering = ['-date_modification']

    def __str__(self):
        return f"{self.employe.nom_complet} - {self.date_modification}"

    def get_augmentation_pourcent(self):
        """Calcule le pourcentage d'augmentation"""
        if self.ancien_salaire > 0:
            return ((self.nouveau_salaire - self.ancien_salaire) / self.ancien_salaire) * 100
        return 0