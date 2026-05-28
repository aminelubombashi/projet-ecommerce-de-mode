-- =============================================================================
-- PROJET FINAL - Algo & BDD - MSc2 Manager Data Marketing
-- Sujet : Analyse RFM & Segmentation Clients pour un E-commerce de Mode
-- Auteur : Amine Dari
-- =============================================================================

CREATE DATABASE IF NOT EXISTS ecommerce_rfm
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE ecommerce_rfm;

CREATE TABLE IF NOT EXISTS categories (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nom VARCHAR(100) NOT NULL UNIQUE,
    description TEXT
);
CREATE TABLE IF NOT EXISTS clients (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nom VARCHAR(100) NOT NULL,
    prenom VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    pays_code CHAR(2) NOT NULL DEFAULT 'FR',
    ville VARCHAR(100),
    date_inscription DATE NOT NULL
);
CREATE TABLE IF NOT EXISTS produits (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nom VARCHAR(150) NOT NULL,
    categorie_id INT NOT NULL,
    prix DECIMAL(10,2) NOT NULL,
    stock INT NOT NULL DEFAULT 0,
    FOREIGN KEY (categorie_id) REFERENCES categories(id)
);
CREATE TABLE IF NOT EXISTS commandes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    client_id INT NOT NULL,
    date_commande DATE NOT NULL,
    statut ENUM('en_attente','confirmee','expediee','livree','annulee') NOT NULL DEFAULT 'livree',
    montant_total DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (client_id) REFERENCES clients(id)
);
CREATE TABLE IF NOT EXISTS commande_produits (
    commande_id INT NOT NULL,
    produit_id INT NOT NULL,
    quantite INT NOT NULL DEFAULT 1,
    prix_unitaire DECIMAL(10,2) NOT NULL,
    PRIMARY KEY (commande_id, produit_id),
    FOREIGN KEY (commande_id) REFERENCES commandes(id),
    FOREIGN KEY (produit_id) REFERENCES produits(id)
);
CREATE TABLE IF NOT EXISTS rfm_enrichi (
    client_id INT,
    nom VARCHAR(150),
    ville VARCHAR(100),
    pays_code CHAR(2),
    lat DECIMAL(9,6),
    lon DECIMAL(9,6),
    recence_jours INT,
    frequence INT,
    montant_total DECIMAL(10,2),
    score_r INT,
    score_f INT,
    score_m INT,
    score_total INT,
    segment VARCHAR(30)
);

INSERT INTO categories (nom, description) VALUES
('Vetements Femme','Robes, tops, jeans et vestes pour femmes'),
('Vetements Homme','Chemises, polos, jeans et vestes pour hommes'),
('Chaussures','Sneakers, boots, sandales et mocassins'),
('Accessoires','Sacs, ceintures, echarpes et lunettes'),
('Sport & Outdoor','Tenues et chaussures de sport'),
('Maison & Deco','Bougies, coussins, vases et plaids'),
('Beaute & Soins','Cremes, serums et palettes maquillage'),
('Enfants','Vetements et pyjamas pour enfants');

INSERT INTO produits (nom, categorie_id, prix, stock) VALUES
('Robe fleurie',1,49.90,120),('Blouse en soie',1,79.90,80),
('Jean slim femme',1,59.90,150),('Pull cachemire',1,129.90,60),
('Veste blazer femme',1,149.90,45),('Chemise oxford',2,59.90,110),
('Polo classique',2,44.90,200),('Jean droit homme',2,69.90,130),
('Veste casual homme',2,139.90,50),('T-shirt col V',2,24.90,300),
('Sneakers blanches',3,89.90,90),('Boots cuir marron',3,159.90,40),
('Sandales ete',3,49.90,100),('Mocassins cuir',3,109.90,55),
('Bottines femme',3,129.90,70),('Sac a main cuir',4,189.90,30),
('Ceinture tressee',4,45.90,150),('Echarpe laine',4,39.90,180),
('Lunettes soleil',4,79.90,85),('Chapeau fedora',4,49.90,60),
('Legging sport',5,34.90,200),('Brassiere sport',5,29.90,220),
('Short running',5,39.90,160),('Veste trail',5,119.90,45),
('Chaussures running',5,149.90,80),('Bougie parfumee',6,29.90,250),
('Coussin decoratif',6,34.90,130),('Vase ceramique',6,49.90,90),
('Plaid cocooning',6,59.90,100),('Creme hydratante',7,49.90,180),
('Serum vitamine C',7,69.90,120),('Palette maquillage',7,45.90,140),
('Pyjama etoiles',8,29.90,200),('T-shirt licorne',8,19.90,250),
('Jean enfant slim',8,34.90,120);

INSERT INTO clients (nom, prenom, email, pays_code, ville, date_inscription) VALUES
('Martin','Sophie','sophie.martin@mail.fr','FR','Paris','2023-01-10'),
('Bernard','Lucas','lucas.bernard@mail.fr','FR','Lyon','2023-02-14'),
('Dubois','Camille','camille.dubois@mail.fr','FR','Marseille','2023-03-05'),
('Thomas','Hugo','hugo.thomas@mail.fr','FR','Bordeaux','2023-04-20'),
('Robert','Lea','lea.robert@mail.fr','FR','Toulouse','2023-01-28'),
('Petit','Maxime','maxime.petit@mail.fr','FR','Nantes','2023-05-11'),
('Moreau','Ines','ines.moreau@mail.fr','FR','Strasbourg','2023-06-22'),
('Simon','Nathan','nathan.simon@mail.fr','FR','Lille','2023-07-08'),
('Laurent','Chloe','chloe.laurent@mail.fr','FR','Rennes','2023-08-15'),
('Lefebvre','Tom','tom.lefebvre@mail.fr','FR','Grenoble','2023-09-03'),
('Michel','Jade','jade.michel@mail.fr','FR','Paris','2023-10-17'),
('Garcia','Theo','theo.garcia@mail.fr','FR','Montpellier','2023-11-29'),
('David','Emma','emma.david@mail.fr','FR','Nice','2024-01-05'),
('Bertrand','Ethan','ethan.bertrand@mail.fr','FR','Lyon','2024-02-18'),
('Roux','Manon','manon.roux@mail.fr','FR','Paris','2024-03-14'),
('Dupont','Alice','alice.dupont@mail.be','BE','Bruxelles','2023-02-20'),
('Lecomte','Julien','julien.lecomte@mail.be','BE','Liege','2023-04-10'),
('Fontaine','Marie','marie.fontaine@mail.be','BE','Gand','2023-06-05'),
('Collignon','Pierre','pierre.collignon@mail.be','BE','Bruxelles','2023-08-22'),
('Bastin','Nathalie','nathalie.bastin@mail.be','BE','Namur','2024-01-15'),
('Muller','Anna','anna.muller@mail.ch','CH','Zurich','2023-03-12'),
('Schneider','David','david.schneider@mail.ch','CH','Geneve','2023-07-19'),
('Fischer','Laura','laura.fischer@mail.ch','CH','Bale','2023-09-28'),
('Weber','Patrick','patrick.weber@mail.ch','CH','Lausanne','2024-02-03'),
('Meyer','Sandra','sandra.meyer@mail.ch','CH','Berne','2024-04-10'),
('Schmidt','Klaus','klaus.schmidt@mail.de','DE','Berlin','2023-05-14'),
('Wagner','Petra','petra.wagner@mail.de','DE','Munich','2023-08-30'),
('Becker','Hans','hans.becker@mail.de','DE','Hambourg','2023-11-11'),
('Hoffmann','Monika','monika.hoffmann@mail.de','DE','Cologne','2024-03-07'),
('Fischer2','Stefan','stefan.fischer@mail.de','DE','Francfort','2024-05-20'),
('Garcia2','Maria','maria.garcia@mail.es','ES','Madrid','2023-04-25'),
('Lopez','Carlos','carlos.lopez@mail.es','ES','Barcelone','2023-09-14'),
('Martinez','Ana','ana.martinez@mail.es','ES','Seville','2024-01-22'),
('Sanchez','Luis','luis.sanchez@mail.es','ES','Valencia','2024-06-08'),
('Gomez','Rosa','rosa.gomez@mail.es','ES','Bilbao','2024-08-15'),
('Tremblay','Isabelle','isabelle.tremblay@mail.ca','CA','Montreal','2023-06-01'),
('Gagnon','Francois','francois.gagnon@mail.ca','CA','Quebec','2023-10-20'),
('Roy','Sylvie','sylvie.roy@mail.ca','CA','Toronto','2024-02-28'),
('Cote','Michel','michel.cote@mail.ca','CA','Vancouver','2024-07-10'),
('Bouchard','Julie','julie.bouchard@mail.ca','CA','Ottawa','2024-09-05'),
('Rossi','Marco','marco.rossi@mail.it','IT','Rome','2023-03-18'),
('Ferrari','Giulia','giulia.ferrari@mail.it','IT','Milan','2023-07-25'),
('Bianchi','Luca','luca.bianchi@mail.it','IT','Florence','2024-01-30'),
('Romano','Elena','elena.romano@mail.it','IT','Naples','2024-04-17'),
('Conti','Roberto','roberto.conti@mail.it','IT','Turin','2024-10-01'),
('Leblanc','Zoe','zoe.leblanc@mail.fr','FR','Paris','2026-01-15'),
('Girard','Baptiste','baptiste.girard@mail.fr','FR','Lyon','2026-02-10'),
('Morin','Clara','clara.morin@mail.fr','FR','Nice','2026-03-20'),
('Nguyen','Kevin','kevin.nguyen@mail.fr','FR','Paris','2026-04-05'),
('Diallo','Fatou','fatou.diallo@mail.fr','FR','Bordeaux','2026-05-01');

INSERT INTO commandes (client_id, date_commande, statut, montant_total) VALUES
(1,'2026-05-10','livree',319.70),(1,'2026-03-22','livree',209.80),(1,'2026-01-15','livree',189.90),(1,'2025-10-08','livree',149.90),(1,'2025-07-20','livree',259.70),
(2,'2026-05-01','livree',229.80),(2,'2026-03-10','livree',159.90),(2,'2026-01-05','livree',189.80),(2,'2025-09-18','livree',299.70),(2,'2025-06-12','livree',179.80),
(3,'2026-04-28','livree',369.70),(3,'2026-03-05','livree',109.80),(3,'2025-12-20','livree',249.80),(3,'2025-09-01','livree',189.90),(3,'2025-05-14','livree',159.80),
(4,'2026-05-15','livree',279.80),(4,'2026-04-02','livree',199.80),(4,'2026-02-10','livree',169.80),(4,'2025-11-25','livree',139.90),(4,'2025-08-07','livree',209.80),
(5,'2026-03-18','livree',179.80),(5,'2025-12-10','livree',119.80),(5,'2025-08-25','livree',149.80),(5,'2025-05-05','livree',99.80),
(6,'2026-02-20','livree',219.80),(6,'2025-11-08','livree',169.80),(6,'2025-07-14','livree',139.80),(6,'2025-04-22','livree',109.80),
(7,'2026-04-10','livree',259.80),(7,'2025-12-18','livree',189.80),(7,'2025-08-30','livree',149.80),(7,'2025-04-15','livree',79.80),
(8,'2026-03-25','livree',199.80),(8,'2025-11-20','livree',159.80),(8,'2025-07-08','livree',129.80),(8,'2025-03-15','livree',189.80),
(9,'2026-02-14','livree',239.70),(9,'2025-10-25','livree',169.80),(9,'2025-06-18','livree',119.80),(9,'2025-02-10','livree',209.80),
(10,'2026-01-28','livree',179.80),(10,'2025-09-14','livree',149.80),(10,'2025-05-20','livree',109.80),(10,'2025-01-08','livree',239.80),
(11,'2026-04-20','livree',149.80),(11,'2026-01-12','livree',99.80),
(12,'2026-03-30','livree',189.80),(12,'2025-11-05','livree',139.80),(12,'2025-07-19','livree',89.80),
(13,'2026-02-25','livree',129.90),(13,'2025-10-18','livree',99.80),
(14,'2026-04-08','livree',219.80),(14,'2025-12-22','livree',169.80),
(15,'2026-03-12','livree',159.80),(15,'2025-09-27','livree',129.80),
(16,'2025-10-15','livree',179.80),(16,'2025-06-08','livree',149.80),
(17,'2025-09-20','livree',199.80),(17,'2025-04-14','livree',89.80),
(18,'2025-11-10','livree',149.80),(18,'2025-05-22','livree',119.80),
(19,'2025-08-18','livree',209.80),(19,'2025-03-05','livree',159.80),
(20,'2025-10-02','livree',189.80),(20,'2025-04-28','livree',129.80),
(21,'2025-02-10','livree',99.80),(22,'2024-11-20','livree',79.90),
(23,'2025-01-14','livree',139.80),(24,'2024-12-05','livree',169.80),
(25,'2025-03-22','livree',89.80),(26,'2024-10-18','livree',109.80),
(27,'2024-09-12','livree',149.80),(28,'2024-08-25','livree',99.80),
(46,'2026-05-20','livree',79.80),(47,'2026-05-15','livree',109.80),
(48,'2026-05-10','livree',89.80),(49,'2026-05-18','livree',129.80),
(50,'2026-05-22','livree',59.80);

INSERT INTO commande_produits (commande_id, produit_id, quantite, prix_unitaire) VALUES
(1,5,1,149.90),(1,16,1,169.80),(2,1,2,79.90),(2,18,1,50.00),(3,16,1,189.90),
(4,15,1,129.90),(4,10,2,10.00),(5,4,1,129.90),(5,11,1,89.90),(5,6,1,39.90),
(6,3,2,79.90),(6,26,2,35.00),(7,12,1,159.90),(8,2,1,79.90),(8,19,1,79.90),(8,10,1,30.00),
(9,4,1,129.90),(9,9,1,139.90),(9,22,1,29.90),(10,1,2,79.90),(10,17,1,20.00),
(11,5,1,149.90),(11,4,1,129.90),(12,3,1,59.90),(12,21,1,49.90),
(13,15,1,129.90),(13,19,1,79.90),(13,30,1,40.00),(14,16,1,189.90),
(15,3,1,59.90),(15,11,1,89.90),(15,10,1,10.00),(16,5,1,149.90),(16,6,1,59.90),(16,27,2,35.00),
(17,2,1,79.90),(17,19,1,79.90),(17,17,1,40.00),(18,3,1,59.90),(18,14,1,109.90),
(19,15,1,129.90),(19,10,1,10.00),(20,1,2,79.90),(20,18,1,50.00),
(21,1,2,79.90),(21,17,1,20.00),(22,21,1,34.90),(22,22,1,29.90),(22,23,1,55.00),
(23,15,1,129.90),(23,10,1,19.90),(24,30,1,49.90),(24,31,1,49.90),
(25,4,1,129.90),(25,22,3,29.97),(26,12,1,159.90),(26,10,1,9.90),
(27,3,1,59.90),(27,19,1,79.90),(28,30,1,49.90),(28,31,1,49.90),(28,10,1,10.00),
(29,5,1,149.90),(29,4,1,109.90),(30,16,1,189.90),(31,15,1,129.90),(31,10,1,19.90),
(32,19,1,79.90),(33,5,1,149.90),(33,18,1,49.90),(34,12,1,159.90),
(35,21,1,34.90),(35,25,1,94.90),(36,16,1,189.90),(37,4,1,129.90),(37,5,1,109.80),
(38,12,1,159.90),(38,10,1,9.90),(39,30,1,49.90),(39,31,1,69.90),
(40,4,1,129.90),(40,22,1,79.90),(41,3,2,79.90),(41,20,1,19.90),
(42,15,1,129.90),(42,10,1,19.90),(43,4,1,109.90),(44,5,1,149.90),(44,4,1,89.90),
(45,15,1,129.90),(45,10,1,19.90),(46,30,1,49.90),(46,31,1,49.90),
(47,16,1,189.90),(48,15,1,129.90),(48,10,1,9.90),(49,22,1,29.90),(49,21,1,59.90),
(50,15,1,129.90),(51,30,1,49.90),(51,32,1,49.90),(52,5,1,149.90),(52,22,1,69.90),
(53,12,1,159.90),(53,10,1,9.90),(54,12,1,159.90),(55,15,1,129.90),
(56,16,1,189.90),(57,3,2,79.90),(58,5,1,149.90),(58,18,1,49.90),
(59,22,1,29.90),(59,21,1,59.90),(60,15,1,129.90),(60,10,1,19.90),
(61,30,1,49.90),(61,31,1,69.90),(62,5,1,149.90),(62,31,1,59.90),
(63,12,1,159.90),(64,16,1,189.90),(65,15,1,129.90),
(66,30,1,49.90),(66,32,1,49.90),(67,19,1,79.90),(68,15,1,129.90),(68,10,1,9.90),
(69,12,1,159.90),(69,17,1,9.90),(70,22,1,29.90),(70,21,1,59.90),
(71,14,1,109.90),(72,15,1,129.90),(72,10,1,19.90),(73,30,1,49.90),(73,31,1,49.90),
(74,21,1,34.90),(74,22,1,44.90),(75,14,1,109.90),(76,11,1,89.90),
(77,15,1,129.90),(78,26,1,29.90),(78,27,1,29.90);

CREATE OR REPLACE VIEW vue_rfm AS
WITH rfm AS (
    SELECT c.id AS client_id, CONCAT(c.prenom,' ',c.nom) AS nom, c.ville, c.pays_code,
        DATEDIFF(CURDATE(), MAX(co.date_commande)) AS recence_jours,
        COUNT(co.id) AS frequence,
        ROUND(SUM(co.montant_total),2) AS montant_total,
        CASE WHEN DATEDIFF(CURDATE(),MAX(co.date_commande))<30 THEN 3
             WHEN DATEDIFF(CURDATE(),MAX(co.date_commande))<120 THEN 2 ELSE 1 END AS score_r,
        CASE WHEN COUNT(co.id)>=5 THEN 3 WHEN COUNT(co.id)>=3 THEN 2 ELSE 1 END AS score_f,
        CASE WHEN SUM(co.montant_total)>=700 THEN 3 WHEN SUM(co.montant_total)>=300 THEN 2 ELSE 1 END AS score_m
    FROM clients c INNER JOIN commandes co ON co.client_id=c.id
    WHERE co.statut='livree' GROUP BY c.id,c.nom,c.prenom,c.ville,c.pays_code
)
SELECT client_id,nom,ville,pays_code,recence_jours,frequence,montant_total,
    score_r,score_f,score_m, score_r+score_f+score_m AS score_total,
    CASE WHEN score_r+score_f+score_m>=8 THEN 'VIP'
         WHEN score_r+score_f+score_m>=6 THEN 'Fidele'
         WHEN score_r+score_f+score_m>=4 THEN 'A reactiver'
         ELSE 'Endormi' END AS segment
FROM rfm ORDER BY score_total DESC;
