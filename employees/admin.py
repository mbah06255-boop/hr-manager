from django.contrib import admin
from django.utils.html import format_html
from .models import Departement, Employe, Contrat, HistoriqueSalaire


@admin.register(Departement)
class DepartementAdmin(admin.ModelAdmin):
    list_display = ['nom_service', 'responsable', 'lieu', 'get_nombre_employes', 'get_masse_salariale_display']
    search_fields = ['nom_service', 'lieu']
    list_filter = ['lieu']

    def get_masse_salariale_display(self, obj):
        masse = obj.get_masse_salariale()
        return f"{masse:,.2f} MAD"
    get_masse_salariale_display.short_description = "Masse salariale"


@admin.register(Employe)
class EmployeAdmin(admin.ModelAdmin):
    list_display = [
        'nom', 'prenom', 'type_poste', 'departement', 
        'salaire_display', 'date_embauche', 'get_anciennete_display', 'actif'
    ]
    list_filter = ['actif', 'type_poste', 'dernier_diplome', 'departement']
    search_fields = ['nom', 'prenom', 'email']
    date_hierarchy = 'date_embauche'
    
    fieldsets = (
        ('Informations personnelles', {
            'fields': ('nom', 'prenom', 'email', 'telephone', 'photo')
        }),
        ('Informations professionnelles', {
            'fields': ('type_poste', 'departement', 'salaire', 'date_embauche')
        }),
        ('Formation', {
            'fields': ('dernier_diplome', 'document_diplome')
        }),
        ('Statut', {
            'fields': ('actif', 'date_sortie')
        }),
    )

    def salaire_display(self, obj):
        return f"{obj.salaire:,.2f} MAD"
    salaire_display.short_description = "Salaire"

    def get_anciennete_display(self, obj):
        return obj.get_anciennete_str()
    get_anciennete_display.short_description = "Ancienneté"

    def save_model(self, request, obj, form, change):
        """Enregistrer l'historique des salaires lors de la modification"""
        if change and 'salaire' in form.changed_data:
            ancien_salaire = Employe.objects.get(pk=obj.pk).salaire
            super().save_model(request, obj, form, change)
            HistoriqueSalaire.objects.create(
                employe=obj,
                ancien_salaire=ancien_salaire,
                nouveau_salaire=obj.salaire,
                raison="Modification via l'admin"
            )
        else:
            super().save_model(request, obj, form, change)


@admin.register(Contrat)
class ContratAdmin(admin.ModelAdmin):
    list_display = [
        'employe', 'type_contrat', 'date_debut', 'date_fin', 
        'salaire_initial_display', 'actif', 'is_expire_display'
    ]
    list_filter = ['type_contrat', 'actif']
    search_fields = ['employe__nom', 'employe__prenom']
    date_hierarchy = 'date_debut'

    def salaire_initial_display(self, obj):
        return f"{obj.salaire_initial:,.2f} MAD"
    salaire_initial_display.short_description = "Salaire initial"

    def is_expire_display(self, obj):
        if obj.is_expire():
            return format_html('<span style="color: red;">{}</span>', 'Expiré')
        return format_html('<span style="color: green;">{}</span>', 'Valide')
    is_expire_display.short_description = "Statut"


@admin.register(HistoriqueSalaire)
class HistoriqueSalaireAdmin(admin.ModelAdmin):
    list_display = [
        'employe', 'ancien_salaire_display', 'nouveau_salaire_display', 
        'get_augmentation_display', 'date_modification'
    ]
    list_filter = ['date_modification']
    search_fields = ['employe__nom', 'employe__prenom']
    date_hierarchy = 'date_modification'
    readonly_fields = ['date_modification', 'employe', 'ancien_salaire', 'nouveau_salaire']

    def ancien_salaire_display(self, obj):
        return f"{obj.ancien_salaire:,.2f} MAD"
    ancien_salaire_display.short_description = "Ancien salaire"

    def nouveau_salaire_display(self, obj):
        return f"{obj.nouveau_salaire:,.2f} MAD"
    nouveau_salaire_display.short_description = "Nouveau salaire"

    def get_augmentation_display(self, obj):
        augmentation = obj.get_augmentation_pourcent()
        color = 'green' if augmentation > 0 else 'red'
        return format_html(
            '<span style="color: {};">{:+.2f}%</span>',
            color,
            augmentation
        )
    get_augmentation_display.short_description = "Augmentation"