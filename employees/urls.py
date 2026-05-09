from django.urls import path
from . import views

app_name = 'employees'

urlpatterns = [
    # Pages principales (PROTÉGÉES)
    path('', views.dashboard, name='dashboard'),
    path('employes/', views.liste_employes, name='liste_employes'),
    path('employes/<int:employe_id>/', views.detail_employe, name='detail_employe'),
    path('statistiques/', views.statistiques, name='statistiques'),
    
    # Gestion des employés (PROTÉGÉES)
    path('employes/ajouter/', views.ajouter_employe, name='ajouter_employe'),
    path('employes/<int:employe_id>/modifier/', views.modifier_employe, name='modifier_employe'),
    path('employes/<int:employe_id>/supprimer/', views.supprimer_employe, name='supprimer_employe'),
    
    # Gestion des départements (PROTÉGÉES)
    path('departements/ajouter/', views.ajouter_departement, name='ajouter_departement'),
    
    # Gestion des contrats (PROTÉGÉES)
    path('contrats/ajouter/', views.ajouter_contrat, name='ajouter_contrat'),
    path('contrats/ajouter/<int:employe_id>/', views.ajouter_contrat, name='ajouter_contrat_employe'),
    
    # Export PDF (PROTÉGÉES)
    path('employes/<int:employe_id>/pdf/', views.telecharger_fiche_employe_pdf, name='telecharger_fiche_pdf'),
    path('employes/liste-pdf/', views.telecharger_liste_employes_pdf, name='telecharger_liste_pdf'),
    
    # Authentification (PUBLIQUES)
    path('login/', views.login_employe, name='login'),
    path('logout/', views.logout_employe, name='logout'),
    path('mon-profil/', views.mon_profil, name='mon_profil'),
    path('acces-refuse/', views.acces_refuse, name='acces_refuse'),
]