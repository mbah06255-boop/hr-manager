from django.shortcuts import render, get_object_or_404
from django.db.models import Sum, Count, Q
from .models import Employe, Departement, Contrat, HistoriqueSalaire
from datetime import date, timedelta
from django.shortcuts import redirect
from django.contrib import messages
from .forms import EmployeForm, DepartementForm, ContratForm
from django.http import HttpResponse
from .pdf_generator import generer_fiche_employe_pdf, generer_liste_employes_pdf
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test


# ==================== DÉCORATEUR PERSONNALISÉ ====================

def admin_required(function):
    """Décorateur personnalisé pour vérifier si l'utilisateur est superuser"""
    def check_admin(user):
        return user.is_authenticated and user.is_superuser
    
    actual_decorator = user_passes_test(
        check_admin,
        login_url='employees:acces_refuse'
    )
    return actual_decorator(function)


# ==================== VUES PROTÉGÉES (RH UNIQUEMENT) ====================

@admin_required
def dashboard(request):
    """Vue principale du dashboard"""
    
    # Statistiques générales
    total_employes = Employe.objects.filter(actif=True).count()
    total_departements = Departement.objects.count()
    masse_salariale_totale = Employe.objects.filter(actif=True).aggregate(
        total=Sum('salaire')
    )['total'] or 0
    
    # Employés récents (derniers 30 jours)
    date_limite = date.today() - timedelta(days=30)
    employes_recents = Employe.objects.filter(
        date_embauche__gte=date_limite
    ).count()
    
    # Statistiques par département
    stats_departements = Departement.objects.annotate(
        nombre_employes=Count('employes', filter=Q(employes__actif=True)),
        masse_salariale=Sum('employes__salaire', filter=Q(employes__actif=True))
    ).order_by('-masse_salariale')
    
    # Statistiques par type de poste
    stats_postes = Employe.objects.filter(actif=True).values('type_poste').annotate(
        nombre=Count('id'),
        salaire_moyen=Sum('salaire')
    ).order_by('-nombre')
    
    # Derniers employés ajoutés
    derniers_employes = Employe.objects.filter(actif=True).order_by('-created_at')[:5]
    
    context = {
        'total_employes': total_employes,
        'total_departements': total_departements,
        'masse_salariale_totale': masse_salariale_totale,
        'employes_recents': employes_recents,
        'stats_departements': stats_departements,
        'stats_postes': stats_postes,
        'derniers_employes': derniers_employes,
    }
    
    return render(request, 'employees/dashboard.html', context)


@admin_required
def liste_employes(request):
    """Liste tous les employés avec recherche et filtrage"""
    
    employes = Employe.objects.filter(actif=True).select_related('departement')
    
    # Recherche
    search_query = request.GET.get('search', '')
    if search_query:
        employes = employes.filter(
            Q(nom__icontains=search_query) |
            Q(prenom__icontains=search_query) |
            Q(email__icontains=search_query)
        )
    
    # Filtrage par type de poste
    type_poste = request.GET.get('type_poste', '')
    if type_poste:
        employes = employes.filter(type_poste=type_poste)
    
    # Filtrage par département
    departement_id = request.GET.get('departement', '')
    if departement_id:
        employes = employes.filter(departement_id=departement_id)
    
    # Filtrage par diplôme
    diplome = request.GET.get('diplome', '')
    if diplome:
        employes = employes.filter(dernier_diplome=diplome)
    
    # Listes pour les filtres
    departements = Departement.objects.all()
    types_poste = Employe.TYPE_POSTE_CHOICES
    diplomes = Employe.NIVEAU_DIPLOME_CHOICES
    
    context = {
        'employes': employes,
        'departements': departements,
        'types_poste': types_poste,
        'diplomes': diplomes,
        'search_query': search_query,
        'selected_type_poste': type_poste,
        'selected_departement': departement_id,
        'selected_diplome': diplome,
    }
    
    return render(request, 'employees/liste_employes.html', context)


@admin_required
def detail_employe(request, employe_id):
    """Détails d'un employé"""
    
    employe = get_object_or_404(Employe, id=employe_id)
    contrats = employe.contrats.all()
    historique_salaires = employe.historique_salaires.all()
    
    context = {
        'employe': employe,
        'contrats': contrats,
        'historique_salaires': historique_salaires,
    }
    
    return render(request, 'employees/detail_employe.html', context)


@admin_required
def statistiques(request):
    """Page de statistiques détaillées"""
    
    # Masse salariale par département
    stats_departements = Departement.objects.annotate(
        nombre_employes=Count('employes', filter=Q(employes__actif=True)),
        masse_salariale=Sum('employes__salaire', filter=Q(employes__actif=True))
    ).order_by('-masse_salariale')
    
    # Distribution par type de poste
    stats_postes = Employe.objects.filter(actif=True).values('type_poste').annotate(
        nombre=Count('id'),
        masse_salariale=Sum('salaire')
    ).order_by('-nombre')
    
    # Distribution par niveau de diplôme
    stats_diplomes = Employe.objects.filter(actif=True).values('dernier_diplome').annotate(
        nombre=Count('id')
    ).order_by('-nombre')
    
    # Ancienneté moyenne
    employes_actifs = Employe.objects.filter(actif=True)
    anciennetes = [emp.get_anciennete()['jours_total'] for emp in employes_actifs]
    anciennete_moyenne = sum(anciennetes) / len(anciennetes) if anciennetes else 0
    anciennete_moyenne_annees = anciennete_moyenne / 365
    
    context = {
        'stats_departements': stats_departements,
        'stats_postes': stats_postes,
        'stats_diplomes': stats_diplomes,
        'anciennete_moyenne_annees': anciennete_moyenne_annees,
    }
    
    return render(request, 'employees/statistiques.html', context)


@admin_required
def ajouter_employe(request):
    """Ajouter un nouvel employé"""
    if request.method == 'POST':
        form = EmployeForm(request.POST, request.FILES)
        if form.is_valid():
            employe = form.save()
            messages.success(request, f'Employé {employe.nom_complet} ajouté avec succès !')
            return redirect('employees:detail_employe', employe_id=employe.id)
    else:
        form = EmployeForm()
    
    context = {
        'form': form,
        'titre': 'Ajouter un employé',
        'action': 'Ajouter'
    }
    return render(request, 'employees/form_employe.html', context)


@admin_required
def modifier_employe(request, employe_id):
    """Modifier un employé existant"""
    employe = get_object_or_404(Employe, id=employe_id)
    
    if request.method == 'POST':
        form = EmployeForm(request.POST, request.FILES, instance=employe)
        if form.is_valid():
            # Vérifier si le salaire a changé
            if 'salaire' in form.changed_data:
                ancien_salaire = Employe.objects.get(pk=employe.pk).salaire
                employe = form.save()
                # Créer un historique
                HistoriqueSalaire.objects.create(
                    employe=employe,
                    ancien_salaire=ancien_salaire,
                    nouveau_salaire=employe.salaire,
                    raison="Modification via le formulaire"
                )
            else:
                employe = form.save()
            
            messages.success(request, f'Employé {employe.nom_complet} modifié avec succès !')
            return redirect('employees:detail_employe', employe_id=employe.id)
    else:
        form = EmployeForm(instance=employe)
    
    context = {
        'form': form,
        'employe': employe,
        'titre': f'Modifier {employe.nom_complet}',
        'action': 'Modifier'
    }
    return render(request, 'employees/form_employe.html', context)


@admin_required
def supprimer_employe(request, employe_id):
    """Archiver (désactiver) un employé"""
    employe = get_object_or_404(Employe, id=employe_id)
    employe.actif = False
    employe.date_sortie = date.today()
    employe.save()
    messages.warning(request, f'Employé {employe.nom_complet} archivé.')
    return redirect('employees:liste_employes')


@admin_required
def ajouter_departement(request):
    """Ajouter un nouveau département"""
    if request.method == 'POST':
        form = DepartementForm(request.POST)
        if form.is_valid():
            dept = form.save()
            messages.success(request, f'Département {dept.nom_service} ajouté avec succès !')
            return redirect('employees:dashboard')
    else:
        form = DepartementForm()
    
    context = {
        'form': form,
        'titre': 'Ajouter un département'
    }
    return render(request, 'employees/form_departement.html', context)


@admin_required
def ajouter_contrat(request, employe_id=None):
    """Ajouter un nouveau contrat"""
    if request.method == 'POST':
        form = ContratForm(request.POST, request.FILES)
        if form.is_valid():
            contrat = form.save()
            messages.success(request, f'Contrat ajouté avec succès !')
            return redirect('employees:detail_employe', employe_id=contrat.employe.id)
    else:
        initial = {}
        if employe_id:
            initial['employe'] = employe_id
        form = ContratForm(initial=initial)
    
    context = {
        'form': form,
        'titre': 'Ajouter un contrat'
    }
    return render(request, 'employees/form_contrat.html', context)


@admin_required
def telecharger_fiche_employe_pdf(request, employe_id):
    """Télécharger la fiche employé en PDF"""
    employe = get_object_or_404(Employe, id=employe_id)
    
    # Générer le PDF
    buffer = generer_fiche_employe_pdf(employe)
    
    # Retourner le PDF
    response = HttpResponse(buffer, content_type='application/pdf')
    filename = f"Fiche_Employe_{employe.nom}_{employe.prenom}.pdf"
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    
    return response


@admin_required
def telecharger_liste_employes_pdf(request):
    """Télécharger la liste complète des employés en PDF"""
    employes = Employe.objects.filter(actif=True).select_related('departement')
    
    # Générer le PDF
    buffer = generer_liste_employes_pdf(employes)
    
    # Retourner le PDF
    response = HttpResponse(buffer, content_type='application/pdf')
    filename = f"Liste_Employes_{date.today().strftime('%Y%m%d')}.pdf"
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    
    return response


# ==================== AUTHENTIFICATION ====================

def login_employe(request):
    """Page de connexion pour les employés"""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            # Vérifier si l'utilisateur est un superuser (RH)
            if user.is_superuser:
                messages.success(request, 'Connexion réussie ! Bienvenue Admin RH.')
                return redirect('employees:dashboard')
            # Vérifier si l'utilisateur est un employé
            try:
                employe = user.employe_profile
                messages.success(request, f'Bienvenue {employe.nom_complet} !')
                return redirect('employees:mon_profil')
            except:
                messages.success(request, 'Connexion réussie !')
                return redirect('employees:mon_profil')
        else:
            messages.error(request, 'Identifiants incorrects.')
    
    return render(request, 'employees/login.html')


def logout_employe(request):
    """Déconnexion"""
    logout(request)
    messages.info(request, 'Vous avez été déconnecté.')
    return redirect('employees:login')


@login_required
def mon_profil(request):
    """Page profil pour l'employé connecté"""
    try:
        employe = request.user.employe_profile
        contrats = employe.contrats.all()
        historique_salaires = employe.historique_salaires.all()
        
        context = {
            'employe': employe,
            'contrats': contrats,
            'historique_salaires': historique_salaires,
        }
        return render(request, 'employees/mon_profil.html', context)
    except:
        messages.error(request, "Vous n'êtes pas associé à un profil employé.")
        return redirect('employees:dashboard')


def acces_refuse(request):
    """Page d'accès refusé pour les non-admins"""
    context = {
        'titre': 'Accès Refusé',
        'message': 'Cette page est réservée au service des Ressources Humaines.',
        'suggestion': 'Vous pouvez consulter votre profil personnel en cliquant sur "Mon Profil".'
    }
    return render(request, 'employees/acces_refuse.html', context)