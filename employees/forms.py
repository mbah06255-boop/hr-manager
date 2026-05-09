from django import forms
from .models import Employe, Departement, Contrat


class EmployeForm(forms.ModelForm):
    """Formulaire pour ajouter/modifier un employé"""
    
    class Meta:
        model = Employe
        fields = [
            'nom', 'prenom', 'email', 'telephone', 'photo',
            'type_poste', 'departement', 'salaire', 'date_embauche',
            'dernier_diplome', 'document_diplome', 'actif', 'date_sortie'
        ]
        widgets = {
            'nom': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nom de famille'
            }),
            'prenom': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Prénom'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'email@example.com'
            }),
            'telephone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+212 6XX XXX XXX'
            }),
            'photo': forms.FileInput(attrs={
                'class': 'form-control'
            }),
            'type_poste': forms.Select(attrs={
                'class': 'form-select'
            }),
            'departement': forms.Select(attrs={
                'class': 'form-select'
            }),
            'salaire': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Salaire en MAD',
                'step': '0.01'
            }),
            'date_embauche': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'dernier_diplome': forms.Select(attrs={
                'class': 'form-select'
            }),
            'document_diplome': forms.FileInput(attrs={
                'class': 'form-control'
            }),
            'actif': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
            'date_sortie': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
        }


class DepartementForm(forms.ModelForm):
    """Formulaire pour ajouter/modifier un département"""
    
    class Meta:
        model = Departement
        fields = ['nom_service', 'responsable', 'lieu']
        widgets = {
            'nom_service': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: Informatique, RH, Marketing...'
            }),
            'responsable': forms.Select(attrs={
                'class': 'form-select'
            }),
            'lieu': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: Casablanca, Rabat...'
            }),
        }


class ContratForm(forms.ModelForm):
    """Formulaire pour ajouter/modifier un contrat"""
    
    class Meta:
        model = Contrat
        fields = [
            'employe', 'type_contrat', 'date_debut', 'date_fin',
            'salaire_initial', 'document_contrat', 'actif'
        ]
        widgets = {
            'employe': forms.Select(attrs={
                'class': 'form-select'
            }),
            'type_contrat': forms.Select(attrs={
                'class': 'form-select'
            }),
            'date_debut': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'date_fin': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'salaire_initial': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Salaire initial en MAD',
                'step': '0.01'
            }),
            'document_contrat': forms.FileInput(attrs={
                'class': 'form-control'
            }),
            'actif': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }