-- Script SQL pour initialiser les tables dans Supabase
-- À exécuter dans l'éditeur SQL de Supabase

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
CREATE INDEX IF NOT EXISTS idx_repair_requests_created_at ON repair_requests(created_at);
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
CREATE TRIGGER update_repair_requests_updated_at 
    BEFORE UPDATE ON repair_requests 
    FOR EACH ROW 
    EXECUTE FUNCTION update_updated_at_column();

-- Données d'exemple (optionnel)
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
    'REQ-20240101001',
    'Jean Dupont',
    'INV-2024-001',
    'Ordinateur',
    'Normale',
    'En cours',
    'Problème de démarrage',
    150.50,
    150
),
(
    'REQ-20240101002',
    'Marie Martin',
    'INV-2024-002',
    'Imprimante',
    'Élevée',
    'Terminé',
    'Cartouche d''encre vide',
    75.25,
    75
),
(
    'REQ-20240101003',
    'Pierre Durand',
    'INV-2024-003',
    'Serveur',
    'Critique',
    'En attente',
    'Panne matérielle',
    300.00,
    240
)
ON CONFLICT (request_number) DO NOTHING;

-- Insérer des pièces d'exemple
INSERT INTO repair_parts (request_id, part_name, unit_price, quantity, total_price)
SELECT 
    r.id,
    'Carte mère',
    120.00,
    1,
    120.00
FROM repair_requests r 
WHERE r.request_number = 'REQ-20240101001'
ON CONFLICT DO NOTHING;

INSERT INTO repair_parts (request_id, part_name, unit_price, quantity, total_price)
SELECT 
    r.id,
    'Cartouche d''encre',
    75.25,
    1,
    75.25
FROM repair_requests r 
WHERE r.request_number = 'REQ-20240101002'
ON CONFLICT DO NOTHING;

-- Insérer des temps de travail d'exemple
INSERT INTO work_time (request_id, hours, minutes, total_minutes)
SELECT 
    r.id,
    2,
    30,
    150
FROM repair_requests r 
WHERE r.request_number = 'REQ-20240101001'
ON CONFLICT DO NOTHING;

INSERT INTO work_time (request_id, hours, minutes, total_minutes)
SELECT 
    r.id,
    1,
    15,
    75
FROM repair_requests r 
WHERE r.request_number = 'REQ-20240101002'
ON CONFLICT DO NOTHING;
