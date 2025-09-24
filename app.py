import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go
from supabase_manager import SupabaseManager
import os
import json
from typing import List, Dict, Optional
import time
import logging
from dotenv import load_dotenv
import sys
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
import io
import base64

# Load environment variables
load_dotenv()

# Configure logging for production
logging.basicConfig(
    level=getattr(logging, os.getenv('LOG_LEVEL', 'WARNING')),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/app.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# Production configuration
ENVIRONMENT = os.getenv('ENVIRONMENT', 'development')
DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'

# Create logs directory if it doesn't exist
os.makedirs('logs', exist_ok=True)

# Helper function to generate PDF
def generate_pdf_report(data, title="Rapport", filename="rapport.pdf"):
    """
    Generate a PDF report from dataframe data
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    
    # Styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        spaceAfter=30,
        alignment=TA_CENTER,
        textColor=colors.darkblue
    )
    
    # Content
    story = []
    
    # Title
    story.append(Paragraph(title, title_style))
    story.append(Spacer(1, 12))
    
    # Date
    date_str = f"Généré le {datetime.now().strftime('%d/%m/%Y à %H:%M')}"
    story.append(Paragraph(date_str, styles['Normal']))
    story.append(Spacer(1, 20))
    
    if not data.empty:
        # Prepare table data
        table_data = [list(data.columns)]
        for _, row in data.iterrows():
            table_data.append([str(val) for val in row.values])
        
        # Create table
        table = Table(table_data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(table)
    else:
        story.append(Paragraph("Aucune donnée à afficher", styles['Normal']))
    
    # Build PDF
    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()

# Helper function for edit form
def show_edit_form(request_data, supabase_manager):
    """
    Display edit form for a request
    """
    st.markdown("### ✏️ Modifier la demande")
    
    # Récupérer les options dynamiques
    equipment_types = supabase_manager.get_equipment_types()
    priorities = supabase_manager.get_priorities()
    statuses = supabase_manager.get_statuses()
    
    with st.form("edit_request_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            requester_name = st.text_input("Nom du demandeur", value=request_data.get('requester_name', ''))
            inventory_number = st.text_input("Numéro d'inventaire", value=request_data.get('inventory_number', ''))
            current_equipment = request_data.get('equipment_type', '')
            equipment_index = equipment_types.index(current_equipment) if current_equipment in equipment_types else 0
            equipment_type = st.selectbox(
                "Type de matériel", 
                equipment_types,
                index=equipment_index
            )
        
        with col2:
            current_priority = request_data.get('priority', '')
            priority_index = priorities.index(current_priority) if current_priority in priorities else 0
            priority = st.selectbox(
                "Priorité", 
                priorities,
                index=priority_index
            )
            current_status = request_data.get('status', '')
            status_index = statuses.index(current_status) if current_status in statuses else 0
            status = st.selectbox(
                "Statut", 
                statuses,
                index=status_index
            )
        
        problem_description = st.text_area(
            "Description du problème", 
            value=request_data.get('problem_description', '')
        )
        
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.form_submit_button("💾 Sauvegarder", use_container_width=True):
                updated_data = {
                    'requester_name': requester_name,
                    'inventory_number': inventory_number,
                    'equipment_type': equipment_type,
                    'priority': priority,
                    'status': status,
                    'problem_description': problem_description
                }
                
                success = supabase_manager.update_request(request_data['id'], updated_data)
                if success:
                    st.success("✅ Demande mise à jour avec succès !")
                    st.session_state.edit_mode = False
                    st.rerun()
                else:
                    st.error("❌ Erreur lors de la mise à jour")
        
        with col2:
            if st.form_submit_button("❌ Annuler", use_container_width=True):
                st.session_state.edit_mode = False
                st.rerun()
        
        with col3:
            if st.form_submit_button("🗑️ Supprimer", use_container_width=True):
                if st.session_state.get('confirm_delete', False):
                    success = supabase_manager.delete_request(request_data['id'])
                    if success:
                        st.success("✅ Demande supprimée avec succès !")
                        st.session_state.edit_mode = False
                        st.session_state.confirm_delete = False
                        st.rerun()
                    else:
                        st.error("❌ Erreur lors de la suppression")
                else:
                    st.session_state.confirm_delete = True
                    st.warning("⚠️ Cliquez à nouveau pour confirmer la suppression")

# Configuration de la page
st.set_page_config(
    page_title="Suivi Réparations IT",
    page_icon="🔧",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Security headers and production optimizations
if ENVIRONMENT == 'production':
    # Disable debug features in production
    st.markdown("""
    <script>
    // Disable right-click context menu
    document.addEventListener('contextmenu', function(e) {
        e.preventDefault();
    });
    
    // Disable F12 developer tools
    document.addEventListener('keydown', function(e) {
        if (e.key === 'F12' || 
            (e.ctrlKey && e.shiftKey && e.key === 'I') ||
            (e.ctrlKey && e.shiftKey && e.key === 'C') ||
            (e.ctrlKey && e.key === 'u')) {
            e.preventDefault();
        }
    });
    </script>
    """, unsafe_allow_html=True)

# Style CSS pour l'interface Apple avec couleurs pastel
st.markdown("""
<style>
    /* Police Apple-like */
    @import url('https://fonts.googleapis.com/css2?family=SF+Pro+Display:wght@300;400;500;600;700&display=swap');
    
    /* Variables de couleurs pastel */
    :root {
        --primary-pastel: #E8F4FD;
        --secondary-pastel: #F0F8FF;
        --accent-pastel: #FFE4E1;
        --success-pastel: #E8F5E8;
        --warning-pastel: #FFF8DC;
        --text-primary: #2C3E50;
        --text-secondary: #7F8C8D;
        --border-pastel: #D5E8F7;
        --shadow-pastel: rgba(0,0,0,0.1);
    }
    
    /* Style général */
    .main {
        font-family: 'SF Pro Display', -apple-system, BlinkMacSystemFont, sans-serif;
        background: linear-gradient(135deg, var(--primary-pastel) 0%, var(--secondary-pastel) 100%);
        min-height: 100vh;
    }
    
    /* Header personnalisé */
    .custom-header {
        background: rgba(255, 255, 255, 0.9);
        backdrop-filter: blur(20px);
        border-radius: 20px;
        padding: 2rem;
        margin-bottom: 2rem;
        box-shadow: 0 8px 32px var(--shadow-pastel);
        border: 1px solid var(--border-pastel);
    }
    
    .custom-header h1 {
        color: var(--text-primary);
        font-weight: 600;
        font-size: 2.5rem;
        margin: 0;
        text-align: center;
    }
    
    .custom-header p {
        color: var(--text-secondary);
        text-align: center;
        margin: 0.5rem 0 0 0;
        font-size: 1.1rem;
    }
    
    /* Cards avec style Apple */
    .custom-card {
        background: rgba(255, 255, 255, 0.95);
        backdrop-filter: blur(20px);
        border-radius: 16px;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 4px 20px var(--shadow-pastel);
        border: 1px solid var(--border-pastel);
        transition: all 0.3s ease;
    }
    
    .custom-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 30px var(--shadow-pastel);
    }
    
    /* Boutons avec style Apple */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 12px;
        padding: 0.75rem 2rem;
        font-weight: 500;
        font-family: 'SF Pro Display', sans-serif;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4);
    }
    
    /* Inputs avec style Apple */
    .stTextInput > div > div > input,
    .stSelectbox > div > div > select,
    .stTextArea > div > div > textarea {
        border-radius: 12px;
        border: 2px solid var(--border-pastel);
        padding: 0.75rem;
        font-family: 'SF Pro Display', sans-serif;
        transition: all 0.3s ease;
    }
    
    .stTextInput > div > div > input:focus,
    .stSelectbox > div > div > select:focus,
    .stTextArea > div > div > textarea:focus {
        border-color: #667eea;
        box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
    }
    
    /* Sidebar */
    .css-1d391kg {
        background: rgba(255, 255, 255, 0.9);
        backdrop-filter: blur(20px);
    }
    
    /* Métriques avec style Apple */
    .metric-card {
        background: rgba(255, 255, 255, 0.9);
        backdrop-filter: blur(20px);
        border-radius: 16px;
        padding: 1.5rem;
        text-align: center;
        box-shadow: 0 4px 20px var(--shadow-pastel);
        border: 1px solid var(--border-pastel);
        margin: 0.5rem;
    }
    
    .metric-value {
        font-size: 2rem;
        font-weight: 600;
        color: var(--text-primary);
        margin-bottom: 0.5rem;
    }
    
    .metric-label {
        color: var(--text-secondary);
        font-size: 0.9rem;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    /* Alertes */
    .alert-success {
        background: var(--success-pastel);
        border: 1px solid #4CAF50;
        border-radius: 12px;
        padding: 1rem;
        margin: 1rem 0;
    }
    
    .alert-warning {
        background: var(--warning-pastel);
        border: 1px solid #FF9800;
        border-radius: 12px;
        padding: 1rem;
        margin: 1rem 0;
    }
    
    /* Tableau avec style Apple */
    .dataframe {
        border-radius: 12px;
        overflow: hidden;
        box-shadow: 0 4px 20px var(--shadow-pastel);
    }
    
    /* Animations */
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    .fade-in {
        animation: fadeIn 0.6s ease-out;
    }
</style>
""", unsafe_allow_html=True)

# Initialisation de Supabase avec gestion d'erreur améliorée
@st.cache_resource
def init_supabase():
    try:
        supabase_manager = SupabaseManager()
        logger.info("Supabase connection initialized successfully")
        return supabase_manager
    except Exception as e:
        error_msg = f"Erreur de connexion à Supabase: {e}"
        logger.error(error_msg)
        if DEBUG:
            st.error(error_msg)
        else:
            st.error("Service temporairement indisponible. Veuillez réessayer plus tard.")
        return None

# Fonction pour créer les tables si elles n'existent pas
def init_database(supabase):
    try:
        # Cette fonction sera appelée pour initialiser les tables
        # Dans un vrai projet, vous utiliseriez les migrations Supabase
        pass
    except Exception as e:
        st.error(f"Erreur d'initialisation de la base de données: {e}")

# Interface principale
def main():
    # Header personnalisé
    st.markdown("""
    <div class="custom-header fade-in">
        <h1>🔧 Suivi Réparations IT</h1>
        <p>Système automatisé de gestion des demandes de réparation</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Initialisation de Supabase
    supabase_manager = init_supabase()
    if not supabase_manager:
        st.error("Impossible de se connecter à Supabase. Vérifiez votre configuration.")
        return
    
    # Sidebar pour la navigation
    with st.sidebar:
        st.markdown("### 📋 Navigation")
        page = st.selectbox(
            "Choisir une section",
            ["🏠 Tableau de bord", "➕ Nouvelle demande", "📋 Liste des demandes", "📊 Rapports", "⚙️ Configuration"]
        )
    
    # Navigation entre les pages
    if page == "🏠 Tableau de bord":
        dashboard_page(supabase_manager)
    elif page == "➕ Nouvelle demande":
        new_request_page(supabase_manager)
    elif page == "📋 Liste des demandes":
        requests_list_page(supabase_manager)
    elif page == "📊 Rapports":
        reports_page(supabase_manager)
    elif page == "⚙️ Configuration":
        config_page(supabase_manager)

# Page tableau de bord
def dashboard_page(supabase_manager):
    st.markdown("## 📊 Tableau de bord")
    
    # Récupérer les statistiques depuis Supabase
    stats = supabase_manager.get_dashboard_stats()
    
    # Métriques principales
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{stats['in_progress_requests']}</div>
            <div class="metric-label">Demandes en cours</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{stats['completed_requests']}</div>
            <div class="metric-label">Demandes terminées</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">€{stats['total_cost']:.2f}</div>
            <div class="metric-label">Coût total</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{stats['average_time_hours']}h</div>
            <div class="metric-label">Temps moyen</div>
        </div>
        """, unsafe_allow_html=True)
    
    # Graphiques
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 📈 Évolution des demandes")
        # Graphique d'évolution basé sur les vraies données
        
        # Récupérer les demandes des 30 derniers jours
        all_requests = supabase_manager.get_all_requests()
        
        if not all_requests.empty:
            # Créer un graphique d'évolution basé sur les dates de création
            all_requests['created_date'] = pd.to_datetime(all_requests['created_at']).dt.date
            daily_counts = all_requests.groupby('created_date').size().reset_index(name='count')
            
            # Compléter les dates manquantes avec 0
            date_range = pd.date_range(
                start=daily_counts['created_date'].min() if len(daily_counts) > 0 else datetime.now().date() - timedelta(days=30),
                end=daily_counts['created_date'].max() if len(daily_counts) > 0 else datetime.now().date(),
                freq='D'
            )
            
            complete_dates = pd.DataFrame({'created_date': date_range.date})
            daily_counts = complete_dates.merge(daily_counts, on='created_date', how='left').fillna(0)
            
            if len(daily_counts) > 0:
                fig = px.line(
                    daily_counts, 
                    x='created_date', 
                    y='count',
                    title="Demandes par jour",
                    color_discrete_sequence=['#667eea']
                )
                fig.update_layout(
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font_family="SF Pro Display",
                    xaxis_title="Date",
                    yaxis_title="Nombre de demandes"
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("Pas encore de données pour le graphique d'évolution")
        else:
            st.info("Aucune demande pour afficher l'évolution")
    
    with col2:
        st.markdown("### 🏷️ Répartition par type")
        # Graphique en secteurs basé sur les vraies données
        
        if not all_requests.empty:
            # Compter les demandes par type d'équipement
            type_counts = all_requests['equipment_type'].value_counts()
            
            if len(type_counts) > 0:
                fig = px.pie(
                    values=type_counts.values, 
                    names=type_counts.index,
                    title="Types de matériel",
                    color_discrete_sequence=['#E8F4FD', '#F0F8FF', '#FFE4E1', '#E8F5E8', '#FFF8DC']
                )
                fig.update_layout(
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font_family="SF Pro Display"
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("Pas de données pour la répartition par type")
        else:
            st.info("Aucune demande pour afficher la répartition")

# Page nouvelle demande
def new_request_page(supabase_manager):
    st.markdown("## ➕ Nouvelle demande de réparation")
    
    # Récupérer les options dynamiques
    equipment_types = supabase_manager.get_equipment_types()
    priorities = supabase_manager.get_priorities()
    statuses = supabase_manager.get_statuses()
    
    with st.form("new_request_form"):
        st.markdown("### 📝 Informations de base")
        
        col1, col2 = st.columns(2)
        
        with col1:
            request_number = st.text_input("Numéro de demande", value=f"REQ-{datetime.now().strftime('%Y%m%d%H%M%S')}")
            requester_name = st.text_input("Nom du demandeur *", placeholder="Nom complet")
            inventory_number = st.text_input("Numéro d'inventaire *", placeholder="Ex: INV-2024-001")
        
        with col2:
            equipment_type = st.selectbox("Type de matériel", equipment_types)
            priority = st.selectbox("Priorité", priorities, index=priorities.index("Normale") if "Normale" in priorities else 0)
            status = st.selectbox("Statut", statuses, index=statuses.index("En attente") if "En attente" in statuses else 0)
        
        problem_description = st.text_area("Description du problème", placeholder="Décrivez le problème rencontré...")
        
        st.markdown("### 🔧 Pièces utilisées")
        
        # Gestion dynamique des pièces
        if 'parts' not in st.session_state:
            st.session_state.parts = []
        
        col1, col2, col3, col4 = st.columns([3, 2, 2, 1])
        
        with col1:
            part_name = st.text_input("Nom de la pièce", key="part_name")
        with col2:
            unit_price = st.number_input("Prix unitaire (€)", min_value=0.0, step=0.01, key="unit_price")
        with col3:
            quantity = st.number_input("Quantité", min_value=1, step=1, key="quantity")
        with col4:
            st.markdown("<br>", unsafe_allow_html=True)
            if st.form_submit_button("➕", help="Ajouter la pièce"):
                if part_name and unit_price > 0 and quantity > 0:
                    total_price = unit_price * quantity
                    st.session_state.parts.append({
                        'name': part_name,
                        'unit_price': unit_price,
                        'quantity': quantity,
                        'total_price': total_price
                    })
                    st.rerun()
        
        # Affichage des pièces ajoutées
        if st.session_state.parts:
            st.markdown("#### Pièces ajoutées :")
            parts_df = pd.DataFrame(st.session_state.parts)
            st.dataframe(parts_df, use_container_width=True)
            
            total_parts_cost = sum(part['total_price'] for part in st.session_state.parts)
            st.markdown(f"**💰 Coût total des pièces : €{total_parts_cost:.2f}**")
        
        st.markdown("### ⏱️ Temps de préparation")
        
        col1, col2 = st.columns(2)
        with col1:
            hours = st.number_input("Heures", min_value=0, max_value=24, value=0)
        with col2:
            minutes = st.number_input("Minutes", min_value=0, max_value=59, value=0)
        
        total_time_minutes = hours * 60 + minutes
        
        # Bouton de soumission
        col1, col2, col3 = st.columns([1, 1, 1])
        with col2:
            submitted = st.form_submit_button("💾 Enregistrer la demande", use_container_width=True)
        
        if submitted:
            if requester_name and inventory_number:
                # Préparer les données pour Supabase
                request_data = {
                    'request_number': request_number,
                    'requester_name': requester_name,
                    'inventory_number': inventory_number,
                    'equipment_type': equipment_type,
                    'priority': priority,
                    'status': status,
                    'problem_description': problem_description,
                    'total_cost': sum(part['total_price'] for part in st.session_state.parts),
                    'total_time_minutes': total_time_minutes,
                    'parts': st.session_state.parts,
                    'work_time': {
                        'hours': hours,
                        'minutes': minutes,
                        'total_minutes': total_time_minutes
                    }
                }
                
                # Sauvegarder en base
                request_id = supabase_manager.create_request(request_data)
                
                if request_id:
                    st.success("✅ Demande enregistrée avec succès !")
                    st.session_state.parts = []  # Reset des pièces
                    st.rerun()
                else:
                    st.error("❌ Erreur lors de l'enregistrement de la demande")
            else:
                st.error("❌ Veuillez remplir tous les champs obligatoires")

# Page liste des demandes
def requests_list_page(supabase_manager):
    st.markdown("## 📋 Liste des demandes")
    
    # Initialize session state
    if 'edit_mode' not in st.session_state:
        st.session_state.edit_mode = False
    if 'selected_request_id' not in st.session_state:
        st.session_state.selected_request_id = None
    
    # Récupérer les options dynamiques pour les filtres
    statuses = supabase_manager.get_statuses()
    priorities = supabase_manager.get_priorities()
    
    # Filtres
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        status_options = ["Tous"] + statuses
        status_filter = st.selectbox("Filtrer par statut", status_options)
    with col2:
        priority_options = ["Toutes"] + priorities
        priority_filter = st.selectbox("Filtrer par priorité", priority_options)
    with col3:
        search_term = st.text_input("Rechercher", placeholder="Nom, numéro...")
    with col4:
        if st.button("🔄 Actualiser"):
            st.rerun()
    
    # Récupérer les données depuis Supabase
    df = supabase_manager.search_requests(search_term, status_filter, priority_filter)
    
    if df.empty:
        st.info("Aucune demande trouvée avec ces critères.")
    else:
        # Show edit form if in edit mode
        if st.session_state.edit_mode and st.session_state.selected_request_id:
            request_data = df[df['id'] == st.session_state.selected_request_id].iloc[0].to_dict()
            show_edit_form(request_data, supabase_manager)
            st.markdown("---")
        
        # Formater les données pour l'affichage
        display_df = df[['id', 'request_number', 'requester_name', 'equipment_type', 'status', 'priority', 'total_cost', 'total_time_minutes', 'created_at']].copy()
        display_df.columns = ['ID', 'Numéro', 'Demandeur', 'Matériel', 'Statut', 'Priorité', 'Coût (€)', 'Temps (min)', 'Date']
        
        # Convertir le temps en format lisible
        display_df['Temps'] = display_df['Temps (min)'].apply(lambda x: f"{x//60}h{x%60:02d}" if x > 0 else "0h00")
        display_df['Date'] = pd.to_datetime(display_df['Date']).dt.strftime('%Y-%m-%d')
        
        # Supprimer les colonnes non nécessaires pour l'affichage
        display_for_table = display_df.drop(['ID', 'Temps (min)'], axis=1)
        
        # Afficher le tableau avec sélection
        st.markdown("### 📊 Données")
        
        # Selectbox pour choisir une demande
        selected_row = st.selectbox(
            "Sélectionner une demande pour les actions",
            options=range(len(display_df)),
            format_func=lambda x: f"{display_df.iloc[x]['Numéro']} - {display_df.iloc[x]['Demandeur']}",
            key="selected_request"
        )
        
        st.dataframe(display_for_table, use_container_width=True)
        
        # Actions sur les demandes
        st.markdown("### 🔧 Actions sur la demande sélectionnée")
        
        selected_id = display_df.iloc[selected_row]['ID']
        selected_request_data = df[df['id'] == selected_id].iloc[0]
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            if st.button("📝 Modifier", use_container_width=True):
                st.session_state.edit_mode = True
                st.session_state.selected_request_id = selected_id
                st.rerun()
        
        with col2:
            if st.button("📄 Détails", use_container_width=True):
                with st.expander("📋 Détails de la demande", expanded=True):
                    st.markdown(f"**Numéro:** {selected_request_data['request_number']}")
                    st.markdown(f"**Demandeur:** {selected_request_data['requester_name']}")
                    st.markdown(f"**Inventaire:** {selected_request_data['inventory_number']}")
                    st.markdown(f"**Type:** {selected_request_data['equipment_type']}")
                    st.markdown(f"**Statut:** {selected_request_data['status']}")
                    st.markdown(f"**Priorité:** {selected_request_data['priority']}")
                    st.markdown(f"**Coût total:** €{selected_request_data['total_cost']:.2f}")
                    st.markdown(f"**Temps:** {selected_request_data['total_time_minutes']//60}h{selected_request_data['total_time_minutes']%60:02d}")
                    st.markdown(f"**Description:** {selected_request_data['problem_description']}")
        
        with col3:
            if st.button("🗑️ Supprimer", use_container_width=True):
                if st.session_state.get('confirm_delete_single', False):
                    success = supabase_manager.delete_request(selected_id)
                    if success:
                        st.success("✅ Demande supprimée avec succès !")
                        st.session_state.confirm_delete_single = False
                        st.rerun()
                    else:
                        st.error("❌ Erreur lors de la suppression")
                else:
                    st.session_state.confirm_delete_single = True
                    st.warning("⚠️ Cliquez à nouveau pour confirmer la suppression")
        
        with col4:
            # Export PDF de la demande sélectionnée
            if st.button("📄 PDF", use_container_width=True):
                single_request_df = df[df['id'] == selected_id][['request_number', 'requester_name', 'equipment_type', 'status', 'priority', 'total_cost', 'created_at']]
                single_request_df.columns = ['Numéro', 'Demandeur', 'Matériel', 'Statut', 'Priorité', 'Coût (€)', 'Date']
                
                pdf_data = generate_pdf_report(
                    single_request_df, 
                    f"Détail de la demande {selected_request_data['request_number']}",
                    f"demande_{selected_request_data['request_number']}.pdf"
                )
                
                st.download_button(
                    label="📥 Télécharger le PDF",
                    data=pdf_data,
                    file_name=f"demande_{selected_request_data['request_number']}_{datetime.now().strftime('%Y%m%d')}.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )
        
        # Export global
        st.markdown("### 📤 Export global")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("📊 Export Excel", use_container_width=True):
                csv = display_for_table.to_csv(index=False)
                st.download_button(
                    label="📊 Télécharger Excel (CSV)",
                    data=csv,
                    file_name=f"liste_demandes_{datetime.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv",
                    use_container_width=True
                )
        
        with col2:
            if st.button("📄 Export PDF complet", use_container_width=True):
                pdf_data = generate_pdf_report(
                    display_for_table, 
                    "Liste complète des demandes de réparation",
                    "liste_demandes_complete.pdf"
                )
                
                st.download_button(
                    label="📥 Télécharger PDF complet",
                    data=pdf_data,
                    file_name=f"liste_demandes_complete_{datetime.now().strftime('%Y%m%d')}.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )
        
        with col3:
            if st.button("🔄 Réinitialiser filtres", use_container_width=True):
                st.rerun()

# Page rapports
def reports_page(supabase_manager):
    st.markdown("## 📊 Rapports et analyses")
    
    # Récupérer toutes les demandes pour les analyses
    all_requests = supabase_manager.get_all_requests()
    
    if all_requests.empty:
        st.info("Aucune donnée disponible pour générer les rapports.")
        return
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 📈 Rapport mensuel")
        
        # Graphique des coûts mensuels
        all_requests['month'] = pd.to_datetime(all_requests['created_at']).dt.to_period('M')
        monthly_costs = all_requests.groupby('month')['total_cost'].sum().reset_index()
        monthly_costs['month_str'] = monthly_costs['month'].astype(str)
        
        if not monthly_costs.empty:
            fig = px.bar(
                monthly_costs, 
                x='month_str', 
                y='total_cost',
                title="Coûts mensuels",
                color_discrete_sequence=['#667eea']
            )
            fig.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font_family="SF Pro Display"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Pas de données pour le graphique mensuel")
    
    with col2:
        st.markdown("### ⏱️ Temps moyen par type")
        
        # Graphique des temps moyens par type d'équipement
        type_times = all_requests.groupby('equipment_type')['total_time_minutes'].mean().reset_index()
        type_times['hours'] = type_times['total_time_minutes'] / 60
        
        if not type_times.empty:
            fig = px.bar(
                type_times, 
                x='equipment_type', 
                y='hours',
                title="Temps moyen (heures)",
                color_discrete_sequence=['#E8F5E8']
            )
            fig.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font_family="SF Pro Display"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Pas de données pour le graphique des temps")
    
    # Boutons d'export
    st.markdown("### 📤 Exports")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("📄 Export PDF Rapport", use_container_width=True):
            # Créer un rapport synthétique pour le PDF
            summary_data = {
                'Métrique': [
                    'Demandes en cours',
                    'Demandes terminées', 
                    'Coût total (€)',
                    'Temps moyen (heures)',
                    'Total demandes'
                ],
                'Valeur': [
                    len(all_requests[all_requests['status'].isin(['En cours', 'En attente'])]),
                    len(all_requests[all_requests['status'] == 'Terminé']),
                    f"{all_requests['total_cost'].sum():.2f}",
                    f"{all_requests['total_time_minutes'].mean()/60:.1f}",
                    len(all_requests)
                ]
            }
            summary_df = pd.DataFrame(summary_data)
            
            pdf_data = generate_pdf_report(
                summary_df,
                "Rapport de synthèse - Réparations IT",
                "rapport_synthese.pdf"
            )
            
            st.download_button(
                label="📥 Télécharger Rapport PDF",
                data=pdf_data,
                file_name=f"rapport_synthese_{datetime.now().strftime('%Y%m%d')}.pdf",
                mime="application/pdf",
                use_container_width=True
            )
    
    with col2:
        if st.button("📊 Export Excel", use_container_width=True):
            # Export Excel simple
            csv = all_requests.to_csv(index=False)
            st.download_button(
                label="📊 Télécharger Excel",
                data=csv,
                file_name=f"rapport_reparations_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv",
                use_container_width=True
            )
    
    with col3:
        if st.button("📄 Export PDF Détaillé", use_container_width=True):
            # Export PDF avec toutes les données
            detailed_df = all_requests[['request_number', 'requester_name', 'equipment_type', 'status', 'priority', 'total_cost', 'total_time_minutes', 'created_at']].copy()
            detailed_df.columns = ['Numéro', 'Demandeur', 'Matériel', 'Statut', 'Priorité', 'Coût (€)', 'Temps (min)', 'Date']
            detailed_df['Temps (h)'] = (detailed_df['Temps (min)'] / 60).round(2)
            detailed_df = detailed_df.drop('Temps (min)', axis=1)
            detailed_df['Date'] = pd.to_datetime(detailed_df['Date']).dt.strftime('%Y-%m-%d')
            
            pdf_data = generate_pdf_report(
                detailed_df,
                "Rapport détaillé - Toutes les demandes",
                "rapport_detaille.pdf"
            )
            
            st.download_button(
                label="📥 Télécharger PDF Détaillé",
                data=pdf_data,
                file_name=f"rapport_detaille_{datetime.now().strftime('%Y%m%d')}.pdf",
                mime="application/pdf",
                use_container_width=True
            )
    
    with col4:
        if st.button("📈 Export CSV", use_container_width=True):
            csv = all_requests.to_csv(index=False)
            st.download_button(
                label="📈 Télécharger CSV",
                data=csv,
                file_name=f"rapport_reparations_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv",
                use_container_width=True
            )
    
    # Analyse par période
    st.markdown("### 📅 Analyse par période")
    col1, col2 = st.columns(2)
    
    with col1:
        date_range = st.selectbox(
            "Période d'analyse",
            ["7 derniers jours", "30 derniers jours", "3 derniers mois", "Année courante"]
        )
    
    with col2:
        if st.button("📄 Export PDF Période", use_container_width=True):
            # Filtrer par période
            now = datetime.now()
            if date_range == "7 derniers jours":
                start_date = now - timedelta(days=7)
            elif date_range == "30 derniers jours":
                start_date = now - timedelta(days=30)
            elif date_range == "3 derniers mois":
                start_date = now - timedelta(days=90)
            else:  # Année courante
                start_date = datetime(now.year, 1, 1)
            
            filtered_requests = all_requests[pd.to_datetime(all_requests['created_at']) >= start_date]
            
            if not filtered_requests.empty:
                period_df = filtered_requests[['request_number', 'requester_name', 'equipment_type', 'status', 'total_cost', 'created_at']].copy()
                period_df.columns = ['Numéro', 'Demandeur', 'Matériel', 'Statut', 'Coût (€)', 'Date']
                period_df['Date'] = pd.to_datetime(period_df['Date']).dt.strftime('%Y-%m-%d')
                
                pdf_data = generate_pdf_report(
                    period_df,
                    f"Rapport {date_range.lower()}",
                    f"rapport_{date_range.lower().replace(' ', '_')}.pdf"
                )
                
                st.download_button(
                    label="📥 Télécharger PDF Période",
                    data=pdf_data,
                    file_name=f"rapport_{date_range.lower().replace(' ', '_')}_{datetime.now().strftime('%Y%m%d')}.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )
            else:
                st.warning("Aucune donnée pour cette période")

# Page configuration
def config_page(supabase_manager):
    st.markdown("## ⚙️ Configuration")
    
    st.markdown("### 🔗 Configuration Supabase")
    
    with st.expander("Paramètres de connexion"):
        # Récupérer la configuration depuis les variables d'environnement
        supabase_url = os.getenv('SUPABASE_URL', 'Non configurée')
        supabase_key_preview = os.getenv('SUPABASE_KEY', 'Non configurée')
        
        # Masquer la clé pour des raisons de sécurité
        if supabase_key_preview != 'Non configurée' and len(supabase_key_preview) > 10:
            supabase_key_preview = supabase_key_preview[:10] + "..." + supabase_key_preview[-10:]
        
        st.info(f"URL Supabase configurée : {supabase_url}")
        st.info(f"Clé API Supabase : {supabase_key_preview}")
        
        if supabase_url == 'Non configurée' or os.getenv('SUPABASE_KEY') == 'Non configurée':
            st.warning("⚠️ Assurez-vous de configurer vos variables d'environnement dans le fichier .env")
        else:
            st.success("✅ Configuration Supabase détectée")
    
    st.markdown("### 🗄️ Base de données")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("🔄 Initialiser la base de données"):
            with st.spinner("Initialisation en cours..."):
                success = supabase_manager.create_tables()
                if success:
                    st.success("✅ Base de données initialisée avec succès !")
                else:
                    st.error("❌ Erreur lors de l'initialisation de la base de données")
    
    with col2:
        if st.button("📊 Statistiques de la base"):
            stats = supabase_manager.get_dashboard_stats()
            with st.expander("📈 Statistiques", expanded=True):
                st.metric("Total des demandes", stats['total_requests'])
                st.metric("Demandes en cours", stats['in_progress_requests'])
                st.metric("Demandes terminées", stats['completed_requests'])
                st.metric("Coût total", f"€{stats['total_cost']:.2f}")
    
    st.markdown("### 📈 Informations système")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Environnement**")
        env = os.getenv('ENVIRONMENT', 'development')
        debug = os.getenv('DEBUG', 'True')
        st.info(f"Mode : {env.capitalize()}")
        st.info(f"Debug : {'Activé' if debug.lower() == 'true' else 'Désactivé'}")
    
    with col2:
        st.markdown("**Données dynamiques**")
        equipment_types = supabase_manager.get_equipment_types()
        priorities = supabase_manager.get_priorities()
        statuses = supabase_manager.get_statuses()
        
        st.info(f"Types d'équipement : {len(equipment_types)}")
        st.info(f"Priorités : {len(priorities)}")
        st.info(f"Statuts : {len(statuses)}")
    
    # Affichage des valeurs dynamiques
    with st.expander("👁️ Voir les valeurs dynamiques"):
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("**Types d'équipement :**")
            for eq_type in equipment_types:
                st.write(f"- {eq_type}")
        
        with col2:
            st.markdown("**Priorités :**")
            for priority in priorities:
                st.write(f"- {priority}")
        
        with col3:
            st.markdown("**Statuts :**")
            for status in statuses:
                st.write(f"- {status}")

if __name__ == "__main__":
    main()
