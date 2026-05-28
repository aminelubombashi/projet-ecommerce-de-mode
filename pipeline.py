# =============================================================================
# PIPELINE RFM - E-commerce de Mode
# =============================================================================
#
# Ce script réalise un pipeline complet :
#   1. Connexion à la base MySQL
#   2. Extraction des données RFM depuis la vue vue_rfm
#   3. Enrichissement via l'API de géocodage Nominatim (lat/lon par ville)
#   4. Visualisation avec matplotlib (graphiques sauvegardés en PNG)
#   5. Écriture des résultats enrichis dans la table rfm_enrichi
#
# Prérequis :
#   - MySQL installé avec la base ecommerce_rfm (fichier schema.sql)
#   - La vue vue_rfm (incluse dans schema.sql)
#   - pip install mysql-connector-python requests matplotlib pandas
#
# Lancement : python pipeline.py
# =============================================================================

# -----------------------------------------------------------------------------
# IMPORTS
# -----------------------------------------------------------------------------
import mysql.connector
import pandas as pd
import requests
import time
import matplotlib.pyplot as plt
from dotenv import load_dotenv
import os

load_dotenv()

# -----------------------------------------------------------------------------
# CONNEXION MySQL
# -----------------------------------------------------------------------------
# mysql.connector.connect() ouvre une connexion TCP vers le serveur MySQL.
# dictionary=True dans cursor() : les lignes sont renvoyées comme des
# dictionnaires {colonne: valeur} plutôt que des tuples.
# -----------------------------------------------------------------------------
conn = mysql.connector.connect(
    host=os.getenv("DB_HOST", "localhost"),
    user=os.getenv("DB_USER", "root"),
    password=os.getenv("DB_PASSWORD", ""),
    database=os.getenv("DB_NAME", "ecommerce_rfm")
)
cursor = conn.cursor(dictionary=True)

# Test de connexion
cursor.execute("SELECT COUNT(*) AS total FROM clients")
resultat = cursor.fetchone()
print(f"Connexion OK — {resultat['total']} clients dans la base")

# -----------------------------------------------------------------------------
# EXTRACTION — LIRE LA VUE RFM
# -----------------------------------------------------------------------------
# La vue vue_rfm calcule en SQL les métriques R, F, M et le segment
# de chaque client. On la lit en une seule requête et on transforme
# le résultat en DataFrame pandas pour la suite du traitement.
# -----------------------------------------------------------------------------
cursor.execute("SELECT * FROM vue_rfm")
resultats = cursor.fetchall()

df = pd.DataFrame(resultats)
print(f"\n{len(df)} clients segmentés")
print(df[['nom', 'ville', 'recence_jours', 'frequence',
          'montant_total', 'score_total', 'segment']].to_string(index=False))

print("\n--- Stats par segment ---")
stats = df.groupby('segment').agg(
    nb_clients    =('nom',          'count'),
    panier_moyen  =('montant_total', 'mean'),
    recence_moy   =('recence_jours', 'mean')
).round(2)
print(stats)

# -----------------------------------------------------------------------------
# ENRICHISSEMENT — API DE GÉOCODAGE NOMINATIM
# -----------------------------------------------------------------------------
# On enrichit nos données avec une source externe : l'API Nominatim
# d'OpenStreetMap. Elle prend un nom de ville et renvoie ses coordonnées GPS.
#
# Pourquoi enrichir ?
# Les coordonnées lat/lon permettent de placer les clients sur une carte
# et d'analyser la répartition géographique par segment RFM.
#
# requests.get(url, headers) :
#   - url : l'adresse de l'API avec les paramètres (ville + pays)
#   - headers : User-Agent obligatoire pour Nominatim (identifie l'appli)
#
# time.sleep(1) : attend 1 seconde entre chaque appel — l'API Nominatim
#   est gratuite mais limite le débit à 1 requête/seconde.
# -----------------------------------------------------------------------------
def geocoder_ville(ville, pays_code, cache):
    """
    Prend un nom de ville et un code pays en entrée.
    Appelle l'API Nominatim pour obtenir les coordonnées GPS.
    Renvoie un tuple (latitude, longitude) ou (None, None) si non trouvé.

    Args:
        ville      : Nom de la ville (ex: 'Lyon')
        pays_code  : Code ISO-2 du pays (ex: 'FR')
        cache      : Dictionnaire pour éviter les appels redondants
    """
    cle = f"{ville}_{pays_code}"
    if cle in cache:
        return cache[cle]

    url = (
        f"https://nominatim.openstreetmap.org/search"
        f"?q={ville}&countrycodes={pays_code.lower()}&format=json&limit=1"
    )
    headers = {"User-Agent": "ecommerce-rfm-projet/1.0"}

    try:
        response = requests.get(url, headers=headers, timeout=5)
        data = response.json()
        if data:
            result = (float(data[0]['lat']), float(data[0]['lon']))
        else:
            result = (None, None)
    except Exception as e:
        print(f"  [WARN] Géocodage impossible pour '{ville}': {e}")
        result = (None, None)

    cache[cle] = result
    return result


# Test sur une seule ville avant de tout géocoder
lat_test, lon_test = geocoder_ville("Paris", "FR", {})
print(f"\nTest géocodage — Paris (FR) : lat={lat_test}, lon={lon_test}")

# Géocoder toutes les combinaisons ville/pays uniques
villes_uniques = df[['ville', 'pays_code']].drop_duplicates()
cache_coords = {}

print("\nGéocodage des villes :")
for _, row in villes_uniques.iterrows():
    lat, lon = geocoder_ville(row['ville'], row['pays_code'], cache_coords)
    cle = f"{row['ville']}_{row['pays_code']}"
    cache_coords[cle] = (lat, lon)
    print(f"  {row['ville']} ({row['pays_code']}) : lat={lat}, lon={lon}")
    time.sleep(1)  # respecter la limite de l'API

# Ajouter les coordonnées au DataFrame
# map() avec lambda : pour chaque ligne, on construit la clé ville_pays
# et on récupère la valeur correspondante dans le dictionnaire cache_coords
df['lat'] = df.apply(lambda r: cache_coords.get(f"{r['ville']}_{r['pays_code']}", (None, None))[0], axis=1)
df['lon'] = df.apply(lambda r: cache_coords.get(f"{r['ville']}_{r['pays_code']}", (None, None))[1], axis=1)

print("\nDonnées enrichies (extrait) :")
print(df[['nom', 'ville', 'pays_code', 'lat', 'lon']].head(8).to_string(index=False))

# -----------------------------------------------------------------------------
# VISUALISATION — GRAPHIQUES MATPLOTLIB
# -----------------------------------------------------------------------------
# Vocabulaire matplotlib :
#   - figure (fig) : le cadre global, comme une feuille de papier
#   - axes (ax)    : un graphique individuel dans la figure
#   - subplots(1, 2) : 1 ligne, 2 colonnes de graphiques
#   - figsize=(14, 5) : dimensions en pouces (largeur, hauteur)
#
# savefig() : sauvegarde le graphique en PNG
# tight_layout() : ajuste automatiquement les marges
# -----------------------------------------------------------------------------

# Couleurs par segment (cohérentes avec le dashboard)
colors = {
    'VIP':          '#2ecc71',   # vert
    'Fidele':       '#3498db',   # bleu
    'A reactiver':  '#f39c12',   # orange
    'Endormi':      '#e74c3c'    # rouge
}

# --- Graphique 1 : répartition des segments + panier moyen par segment ---
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
fig.suptitle('Analyse RFM — E-commerce de Mode', fontsize=14, fontweight='bold')

# Camembert (gauche) : répartition des clients par segment
segment_counts = df['segment'].value_counts()
seg_colors = [colors.get(s, '#95a5a6') for s in segment_counts.index]
axes[0].pie(
    segment_counts.values,
    labels=segment_counts.index,
    autopct='%1.0f%%',
    colors=seg_colors,
    startangle=90
)
axes[0].set_title('Répartition des segments')

# Barres (droite) : panier moyen par segment
segment_stats = df.groupby('segment')['montant_total'].mean().round(2)
segment_stats = segment_stats.reindex(
    [s for s in ['VIP', 'Fidele', 'A reactiver', 'Endormi'] if s in segment_stats.index]
)
bar_colors = [colors.get(s, '#95a5a6') for s in segment_stats.index]
bars = axes[1].bar(segment_stats.index, segment_stats.values, color=bar_colors)
axes[1].set_title('Panier moyen par segment (€)')
axes[1].set_ylabel('€')
# Afficher la valeur sur chaque barre
for bar, val in zip(bars, segment_stats.values):
    axes[1].text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 5,
                 f'{val:.0f}€', ha='center', va='bottom', fontsize=9)

plt.tight_layout()
plt.savefig('rfm_segments.png', dpi=150)
# plt.show()  # décommenter pour afficher à l'écran
print("\nGraphique sauvegardé : rfm_segments.png")

# --- Graphique 2 : carte des clients par segment (lon/lat) ---
# scatter() place des points sur un graphique x/y.
# Ici x = longitude, y = latitude. Ce n'est pas une vraie carte
# géographique mais donne une idée de la répartition spatiale des clients.
# annotate() ajoute une étiquette à côté d'un point (nom de ville).
fig, ax = plt.subplots(figsize=(12, 8))
ax.set_facecolor('#f0f4f8')

for segment in ['VIP', 'Fidele', 'A reactiver', 'Endormi']:
    subset = df[(df['segment'] == segment) & df['lat'].notna()]
    ax.scatter(
        subset['lon'], subset['lat'],
        label=segment,
        c=colors.get(segment, '#95a5a6'),
        s=120,     # taille des points
        alpha=0.8, # transparence (0=invisible, 1=opaque)
        edgecolors='white',
        linewidths=0.5,
        zorder=3
    )

# Noms des villes uniques à côté des points
for ville in df['ville'].unique():
    subset_ville = df[df['ville'] == ville]
    row = subset_ville.iloc[0]
    if pd.notna(row['lat']):
        ax.annotate(
            ville,
            (row['lon'], row['lat']),
            textcoords="offset points",
            xytext=(6, 4),
            fontsize=7,
            color='#333',
            zorder=4
        )

ax.set_title('Carte des clients par segment RFM', fontsize=13, fontweight='bold')
ax.set_xlabel('Longitude')
ax.set_ylabel('Latitude')
ax.legend(title='Segment', loc='upper right')
ax.grid(True, linestyle='--', alpha=0.4)
plt.tight_layout()
plt.savefig('rfm_carte.png', dpi=150)
# plt.show()  # décommenter pour afficher à l'écran
print("Carte sauvegardée : rfm_carte.png")

# -----------------------------------------------------------------------------
# ÉCRITURE EN BASE — TABLE rfm_enrichi
# -----------------------------------------------------------------------------
# On écrit les résultats enrichis (avec lat/lon) dans une nouvelle table MySQL.
#
# cursor.execute() avec %s : les %s sont des placeholders remplacés par
#   les valeurs du tuple passé en 2e argument. Plus sûr que la concaténation
#   de chaînes car cela protège contre les injections SQL.
#
# conn.commit() : valide les modifications. MySQL fonctionne en mode
#   transactionnel — les INSERT sont temporaires tant qu'on ne commit pas.
# -----------------------------------------------------------------------------
cursor.execute("DROP TABLE IF EXISTS rfm_enrichi")
cursor.execute("""
    CREATE TABLE rfm_enrichi (
        client_id    INT,
        nom          VARCHAR(150),
        ville        VARCHAR(100),
        pays_code    CHAR(2),
        lat          DECIMAL(9,6),
        lon          DECIMAL(9,6),
        recence_jours  INT,
        frequence      INT,
        montant_total  DECIMAL(10,2),
        score_r        INT,
        score_f        INT,
        score_m        INT,
        score_total    INT,
        segment        VARCHAR(30)
    )
""")

# Insérer les données ligne par ligne
# iterrows() parcourt le DataFrame ligne par ligne et retourne (index, Series)
for _, row in df.iterrows():
    cursor.execute("""
        INSERT INTO rfm_enrichi
        (client_id, nom, ville, pays_code, lat, lon,
         recence_jours, frequence, montant_total,
         score_r, score_f, score_m, score_total, segment)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, (
        int(row['client_id']),
        row['nom'],
        row['ville'],
        row['pays_code'],
        float(row['lat'])  if pd.notna(row['lat'])  else None,
        float(row['lon'])  if pd.notna(row['lon'])  else None,
        int(row['recence_jours']),
        int(row['frequence']),
        float(row['montant_total']),
        int(row['score_r']),
        int(row['score_f']),
        int(row['score_m']),
        int(row['score_total']),
        row['segment']
    ))

conn.commit()
print("\nRésultats enrichis sauvegardés dans la table rfm_enrichi")

# -----------------------------------------------------------------------------
# FERMETURE
# -----------------------------------------------------------------------------
# Toujours fermer le cursor et la connexion quand on a terminé.
# Des connexions laissées ouvertes peuvent saturer le serveur MySQL
# et bloquer les autres utilisateurs.
# -----------------------------------------------------------------------------
cursor.close()
conn.close()
print("Connexion fermée.")

print("\n=== PIPELINE TERMINÉ ===")
print("Fichiers générés : rfm_segments.png, rfm_carte.png")
print("Table créée dans MySQL : rfm_enrichi")
print("Lancez maintenant le dashboard : python dashboard.py")
