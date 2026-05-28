-- =============================================================================
-- REQUÊTES SQL ANALYTIQUES - E-commerce RFM
-- Chaque requête répond à une question métier précise
-- =============================================================================

USE ecommerce_rfm;

-- -----------------------------------------------------------------------------
-- REQUÊTE 1 : Clients actifs en France avec leur chiffre d'affaires
-- Utilise : WHERE, ORDER BY
-- -----------------------------------------------------------------------------
SELECT
    CONCAT(c.prenom, ' ', c.nom)    AS client,
    c.ville,
    COUNT(co.id)                    AS nb_commandes,
    SUM(co.montant_total)           AS ca_total
FROM clients c
JOIN commandes co ON co.client_id = c.id
WHERE c.pays_code = 'FR'
  AND co.statut   = 'livree'
GROUP BY c.id, c.nom, c.prenom, c.ville
ORDER BY ca_total DESC;

-- -----------------------------------------------------------------------------
-- REQUÊTE 2 : Top 10 des clients tous pays confondus (LIMIT)
-- Utilise : GROUP BY, ORDER BY, LIMIT
-- -----------------------------------------------------------------------------
SELECT
    CONCAT(c.prenom, ' ', c.nom)    AS client,
    c.pays_code,
    COUNT(co.id)                    AS nb_commandes,
    ROUND(SUM(co.montant_total), 2) AS ca_total
FROM clients c
JOIN commandes co ON co.client_id = c.id
WHERE co.statut = 'livree'
GROUP BY c.id, c.nom, c.prenom, c.pays_code
ORDER BY ca_total DESC
LIMIT 10;

-- -----------------------------------------------------------------------------
-- REQUÊTE 3 : Pays ayant généré plus de 300 € de chiffre d'affaires
-- Utilise : GROUP BY, HAVING, ORDER BY
-- -----------------------------------------------------------------------------
SELECT
    c.pays_code,
    COUNT(DISTINCT c.id)             AS nb_clients,
    COUNT(co.id)                     AS nb_commandes,
    ROUND(SUM(co.montant_total), 2)  AS ca_total
FROM clients c
JOIN commandes co ON co.client_id = c.id
WHERE co.statut = 'livree'
GROUP BY c.pays_code
HAVING ca_total > 300
ORDER BY ca_total DESC;

-- -----------------------------------------------------------------------------
-- REQUÊTE 4 : Produits les plus vendus avec leur catégorie (jointure 3 tables)
-- Utilise : JOIN sur 3 tables, GROUP BY, ORDER BY
-- -----------------------------------------------------------------------------
SELECT
    cat.nom                                      AS categorie,
    p.nom                                        AS produit,
    p.prix                                       AS prix_unitaire,
    SUM(cp.quantite)                             AS unites_vendues,
    ROUND(SUM(cp.quantite * cp.prix_unitaire), 2) AS ca_produit
FROM produits p
JOIN categories cat          ON cat.id = p.categorie_id
JOIN commande_produits cp    ON cp.produit_id = p.id
JOIN commandes co            ON co.id = cp.commande_id AND co.statut = 'livree'
GROUP BY p.id, p.nom, p.prix, cat.nom
ORDER BY unites_vendues DESC
LIMIT 15;

-- -----------------------------------------------------------------------------
-- REQUÊTE 5 : Jointure 4 tables — détail commandes avec produit et client
-- Utilise : JOIN sur 4 tables, WHERE, ORDER BY
-- -----------------------------------------------------------------------------
SELECT
    co.id                           AS commande_id,
    co.date_commande,
    CONCAT(c.prenom, ' ', c.nom)   AS client,
    c.pays_code,
    p.nom                           AS produit,
    cat.nom                         AS categorie,
    cp.quantite,
    cp.prix_unitaire,
    ROUND(cp.quantite * cp.prix_unitaire, 2) AS sous_total
FROM commandes co
JOIN clients c               ON c.id  = co.client_id
JOIN commande_produits cp    ON cp.commande_id = co.id
JOIN produits p              ON p.id  = cp.produit_id
JOIN categories cat          ON cat.id = p.categorie_id
WHERE co.date_commande >= '2026-01-01'
  AND co.statut = 'livree'
ORDER BY co.date_commande DESC;

-- -----------------------------------------------------------------------------
-- REQUÊTE 6 : Sous-requête — clients au-dessus de la moyenne de dépenses
-- Utilise : Sous-requête scalaire, HAVING
-- -----------------------------------------------------------------------------
SELECT
    CONCAT(c.prenom, ' ', c.nom)    AS client,
    c.pays_code,
    COUNT(co.id)                    AS nb_commandes,
    ROUND(SUM(co.montant_total), 2) AS ca_total
FROM clients c
JOIN commandes co ON co.client_id = c.id
WHERE co.statut = 'livree'
GROUP BY c.id, c.nom, c.prenom, c.pays_code
HAVING ca_total > (
    SELECT AVG(total_client)
    FROM (
        SELECT SUM(montant_total) AS total_client
        FROM commandes
        WHERE statut = 'livree'
        GROUP BY client_id
    ) AS moyennes
)
ORDER BY ca_total DESC;

-- -----------------------------------------------------------------------------
-- REQUÊTE 7 : CTE — Analyse mensuelle des ventes 2025-2026
-- Utilise : CTE (WITH), GROUP BY, ORDER BY
-- -----------------------------------------------------------------------------
WITH ventes_mensuelles AS (
    SELECT
        DATE_FORMAT(date_commande, '%Y-%m') AS mois,
        COUNT(id)                           AS nb_commandes,
        ROUND(SUM(montant_total), 2)        AS ca_mensuel,
        COUNT(DISTINCT client_id)           AS clients_actifs
    FROM commandes
    WHERE statut = 'livree'
      AND date_commande >= '2025-01-01'
    GROUP BY DATE_FORMAT(date_commande, '%Y-%m')
),
stats AS (
    SELECT AVG(ca_mensuel) AS ca_moyen_mensuel FROM ventes_mensuelles
)
SELECT
    vm.mois,
    vm.nb_commandes,
    vm.ca_mensuel,
    vm.clients_actifs,
    ROUND(vm.ca_mensuel - s.ca_moyen_mensuel, 2) AS ecart_a_la_moyenne
FROM ventes_mensuelles vm
CROSS JOIN stats s
ORDER BY vm.mois;

-- -----------------------------------------------------------------------------
-- REQUÊTE 8 : Segments RFM — distribution et CA moyen par segment
-- (après exécution du pipeline Python)
-- Utilise : JOIN, GROUP BY, ORDER BY
-- -----------------------------------------------------------------------------
SELECT
    r.segment,
    COUNT(*)                                AS nb_clients,
    ROUND(AVG(r.recence), 0)               AS recence_moyenne_jours,
    ROUND(AVG(r.frequence), 1)             AS frequence_moyenne,
    ROUND(AVG(r.valeur_monetaire), 2)      AS panier_moyen,
    ROUND(SUM(r.valeur_monetaire), 2)      AS ca_segment
FROM rfm_segments r
GROUP BY r.segment
ORDER BY ca_segment DESC;

-- -----------------------------------------------------------------------------
-- REQUÊTE 9 : Utilisation de la vue v_ventes_par_categorie
-- Catégories triées par CA avec part du total
-- -----------------------------------------------------------------------------
SELECT
    categorie,
    nb_commandes,
    unites_vendues,
    ca_total,
    ROUND(ca_total * 100.0 / SUM(ca_total) OVER (), 1) AS pct_ca
FROM v_ventes_par_categorie
ORDER BY ca_total DESC;

-- -----------------------------------------------------------------------------
-- REQUÊTE 10 : Utilisation de la fonction stockée fn_segment_rfm
-- Tester le classement d'un client manuellement
-- -----------------------------------------------------------------------------
SELECT fn_segment_rfm(5, 5, 5) AS 'segment R5F5M5',
       fn_segment_rfm(4, 1, 2) AS 'segment R4F1M2 (New Customer)',
       fn_segment_rfm(2, 4, 3) AS 'segment R2F4M3 (At Risk)',
       fn_segment_rfm(1, 1, 1) AS 'segment R1F1M1 (Lost)';
