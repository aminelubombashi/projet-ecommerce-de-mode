# 📊 Analyse RFM & Segmentation Clients — E-commerce de Mode

**MSc2 Manager Data Marketing — Projet Final Algo & BDD 2026**

---

## 🎯 Problématique métier

Comment un e-commerce de mode peut-il **identifier ses meilleurs clients, anticiper les risques de churn et personnaliser ses actions marketing** à partir de son historique de commandes ?

Ce projet construit un **pipeline data complet** : de la base MySQL jusqu'à un dashboard interactif, en passant par un algorithme RFM enrichi via une API externe.

---

## 🗂️ Structure du projet

```
ecommerce-rfm/
├── schema.sql          # Schéma BDD + données (50 clients, 80 commandes...)
├── queries.sql         # 10 requêtes analytiques SQL
├── pipeline.py         # Pipeline Python : connexion, pandas, API, RFM
├── dashboard.py        # Dashboard Plotly Dash interactif
├── requirements.txt    # Dépendances Python
├── .env.example        # Template de configuration (renommer en .env)
└── .gitignore
```

---

## 🗃️ Modélisation de la base de données

### Schéma dbdiagram.io

```
Table clients {
  id               int [pk, increment]
  nom              varchar(100) [not null]
  prenom           varchar(100) [not null]
  email            varchar(150) [unique, not null]
  pays_code        char(2)      [not null, default: 'FR']
  ville            varchar(100)
  date_inscription date         [not null]
}

Table categories {
  id          int [pk, increment]
  nom         varchar(100) [unique, not null]
  description text
}

Table produits {
  id           int [pk, increment]
  nom          varchar(150) [not null]
  categorie_id int [ref: > categories.id]
  prix         decimal(10,2) [not null]
  stock        int [default: 0]
}

Table commandes {
  id            int [pk, increment]
  client_id     int [ref: > clients.id]
  date_commande date [not null]
  statut        varchar(20) [not null]
  montant_total decimal(10,2) [not null]
}

Table commande_produits {
  commande_id   int [ref: > commandes.id]
  produit_id    int [ref: > produits.id]
  quantite      int [not null]
  prix_unitaire decimal(10,2) [not null]
  indexes {
    (commande_id, produit_id) [pk]
  }
}

Table rfm_segments {
  id               int [pk, increment]
  client_id        int [unique, ref: > clients.id]
  recence          int
  frequence        int
  valeur_monetaire decimal(10,2)
  score_r          int
  score_f          int
  score_m          int
  score_rfm        varchar(10)
  segment          varchar(60)
  pays_region      varchar(100)
  pays_monnaie     varchar(80)
  date_calcul      datetime
}
```

> 📷 Capture d'écran du schéma : `assets/schema_diagram.png`
> *(à générer sur [dbdiagram.io](https://dbdiagram.io) en copiant le code ci-dessus)*

### Relations

| Relation                          | Type          |
|-----------------------------------|---------------|
| `clients` → `commandes`           | 1 — N         |
| `produits` → `categories`         | N — 1         |
| `commandes` ↔ `produits`          | **N — N** via `commande_produits` |
| `clients` → `rfm_segments`        | 1 — 1         |

---

## ⚙️ Installation & Lancement

### 1. Prérequis

- Python 3.10+
- MySQL 8.0+ (serveur local ou distant)

### 2. Installation des dépendances

```bash
pip install -r requirements.txt
```

### 3. Configuration

```bash
cp .env.example .env
# Éditer .env avec vos identifiants MySQL
```

### 4. Créer la base et charger les données

```bash
mysql -u root -p < schema.sql
```

### 5. Exécuter le pipeline Python (API + RFM)

```bash
python pipeline.py
```

### 6. Lancer le dashboard

```bash
python dashboard.py
# → http://127.0.0.1:8050
```

---

## 🧠 Algorithme RFM

L'algorithme RFM évalue chaque client sur trois dimensions :

| Dimension | Définition | Calcul |
|-----------|-----------|--------|
| **R**ecency | Depuis combien de temps le client a-t-il commandé ? | Jours depuis la dernière commande |
| **F**requency | Combien de fois a-t-il commandé ? | Nombre total de commandes |
| **M**onetary | Combien a-t-il dépensé ? | Somme des montants (€) |

Chaque dimension est scorée de **1 à 5** par découpage en quintiles. Les scores sont ensuite combinés en un label de segment :

| Segment | Critères |
|---------|----------|
| Champions | R≥4, F≥4, M≥4 |
| Loyal Customers | R≥3, F≥3 |
| Potential Loyalists | R≥3, F≤2 |
| New Customers | R=5, F=1 |
| At Risk | R≤2, F≥3 |
| Hibernating | R≤2, F=2 |
| Lost | R=1, F=1 |

---

## 🌍 Enrichissement API

L'API publique [restcountries.com](https://restcountries.com) est utilisée pour enrichir chaque client avec :
- La **région géographique** de son pays (Europe, Americas…)
- La **monnaie locale** (Euro, Franc suisse, Dollar canadien…)

Ces données alimentent le dashboard et permettent une analyse par zone géographique.

---

## 📊 Dashboard interactif

Le dashboard Plotly Dash expose :

**KPIs** : CA total · Nombre de clients · Panier moyen · Récence moyenne

**Graphiques** :
- Camembert : distribution des segments RFM
- Barres : CA par segment avec nombre de clients
- Courbe : évolution mensuelle du CA + nb commandes
- Scatter : cartographie Récence vs Valeur monétaire (taille = fréquence)

**Filtres interactifs** :
- Dropdown : sélection du segment
- Dropdown : sélection du pays
- Slider : récence maximum

---

## 📝 Requêtes SQL notables

Voir `queries.sql` pour l'ensemble des requêtes. Exemples :

**CTE — Analyse mensuelle avec écart à la moyenne :**
```sql
WITH ventes_mensuelles AS (
    SELECT DATE_FORMAT(date_commande, '%Y-%m') AS mois,
           ROUND(SUM(montant_total), 2) AS ca_mensuel
    FROM commandes WHERE statut = 'livree'
    GROUP BY mois
)
SELECT mois, ca_mensuel,
       ROUND(ca_mensuel - AVG(ca_mensuel) OVER (), 2) AS ecart
FROM ventes_mensuelles ORDER BY mois;
```

**Sous-requête — Clients au-dessus de la moyenne :**
```sql
SELECT nom, SUM(montant_total) AS ca_total
FROM clients c JOIN commandes co ON co.client_id = c.id
GROUP BY c.id
HAVING ca_total > (SELECT AVG(SUM(montant_total)) FROM commandes GROUP BY client_id);
```

---

## 👤 Auteur

**Amine Dari** — MSc2 Manager Data Marketing, INSEEC 2026
