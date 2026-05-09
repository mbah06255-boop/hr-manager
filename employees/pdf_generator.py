from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.pdfgen import canvas
from io import BytesIO
from datetime import date
import os


def generer_fiche_employe_pdf(employe):
    """Génère une fiche employé en PDF"""
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=2*cm, bottomMargin=2*cm)
    story = []
    
    # Styles
    styles = getSampleStyleSheet()
    
    # Style titre
    style_titre = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#2c3e50'),
        spaceAfter=30,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    # Style section
    style_section = ParagraphStyle(
        'Section',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#3498db'),
        spaceAfter=12,
        spaceBefore=20,
        fontName='Helvetica-Bold'
    )
    
    # Style normal
    style_normal = ParagraphStyle(
        'Normal',
        parent=styles['Normal'],
        fontSize=11,
        leading=16
    )
    
    # En-tête
    titre = Paragraph(f"<b>FICHE EMPLOYÉ</b>", style_titre)
    story.append(titre)
    
    sous_titre = Paragraph(f"<b>{employe.nom_complet}</b>", style_section)
    story.append(sous_titre)
    story.append(Spacer(1, 0.5*cm))
    
    # Informations personnelles
    story.append(Paragraph("<b>INFORMATIONS PERSONNELLES</b>", style_section))
    
    data_perso = [
        ['Nom', employe.nom],
        ['Prénom', employe.prenom],
        ['Email', employe.email],
        ['Téléphone', employe.telephone or '—'],
    ]
    
    table_perso = Table(data_perso, colWidths=[5*cm, 10*cm])
    table_perso.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#ecf0f1')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
    ]))
    story.append(table_perso)
    story.append(Spacer(1, 0.5*cm))
    
    # Informations professionnelles
    story.append(Paragraph("<b>INFORMATIONS PROFESSIONNELLES</b>", style_section))
    
    anciennete = employe.get_anciennete_str()
    
    data_pro = [
        ['Type de Poste', employe.get_type_poste_display()],
        ['Département', str(employe.departement) if employe.departement else '—'],
        ['Salaire Mensuel', f"{employe.salaire:,.2f} MAD"],
        ['Date d\'Embauche', employe.date_embauche.strftime('%d/%m/%Y')],
        ['Ancienneté', anciennete],
        ['Statut', 'Actif' if employe.actif else 'Inactif'],
    ]
    
    table_pro = Table(data_pro, colWidths=[5*cm, 10*cm])
    table_pro.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#ecf0f1')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
    ]))
    story.append(table_pro)
    story.append(Spacer(1, 0.5*cm))
    
    # Formation
    story.append(Paragraph("<b>FORMATION</b>", style_section))
    
    data_formation = [
        ['Dernier Diplôme', employe.get_dernier_diplome_display()],
    ]
    
    table_formation = Table(data_formation, colWidths=[5*cm, 10*cm])
    table_formation.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#ecf0f1')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
    ]))
    story.append(table_formation)
    story.append(Spacer(1, 0.5*cm))
    
    # Contrats
    contrats = employe.contrats.all()
    if contrats:
        story.append(Paragraph("<b>CONTRATS</b>", style_section))
        
        data_contrats = [['Type', 'Date Début', 'Date Fin', 'Salaire Initial', 'Statut']]
        
        for contrat in contrats:
            data_contrats.append([
                contrat.get_type_contrat_display(),
                contrat.date_debut.strftime('%d/%m/%Y'),
                contrat.date_fin.strftime('%d/%m/%Y') if contrat.date_fin else '—',
                f"{contrat.salaire_initial:,.2f} MAD",
                'Actif' if contrat.actif else 'Terminé'
            ])
        
        table_contrats = Table(data_contrats, colWidths=[3*cm, 3*cm, 3*cm, 3.5*cm, 2.5*cm])
        table_contrats.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ]))
        story.append(table_contrats)
        story.append(Spacer(1, 0.5*cm))
    
    # Historique des salaires
    historique = employe.historique_salaires.all()
    if historique:
        story.append(Paragraph("<b>ÉVOLUTION DES SALAIRES</b>", style_section))
        
        data_historique = [['Date', 'Ancien Salaire', 'Nouveau Salaire', 'Augmentation']]
        
        for hist in historique[:5]:  # Les 5 dernières modifications
            augmentation = hist.get_augmentation_pourcent()
            data_historique.append([
                hist.date_modification.strftime('%d/%m/%Y'),
                f"{hist.ancien_salaire:,.2f} MAD",
                f"{hist.nouveau_salaire:,.2f} MAD",
                f"{augmentation:+.2f}%"
            ])
        
        table_historique = Table(data_historique, colWidths=[3.5*cm, 4*cm, 4*cm, 3.5*cm])
        table_historique.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e74c3c')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ]))
        story.append(table_historique)
    
    # Footer
    story.append(Spacer(1, 1*cm))
    footer_text = f"Document généré le {date.today().strftime('%d/%m/%Y')} - HR Manager"
    footer = Paragraph(footer_text, ParagraphStyle(
        'Footer',
        parent=styles['Normal'],
        fontSize=9,
        textColor=colors.grey,
        alignment=TA_CENTER
    ))
    story.append(footer)
    
    # Génération du PDF
    doc.build(story)
    buffer.seek(0)
    
    return buffer


def generer_liste_employes_pdf(employes):
    """Génère un PDF avec la liste de tous les employés"""
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=2*cm, bottomMargin=2*cm)
    story = []
    
    styles = getSampleStyleSheet()
    
    style_titre = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=20,
        textColor=colors.HexColor('#2c3e50'),
        spaceAfter=20,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    # Titre
    titre = Paragraph("<b>LISTE DES EMPLOYÉS</b>", style_titre)
    story.append(titre)
    story.append(Spacer(1, 0.5*cm))
    
    # Tableau
    data = [['Nom Complet', 'Poste', 'Département', 'Salaire', 'Ancienneté']]
    
    for emp in employes:
        data.append([
            emp.nom_complet,
            emp.get_type_poste_display(),
            str(emp.departement) if emp.departement else '—',
            f"{emp.salaire:,.0f} MAD",
            emp.get_anciennete_str()
        ])
    
    table = Table(data, colWidths=[4*cm, 3.5*cm, 3.5*cm, 3*cm, 3*cm])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
    ]))
    
    story.append(table)
    
    # Footer
    story.append(Spacer(1, 1*cm))
    footer_text = f"Total: {len(employes)} employé(s) - Document généré le {date.today().strftime('%d/%m/%Y')} - HR Manager"
    footer = Paragraph(footer_text, ParagraphStyle(
        'Footer',
        parent=styles['Normal'],
        fontSize=9,
        textColor=colors.grey,
        alignment=TA_CENTER
    ))
    story.append(footer)
    
    doc.build(story)
    buffer.seek(0)
    
    return buffer