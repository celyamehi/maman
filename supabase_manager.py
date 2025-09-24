from supabase import create_client, Client
from typing import List, Dict, Optional
import pandas as pd
from datetime import datetime
from config import SUPABASE_URL, SUPABASE_KEY

class SupabaseManager:
    def __init__(self):
        self.supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
    
    def create_tables(self):
        """Créer les tables nécessaires dans Supabase"""
        try:
            # Cette fonction devrait être exécutée via les migrations Supabase
            # Pour l'instant, nous définissons la structure des tables
            
            tables_sql = """
            -- Table des demandes de réparation
            CREATE TABLE IF NOT EXISTS repair_requests (
                id SERIAL PRIMARY KEY,
                request_number VARCHAR(50) UNIQUE NOT NULL,
                requester_name VARCHAR(100) NOT NULL,
                inventory_number VARCHAR(50) NOT NULL,
                equipment_type VARCHAR(50) NOT NULL,
                priority VARCHAR(20) NOT NULL,
                status VARCHAR(30) NOT NULL DEFAULT 'En attente',
                problem_description TEXT,
                total_cost DECIMAL(10,2) DEFAULT 0,
                total_time_minutes INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT NOW(),
                updated_at TIMESTAMP DEFAULT NOW()
            );
            
            -- Table des pièces utilisées
            CREATE TABLE IF NOT EXISTS repair_parts (
                id SERIAL PRIMARY KEY,
                request_id INTEGER REFERENCES repair_requests(id) ON DELETE CASCADE,
                part_name VARCHAR(100) NOT NULL,
                unit_price DECIMAL(10,2) NOT NULL,
                quantity INTEGER NOT NULL,
                total_price DECIMAL(10,2) NOT NULL,
                created_at TIMESTAMP DEFAULT NOW()
            );
            
            -- Table des temps de travail
            CREATE TABLE IF NOT EXISTS work_time (
                id SERIAL PRIMARY KEY,
                request_id INTEGER REFERENCES repair_requests(id) ON DELETE CASCADE,
                hours INTEGER NOT NULL,
                minutes INTEGER NOT NULL,
                total_minutes INTEGER NOT NULL,
                work_date DATE DEFAULT CURRENT_DATE,
                created_at TIMESTAMP DEFAULT NOW()
            );
            """
            
            return True
        except Exception as e:
            print(f"Erreur lors de la création des tables: {e}")
            return False
    
    def create_request(self, request_data: Dict) -> Optional[int]:
        """Créer une nouvelle demande de réparation"""
        try:
            # Préparer les données pour l'insertion
            request_record = {
                'request_number': request_data['request_number'],
                'requester_name': request_data['requester_name'],
                'inventory_number': request_data['inventory_number'],
                'equipment_type': request_data['equipment_type'],
                'priority': request_data['priority'],
                'status': request_data['status'],
                'problem_description': request_data.get('problem_description', ''),
                'total_cost': request_data.get('total_cost', 0),
                'total_time_minutes': request_data.get('total_time_minutes', 0)
            }
            
            # Insérer la demande
            result = self.supabase.table('repair_requests').insert(request_record).execute()
            
            if result.data:
                request_id = result.data[0]['id']
                
                # Ajouter les pièces si elles existent
                if 'parts' in request_data and request_data['parts']:
                    self.add_parts_to_request(request_id, request_data['parts'])
                
                # Ajouter le temps de travail si spécifié
                if 'work_time' in request_data and request_data['work_time']:
                    self.add_work_time(request_id, request_data['work_time'])
                
                return request_id
            
            return None
            
        except Exception as e:
            print(f"Erreur lors de la création de la demande: {e}")
            return None
    
    def add_parts_to_request(self, request_id: int, parts: List[Dict]) -> bool:
        """Ajouter des pièces à une demande"""
        try:
            parts_records = []
            for part in parts:
                parts_records.append({
                    'request_id': request_id,
                    'part_name': part['name'],
                    'unit_price': part['unit_price'],
                    'quantity': part['quantity'],
                    'total_price': part['total_price']
                })
            
            result = self.supabase.table('repair_parts').insert(parts_records).execute()
            return len(result.data) > 0
            
        except Exception as e:
            print(f"Erreur lors de l'ajout des pièces: {e}")
            return False
    
    def add_work_time(self, request_id: int, work_time: Dict) -> bool:
        """Ajouter du temps de travail à une demande"""
        try:
            work_record = {
                'request_id': request_id,
                'hours': work_time['hours'],
                'minutes': work_time['minutes'],
                'total_minutes': work_time['total_minutes']
            }
            
            result = self.supabase.table('work_time').insert(work_record).execute()
            return len(result.data) > 0
            
        except Exception as e:
            print(f"Erreur lors de l'ajout du temps de travail: {e}")
            return False
    
    def get_all_requests(self) -> pd.DataFrame:
        """Récupérer toutes les demandes"""
        try:
            result = self.supabase.table('repair_requests').select('*').execute()
            
            if result.data:
                df = pd.DataFrame(result.data)
                df['created_at'] = pd.to_datetime(df['created_at'])
                return df
            else:
                return pd.DataFrame()
                
        except Exception as e:
            print(f"Erreur lors de la récupération des demandes: {e}")
            return pd.DataFrame()
    
    def get_request_by_id(self, request_id: int) -> Optional[Dict]:
        """Récupérer une demande par son ID"""
        try:
            # Récupérer la demande
            request_result = self.supabase.table('repair_requests').select('*').eq('id', request_id).execute()
            
            if not request_result.data:
                return None
            
            request_data = request_result.data[0]
            
            # Récupérer les pièces
            parts_result = self.supabase.table('repair_parts').select('*').eq('request_id', request_id).execute()
            request_data['parts'] = parts_result.data if parts_result.data else []
            
            # Récupérer le temps de travail
            time_result = self.supabase.table('work_time').select('*').eq('request_id', request_id).execute()
            request_data['work_time'] = time_result.data if time_result.data else []
            
            return request_data
            
        except Exception as e:
            print(f"Erreur lors de la récupération de la demande: {e}")
            return None
    
    def update_request_status(self, request_id: int, new_status: str) -> bool:
        """Mettre à jour le statut d'une demande"""
        try:
            result = self.supabase.table('repair_requests').update({
                'status': new_status,
                'updated_at': datetime.now().isoformat()
            }).eq('id', request_id).execute()
            
            return len(result.data) > 0
            
        except Exception as e:
            print(f"Erreur lors de la mise à jour du statut: {e}")
            return False
    
    def get_dashboard_stats(self) -> Dict:
        """Récupérer les statistiques pour le tableau de bord"""
        try:
            # Compter les demandes par statut
            total_result = self.supabase.table('repair_requests').select('id', count='exact').execute()
            total_requests = total_result.count if total_result.count else 0
            
            pending_result = self.supabase.table('repair_requests').select('id', count='exact').eq('status', 'En attente').execute()
            pending_requests = pending_result.count if pending_result.count else 0
            
            in_progress_result = self.supabase.table('repair_requests').select('id', count='exact').eq('status', 'En cours').execute()
            in_progress_requests = in_progress_result.count if in_progress_result.count else 0
            
            completed_result = self.supabase.table('repair_requests').select('id', count='exact').eq('status', 'Terminé').execute()
            completed_requests = completed_result.count if completed_result.count else 0
            
            # Calculer le coût total
            cost_result = self.supabase.table('repair_requests').select('total_cost').execute()
            total_cost = sum(float(row['total_cost']) for row in cost_result.data) if cost_result.data else 0
            
            # Calculer le temps moyen
            time_result = self.supabase.table('repair_requests').select('total_time_minutes').execute()
            total_time = sum(int(row['total_time_minutes']) for row in time_result.data) if time_result.data else 0
            avg_time = total_time / total_requests if total_requests > 0 else 0
            
            return {
                'total_requests': total_requests,
                'pending_requests': pending_requests,
                'in_progress_requests': in_progress_requests,
                'completed_requests': completed_requests,
                'total_cost': total_cost,
                'average_time_hours': round(avg_time / 60, 1) if avg_time > 0 else 0
            }
            
        except Exception as e:
            print(f"Erreur lors de la récupération des statistiques: {e}")
            return {
                'total_requests': 0,
                'pending_requests': 0,
                'in_progress_requests': 0,
                'completed_requests': 0,
                'total_cost': 0,
                'average_time_hours': 0
            }
    
    def search_requests(self, search_term: str, status_filter: str = None, priority_filter: str = None) -> pd.DataFrame:
        """Rechercher des demandes avec filtres"""
        try:
            query = self.supabase.table('repair_requests').select('*')
            
            # Appliquer les filtres
            if status_filter and status_filter != "Tous":
                query = query.eq('status', status_filter)
            
            if priority_filter and priority_filter != "Toutes":
                query = query.eq('priority', priority_filter)
            
            result = query.execute()
            
            if result.data:
                df = pd.DataFrame(result.data)
                
                # Filtrer par terme de recherche si spécifié
                if search_term:
                    mask = df.apply(lambda row: search_term.lower() in ' '.join(row.astype(str)).lower(), axis=1)
                    df = df[mask]
                
                df['created_at'] = pd.to_datetime(df['created_at'])
                return df
            else:
                return pd.DataFrame()
                
        except Exception as e:
            print(f"Erreur lors de la recherche: {e}")
            return pd.DataFrame()
    
    def update_request(self, request_id: int, update_data: Dict) -> bool:
        """Mettre à jour une demande de réparation"""
        try:
            # Ajouter la date de mise à jour
            update_data['updated_at'] = datetime.now().isoformat()
            
            result = self.supabase.table('repair_requests').update(update_data).eq('id', request_id).execute()
            
            return len(result.data) > 0
            
        except Exception as e:
            print(f"Erreur lors de la mise à jour de la demande: {e}")
            return False
    
    def delete_request(self, request_id: int) -> bool:
        """Supprimer une demande de réparation et ses données associées"""
        try:
            # Supprimer d'abord les pièces associées
            self.supabase.table('repair_parts').delete().eq('request_id', request_id).execute()
            
            # Supprimer les temps de travail associés
            self.supabase.table('work_time').delete().eq('request_id', request_id).execute()
            
            # Supprimer la demande principale
            result = self.supabase.table('repair_requests').delete().eq('id', request_id).execute()
            
            return len(result.data) > 0
            
        except Exception as e:
            print(f"Erreur lors de la suppression de la demande: {e}")
            return False
    
    def get_requests_by_status(self, status: str) -> pd.DataFrame:
        """Récupérer les demandes par statut"""
        try:
            result = self.supabase.table('repair_requests').select('*').eq('status', status).execute()
            
            if result.data:
                df = pd.DataFrame(result.data)
                df['created_at'] = pd.to_datetime(df['created_at'])
                return df
            else:
                return pd.DataFrame()
                
        except Exception as e:
            print(f"Erreur lors de la récupération des demandes par statut: {e}")
            return pd.DataFrame()
    
    def get_requests_by_date_range(self, start_date: datetime, end_date: datetime) -> pd.DataFrame:
        """Récupérer les demandes dans une plage de dates"""
        try:
            result = self.supabase.table('repair_requests').select('*').gte('created_at', start_date.isoformat()).lte('created_at', end_date.isoformat()).execute()
            
            if result.data:
                df = pd.DataFrame(result.data)
                df['created_at'] = pd.to_datetime(df['created_at'])
                return df
            else:
                return pd.DataFrame()
                
        except Exception as e:
            print(f"Erreur lors de la récupération des demandes par date: {e}")
            return pd.DataFrame()
    
    def get_parts_for_request(self, request_id: int) -> List[Dict]:
        """Récupérer les pièces pour une demande spécifique"""
        try:
            result = self.supabase.table('repair_parts').select('*').eq('request_id', request_id).execute()
            return result.data if result.data else []
            
        except Exception as e:
            print(f"Erreur lors de la récupération des pièces: {e}")
            return []
    
    def get_work_time_for_request(self, request_id: int) -> List[Dict]:
        """Récupérer les temps de travail pour une demande spécifique"""
        try:
            result = self.supabase.table('work_time').select('*').eq('request_id', request_id).execute()
            return result.data if result.data else []
            
        except Exception as e:
            print(f"Erreur lors de la récupération des temps de travail: {e}")
            return []
    
    def get_distinct_values(self, table: str, column: str) -> List[str]:
        """Récupérer les valeurs distinctes d'une colonne"""
        try:
            result = self.supabase.table(table).select(column).execute()
            if result.data:
                values = list(set(row[column] for row in result.data if row[column]))
                return sorted(values)
            return []
            
        except Exception as e:
            print(f"Erreur lors de la récupération des valeurs distinctes: {e}")
            return []
    
    def get_equipment_types(self) -> List[str]:
        """Récupérer les types d'équipement utilisés"""
        db_types = self.get_distinct_values('repair_requests', 'equipment_type')
        # Types par défaut si la base est vide
        default_types = ["Ordinateur", "Imprimante", "Serveur", "Équipement réseau", "Autre"]
        # Combiner et dédupliquer
        all_types = list(set(db_types + default_types))
        return sorted(all_types)
    
    def get_priorities(self) -> List[str]:
        """Récupérer les priorités utilisées"""
        db_priorities = self.get_distinct_values('repair_requests', 'priority')
        # Priorités par défaut
        default_priorities = ["Faible", "Normale", "Élevée", "Critique"]
        all_priorities = list(set(db_priorities + default_priorities))
        # Trier selon l'ordre logique
        priority_order = ["Faible", "Normale", "Élevée", "Critique"]
        sorted_priorities = [p for p in priority_order if p in all_priorities]
        # Ajouter les priorités non standard à la fin
        for p in all_priorities:
            if p not in sorted_priorities:
                sorted_priorities.append(p)
        return sorted_priorities
    
    def get_statuses(self) -> List[str]:
        """Récupérer les statuts utilisés"""
        db_statuses = self.get_distinct_values('repair_requests', 'status')
        # Statuts par défaut
        default_statuses = ["En attente", "En cours", "En attente de pièces", "Terminé"]
        all_statuses = list(set(db_statuses + default_statuses))
        # Trier selon l'ordre logique
        status_order = ["En attente", "En cours", "En attente de pièces", "Terminé"]
        sorted_statuses = [s for s in status_order if s in all_statuses]
        # Ajouter les statuts non standard à la fin
        for s in all_statuses:
            if s not in sorted_statuses:
                sorted_statuses.append(s)
        return sorted_statuses
