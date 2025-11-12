"""
Module principal d'orchestration du pipeline d'analyse économophysique.

Ce module sert de point d'entrée à tout le système d'analyse. Il :
    1. Charge les données financières (prix OHLC) via Yahoo Finance
    2. Calcule les indicateurs économophysiques pour chaque actif
    3. Génère et sauve les visualisations des indicateurs
    4. Organise l'ensemble du flux de travail analytique

Le pipeline est conçu pour fonctionner de manière autonome et entièrement automatisée.
Les données sont cachées localement pour éviter les téléchargements répétés.

Modules dépendants:
    - data.py : Gestion du téléchargement et cachage des données
    - features.py : Calcul des indicateurs économophysiques
    - matplotlib : Visualisation des résultats

Auteur: Équipe de Développement
Version: 1.0.0
"""

import os
import pandas as pd
import matplotlib.pyplot as plt
from data import get_data
from features import calculate_features


def plot_features(features_df, ticker):
    """
    Génère et sauvegarde les graphiques des indicateurs économophysiques principaux.
    
    Cette fonction crée une figure avec trois sous-graphiques montrant :
    1. La volatilité glissante sur 20 jours
    2. L'exposant de Hurst avec ligne de référence (0.5 = marche aléatoire)
    3. L'exposant de queue (Hill estimator) sur 252 jours
    
    Processus:
        1. Crée le répertoire 'plots/' s'il n'existe pas
        2. Génère une figure matplotlib avec disposition 3x1
        3. Trace chaque indicateur sur son subplot
        4. Ajoute les labels, titres et grille
        5. Sauvegarde la figure en PNG
        6. Ferme la figure (libère la mémoire)
    
    Args:
        features_df (pd.DataFrame): DataFrame contenant les indicateurs calculés avec
                                    les colonnes: 'volatility', 'hurst', 'tail_exponent'.
        ticker (str): Symbole boursier pour l'identification (ex: 'SPY', 'QQQ', 'GLD').
                      Utilisé pour le nom du fichier de sortie.
    
    Returns:
        None: La fonction effectue une sauvegarde en fichier et n'affiche pas.
    
    Side Effects:
        - Crée un répertoire 'plots/' dans le répertoire courant
        - Sauvegarde un fichier PNG: plots/{ticker}_features.png
        - Affiche un message de confirmation dans la console
        - Libère les ressources matplotlib
    
    Notes:
        - La ligne en pointillés rouges (H=0.5) sur l'exposant de Hurst indique 
          la marche aléatoire (pas de persistance).
        - Les trois fenêtres ont un axe X partagé (sharex=True) pour faciliter 
          la comparaison temporelle.
        - La figure est serrée (tight_layout) pour une meilleure présentation.
    
    Exemple:
        >>> features = calculate_features(df, 'SPY')
        >>> plot_features(features, 'SPY')
        Plot saved to plots/SPY_features.png
    """
    plots_dir = 'plots'
    if not os.path.exists(plots_dir):
        os.makedirs(plots_dir)

    # Création d'une figure avec 3 sous-graphiques partageant le même axe X
    fig, axes = plt.subplots(3, 1, figsize=(14, 12), sharex=True)
    fig.suptitle(f'Indicateurs Économophysiques pour {ticker}', fontsize=16)

    # Graphique 1 : Volatilité glissante (20 jours)
    features_df['volatility'].plot(ax=axes[0], title='Volatilité Glissante (20 jours)', color='steelblue')
    axes[0].grid(True, alpha=0.3)
    axes[0].set_ylabel('Volatilité')

    # Graphique 2 : Exposant de Hurst (100 jours)
    features_df['hurst'].plot(ax=axes[1], title='Exposant de Hurst (100 jours)', color='darkgreen')
    axes[1].axhline(0.5, color='r', linestyle='--', label='Marche Aléatoire (H=0.5)', linewidth=2)
    axes[1].axhline(0.6, color='orange', linestyle=':', label='Seuil Tendanciel (H=0.6)', linewidth=1.5)
    axes[1].legend(loc='best')
    axes[1].grid(True, alpha=0.3)
    axes[1].set_ylabel('Exposant de Hurst')

    # Graphique 3 : Exposant de Queue (Hill Estimator, 252 jours)
    features_df['tail_exponent'].plot(ax=axes[2], title='Exposant de Queue (Estimateur de Hill, 252 jours)', 
                                       color='darkred')
    axes[2].axhline(2.5, color='r', linestyle='--', label='Seuil Alerte Crise', linewidth=2)
    axes[2].legend(loc='best')
    axes[2].grid(True, alpha=0.3)
    axes[2].set_ylabel('Exposant de Queue')
    axes[2].set_xlabel('Date')

    # Ajustement de la disposition et sauvegarde
    plt.tight_layout(rect=[0, 0.03, 1, 0.95])

    plot_path = os.path.join(plots_dir, f'{ticker}_features.png')
    plt.savefig(plot_path, dpi=100, bbox_inches='tight')
    print(f"Graphique sauvegardé : {plot_path}")
    plt.close()


def main():
    """
    Fonction principale orchestrant l'ensemble du pipeline d'analyse.
    
    Procédure complète:
        1. Définit la liste des actifs à analyser (SPY, QQQ, GLD)
        2. Télécharge (ou charge du cache) les données historiques
        3. Combine les données en un DataFrame MultiIndex unique
        4. Pour chaque actif:
           a. Calcule tous les indicateurs économophysiques
           b. Affiche les premières lignes pour validation
           c. Génère et sauvegarde les graphiques
    
    Gestion des erreurs:
        - Vérifie que les données ont bien été chargées avant continuation
        - Termine gracieusement si aucune donnée n'est disponible
    
    Dépendances:
        - data.get_data() : Charge les données historiques
        - features.calculate_features() : Calcule les indicateurs
        - plot_features() : Génère les visualisations
    
    Output:
        - Affichage console : Logs de progression et statistiques
        - Fichiers : Graphiques PNG dans le répertoire 'plots/'
    
    Exemple:
        >>> main()
        Processing SPY...
        Features for SPY (head):
        ...
        Plot saved to plots/SPY_features.png
    """
    # ===== ÉTAPE 1: Définition des actifs à analyser =====
    tickers = ['SPY', 'QQQ', 'GLD']
    print(f"Pipeline d'analyse économophysique")
    print(f"Actifs à analyser: {', '.join(tickers)}")
    print("-" * 60)

    # ===== ÉTAPE 2: Chargement des données =====
    print("\n[1/3] Chargement des données financières...")
    data = get_data(tickers)

    if not data:
        print("ERREUR: Aucune donnée chargée. Arrêt du programme.")
        return

    print(f"✓ Données chargées avec succès pour {len(data)} actif(s)")

    # ===== ÉTAPE 3: Combinaison des données =====
    print("\n[2/3] Préparation de la structure de données...")
    # Concatène tous les DataFrames en colonnes MultiIndex
    all_df = pd.concat(data.values(), axis=1, keys=data.keys())
    # Échange les niveaux pour avoir (Close/Open/etc, Ticker) au lieu de (Ticker, Close/Open/etc)
    all_df.columns = all_df.columns.swaplevel(0, 1)
    print(f"✓ Structure MultiIndex créée: {all_df.shape[0]} jours × {all_df.shape[1]} colonnes")

    # ===== ÉTAPE 4: Calcul et visualisation pour chaque actif =====
    print("\n[3/3] Calcul des indicateurs et génération des graphiques...")
    for i, ticker in enumerate(tickers, 1):
        print(f"\n  Traitement {i}/{len(tickers)}: {ticker}")
        
        # Calcule les indicateurs économophysiques
        features = calculate_features(all_df, ticker)

        # Affichage de validation
        print(f"  Indicateurs calculés (aperçu):")
        print(features.head(10).to_string())

        # Génération des graphiques
        plot_features(features, ticker)

    # ===== FINALISATION =====
    print("\n" + "=" * 60)
    print("✓ Pipeline d'analyse terminé avec succès!")
    print(f"  Graphiques sauvegardés dans: ./plots/")
    print("=" * 60)


if __name__ == '__main__':
    main()
