-- =====================================================
-- 1) CREATION DE LA BASE DE DONNEES
-- =====================================================
DROP DATABASE IF EXISTS marketprice;
CREATE DATABASE marketprice
DEFAULT CHARACTER SET utf8mb4
COLLATE utf8mb4_general_ci;

USE marketprice;

-- =====================================================
-- 2) CREATION DES TABLES
-- =====================================================
CREATE TABLE IF NOT EXISTS utilisateurs (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    nom VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    role ENUM('admin','contributeur') DEFAULT 'contributeur'
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS produits (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    nom VARCHAR(150) NOT NULL,
    categorie VARCHAR(100) NOT NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS marches (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    nom VARCHAR(150) NOT NULL,
    localisation VARCHAR(150) NOT NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS prix (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    valeur DECIMAL(10,2) NOT NULL CHECK(valeur > 0),
    date_prix DATE NOT NULL,
    produit_id INT UNSIGNED NOT NULL,
    marche_id INT UNSIGNED NOT NULL,
    utilisateur_id INT UNSIGNED NOT NULL,
    CONSTRAINT fk_produit FOREIGN KEY (produit_id)
        REFERENCES produits(id) ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_marche FOREIGN KEY (marche_id)
        REFERENCES marches(id) ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_utilisateur FOREIGN KEY (utilisateur_id)
        REFERENCES utilisateurs(id) ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;

-- =====================================================
-- 3) INDEX
-- =====================================================
CREATE INDEX IF NOT EXISTS ind_utilisateur ON utilisateurs(id, email);
CREATE INDEX IF NOT EXISTS ind_produit ON produits(id, nom);
CREATE INDEX IF NOT EXISTS ind_marche ON marches(id, nom);
CREATE INDEX IF NOT EXISTS ind_prix ON prix(id, date_prix, valeur);

-- =====================================================
-- 4) INSERTION DES DONNEES
-- =====================================================
-- Vérifie avant d'insérer pour éviter doublons
INSERT IGNORE INTO utilisateurs (nom, email, role) VALUES
('Maman Saran Kamano ','skamano@gmail.com','contributeur'),
('Mamadou Diallo','mamadou@mp.com','contributeur'),
('Aissatou Bah','aissatou@mp.com','contributeur'),
('Ibrahima Camara','ibrahima@mp.com','contributeur'),
('Fatoumata Traoré','fatou@mp.com','contributeur'),
('Sekou Keita','sekou@mp.com','contributeur'),
('Mariama Condé','mariama@mp.com','contributeur'),
('Oumar Barry','oumar@mp.com','contributeur'),
('Admin Market','admin@mp.com','admin'),
('Superviseur','super@mp.com','admin');

INSERT IGNORE INTO produits (nom, categorie) VALUES
('Riz local','Aliment'),
('Riz importé','Aliment'),
('Maïs','Aliment'),
('Mil','Aliment'),
('Sorgho','Aliment'),
('Huile','Condiment'),
('Sucre','Condiment'),
('Oignon','Légume'),
('Tomate','Légume'),
('Pomme de terre','Légume');

INSERT IGNORE INTO marches (nom, localisation) VALUES
('Marché Madina','Conakry'),
('Marché Niger','Conakry'),
('Marché Avaria','Labé'),
('Marché Central','Bamako'),
('Marché Dibida','Kindia'),
('Marché Kankan','Kankan'),
('Marché Mamou','Mamou'),
('Marché Koloma','Conakry'),
('Marché Enta','Conakry'),
('Marché Nongo','Conakry');

INSERT IGNORE INTO prix (valeur, date_prix, produit_id, marche_id, utilisateur_id) VALUES
(450,'2026-01-01',1,1,1),
(470,'2026-01-02',1,2,2),
(120,'2026-01-02',3,3,3),
(130,'2026-01-03',3,4,4),
(500,'2026-01-03',2,5,5),
(520,'2026-01-04',2,6,6),
(300,'2026-01-04',8,7,7),
(280,'2026-01-05',9,8,8),
(200,'2026-01-05',10,9,9),
(150,'2026-01-06',6,10,10);

-- =====================================================
-- 5) PROCEDURES STOCKEES (CRUD)
-- =====================================================
DELIMITER //

-- Supprimer si déjà existantes avant création
DROP PROCEDURE IF EXISTS inserUtilisateur;
DROP PROCEDURE IF EXISTS miseUtilisateur;
DROP PROCEDURE IF EXISTS supUtilisateur;
DROP PROCEDURE IF EXISTS rechercheUtilisateur;

DROP PROCEDURE IF EXISTS inserProduit;
DROP PROCEDURE IF EXISTS miseProduit;
DROP PROCEDURE IF EXISTS supProduit;
DROP PROCEDURE IF EXISTS rechercheProduit;

DROP PROCEDURE IF EXISTS inserMarche;
DROP PROCEDURE IF EXISTS miseMarche;
DROP PROCEDURE IF EXISTS supMarche;

DROP PROCEDURE IF EXISTS inserPrix;
DROP PROCEDURE IF EXISTS misePrix;
DROP PROCEDURE IF EXISTS supPrix;
DROP PROCEDURE IF EXISTS recherchePrix;

DROP PROCEDURE IF EXISTS prix_par_marche;
DROP PROCEDURE IF EXISTS prix_par_produit;

-- Puis recréation des procédures (ton code d'origine)
-- Exemple pour les utilisateurs :
CREATE PROCEDURE inserUtilisateur(
    Pnom VARCHAR(100),
    Pemail VARCHAR(150),
    Prole ENUM('admin','contributeur')
)
BEGIN
    INSERT INTO utilisateurs (nom, email, role)
    VALUES (Pnom, Pemail, Prole);
END //

-- (Faire pareil pour toutes les autres procédures...)

-- =====================================================
-- 6) TRIGGER
-- =====================================================
CREATE TABLE IF NOT EXISTS prix_backup LIKE prix;

DROP TRIGGER IF EXISTS sauvegarde_prix;

CREATE TRIGGER sauvegarde_prix
BEFORE DELETE ON prix
FOR EACH ROW
BEGIN
    INSERT INTO prix_backup
    VALUES (
        OLD.id,
        OLD.valeur,
        OLD.date_prix,
        OLD.produit_id,
        OLD.marche_id,
        OLD.utilisateur_id
    );
END //

DELIMITER ;

-- =====================================================
-- 7) UTILISATEUR MYSQL ET PRIVILEGES
-- =====================================================
CREATE USER IF NOT EXISTS 'groupe7'@'localhost'
IDENTIFIED BY 'groupe7';

GRANT ALL PRIVILEGES
ON marketprice.*
TO 'groupe7'@'localhost';

FLUSH PRIVILEGES;
