-- Script d'initialisation de la base de données pour IT Repair Tracker
-- Version production sans données fictives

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
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Table des pièces utilisées
CREATE TABLE IF NOT EXISTS repair_parts (
    id SERIAL PRIMARY KEY,
    request_id INTEGER REFERENCES repair_requests(id) ON DELETE CASCADE,
    part_name VARCHAR(100) NOT NULL,
    unit_price DECIMAL(10,2) NOT NULL,
    quantity INTEGER NOT NULL,
    total_price DECIMAL(10,2) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Table des temps de travail
CREATE TABLE IF NOT EXISTS work_time (
    id SERIAL PRIMARY KEY,
    request_id INTEGER REFERENCES repair_requests(id) ON DELETE CASCADE,
    hours INTEGER NOT NULL,
    minutes INTEGER NOT NULL,
    total_minutes INTEGER NOT NULL,
    work_date DATE DEFAULT CURRENT_DATE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Index pour améliorer les performances
CREATE INDEX IF NOT EXISTS idx_repair_requests_status ON repair_requests(status);
CREATE INDEX IF NOT EXISTS idx_repair_requests_priority ON repair_requests(priority);
CREATE INDEX IF NOT EXISTS idx_repair_requests_equipment_type ON repair_requests(equipment_type);
CREATE INDEX IF NOT EXISTS idx_repair_requests_created_at ON repair_requests(created_at);
CREATE INDEX IF NOT EXISTS idx_repair_requests_requester_name ON repair_requests(requester_name);
CREATE INDEX IF NOT EXISTS idx_repair_parts_request_id ON repair_parts(request_id);
CREATE INDEX IF NOT EXISTS idx_work_time_request_id ON work_time(request_id);

-- Fonction pour mettre à jour automatiquement updated_at
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Trigger pour mettre à jour automatiquement updated_at
DROP TRIGGER IF EXISTS update_repair_requests_updated_at ON repair_requests;
CREATE TRIGGER update_repair_requests_updated_at 
    BEFORE UPDATE ON repair_requests 
    FOR EACH ROW 
    EXECUTE FUNCTION update_updated_at_column();

-- Commentaires pour la documentation
COMMENT ON TABLE repair_requests IS 'Table principale des demandes de réparation';
COMMENT ON COLUMN repair_requests.request_number IS 'Numéro unique de la demande';
COMMENT ON COLUMN repair_requests.requester_name IS 'Nom de la personne qui fait la demande';
COMMENT ON COLUMN repair_requests.inventory_number IS 'Numéro d''inventaire du matériel';
COMMENT ON COLUMN repair_requests.equipment_type IS 'Type de matériel (Ordinateur, Imprimante, etc.)';
COMMENT ON COLUMN repair_requests.priority IS 'Priorité de la demande (Faible, Normale, Élevée, Critique)';
COMMENT ON COLUMN repair_requests.status IS 'Statut actuel de la demande';
COMMENT ON COLUMN repair_requests.problem_description IS 'Description détaillée du problème';
COMMENT ON COLUMN repair_requests.total_cost IS 'Coût total des pièces en euros';
COMMENT ON COLUMN repair_requests.total_time_minutes IS 'Temps total de réparation en minutes';

COMMENT ON TABLE repair_parts IS 'Table des pièces utilisées pour les réparations';
COMMENT ON COLUMN repair_parts.request_id IS 'Référence vers la demande de réparation';
COMMENT ON COLUMN repair_parts.part_name IS 'Nom de la pièce';
COMMENT ON COLUMN repair_parts.unit_price IS 'Prix unitaire de la pièce';
COMMENT ON COLUMN repair_parts.quantity IS 'Quantité utilisée';
COMMENT ON COLUMN repair_parts.total_price IS 'Prix total calculé (unit_price * quantity)';

COMMENT ON TABLE work_time IS 'Table des temps de travail pour chaque demande';
COMMENT ON COLUMN work_time.request_id IS 'Référence vers la demande de réparation';
COMMENT ON COLUMN work_time.hours IS 'Nombre d''heures de travail';
COMMENT ON COLUMN work_time.minutes IS 'Nombre de minutes de travail';
COMMENT ON COLUMN work_time.total_minutes IS 'Temps total en minutes (hours * 60 + minutes)';
COMMENT ON COLUMN work_time.work_date IS 'Date du travail effectué';

-- NOTE: Aucune donnée fictive n'est insérée dans cette version de production
-- Pour des tests, vous pouvez créer des demandes via l'interface web
-- ou décommenter et adapter les exemples ci-dessous :

/*
-- EXEMPLE DE DONNÉES DE TEST (À UTILISER UNIQUEMENT POUR LES TESTS)
INSERT INTO repair_requests (
    request_number, 
    requester_name, 
    inventory_number, 
    equipment_type, 
    priority, 
    status, 
    problem_description, 
    total_cost, 
    total_time_minutes
) VALUES 
(
    'REQ-TEST001',
    'Test User',
    'INV-TEST-001',
    'Ordinateur',
    'Normale',
    'En cours',
    'Test de fonctionnement du système',
    0.00,
    0
) ON CONFLICT (request_number) DO NOTHING;
*/