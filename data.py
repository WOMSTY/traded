"""
Module de gestion du téléchargement et cachage des données financières.

Ce module implémente les fonctions essentielles pour :
    - Télécharger les données historiques OHLC (Open, High, Low, Close) depuis Yahoo Finance
    - Cacher localement les données pour éviter les téléchargements répétés
    - Gérer les erreurs de connexion et les données manquantes
    - Fournir une interface uniforme d'accès aux données financières

Les données sont cachées dans un répertoire 'data/' local avec un fichier CSV par ticker.
Cela permet une exécution rapide et autonome sans dépendance réseau après le premier 
téléchargement.

Auteur: Équipe de Développement
Version: 1.0.0
"""

import os
import pandas as pd
import yfinance as yf


def get_data(tickers, start_date='2010-01-01', end_date='2023-12-31'):
    """
    Télécharge les données historiques OHLC pour une liste de tickers avec mise en cache locale.
    
    Cette fonction implémente un système de cachage intelligent :
    - Vérifie d'abord si les données sont disponibles localement
    - Si présentes, les charge depuis le cache (rapide)
    - Si absentes, télécharge depuis Yahoo Finance et les sauvegarde en cache
    - Gère les erreurs de téléchargement gracieusement
    
    Processus:
        1. Crée le répertoire 'data/' s'il n'existe pas
        2. Pour chaque ticker:
           a. Vérifie si {ticker}.csv existe dans 'data/'
           b. Si oui: charge le fichier CSV (très rapide)
           c. Si non: télécharge via yfinance et sauvegarde en cache
           d. Si erreur: affiche le message et continue avec le ticker suivant
        3. Retourne un dictionnaire contenant tous les DataFrames chargés
    
    Args:
        tickers (list[str]): Liste des symboles boursiers à télécharger.
                            Exemples: ['SPY', 'QQQ', 'GLD', 'AAPL', 'GOOGL'].
        start_date (str, optionnel): Date de début au format YYYY-MM-DD.
                                     Par défaut: '2010-01-01' (13 ans d'historique).
        end_date (str, optionnel): Date de fin au format YYYY-MM-DD.
                                   Par défaut: '2023-12-31'.
    
    Returns:
        dict: Dictionnaire avec structure {ticker: DataFrame}.
              Clés: Symboles des tickers (ex: 'SPY', 'QQQ', 'GLD').
              Valeurs: DataFrames pandas contenant les données OHLC.
                      Colonnes: Open, High, Low, Close, Volume (MultiIndex si plusieurs tickers)
                      Index: DatetimeIndex avec les dates de trading.
    
    Side Effects:
        - Crée le répertoire 'data/' dans le répertoire courant
        - Sauvegarde un fichier CSV pour chaque ticker téléchargé: 'data/{ticker}.csv'
        - Affiche des messages de progression dans la console
        - Peut afficher des avertissements de yfinance si données manquantes
    
    Gestion des erreurs:
        - Si un ticker ne peut pas être téléchargé : affiche l'erreur et continue
        - Si yfinance retourne des données vides : affiche un warning et continue
        - Si la création du répertoire échoue : l'exception est propagée
    
    Notes sur les données:
        - Les données OHLC proviennent de Yahoo Finance (fiabilité généralement bonne)
        - Le cache local (fichiers CSV) est la source de vérité après le 1er téléchargement
        - Aucune mise à jour du cache n'est effectuée (cas d'usage : données historiques stables)
        - Les données sont indexées par date de trading (pas les jours non-trading)
    
    Performance:
        - Première exécution: 10-30 secondes (dépend du nombre de tickers et de la bande passante)
        - Exécutions suivantes: < 1 seconde (chargement depuis cache)
    
    Exemple d'utilisation basique:
        >>> data = get_data(['SPY', 'QQQ', 'GLD'])
        >>> spy_df = data['SPY']
        >>> print(spy_df.shape)  # Affiche (nombre de jours, 5)
        >>> print(spy_df.head())
    
    Exemple avec plage de dates personnalisée:
        >>> recent_data = get_data(
        ...     ['AAPL', 'MSFT'],
        ...     start_date='2022-01-01',
        ...     end_date='2023-12-31'
        ... )
        >>> print(recent_data['AAPL'])
    
    Exemple avec gestion d'erreurs:
        >>> tickers = ['SPY', 'INVALID_TICKER', 'GLD']
        >>> data = get_data(tickers)
        >>> # Les deux tickers valides seront téléchargés, INVALID_TICKER sera ignoré
        >>> print(data.keys())  # ['SPY', 'GLD']
    
    Structure des données retournées:
        MultiIndex DataFrame avec:
        - Index (lignes): Dates de trading (DatetimeIndex)
        - Colonnes: Open, High, Low, Close, Volume pour chaque ticker
        - Valeurs: Données OHLCV historiques (floats pour OHLC, int pour Volume)
    
    Exemple de structure retournée pour data['SPY']:
                         Open    High     Low   Close     Volume
        Date
        2010-01-04    113.33  113.39  109.80  113.33  118944600
        2010-01-05    113.71  116.28  113.20  115.51  111876600
        2010-01-06    115.87  116.00  114.63  114.89   63737200
        ...
    """
    data_dir = 'data'
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)
        print(f"Répertoire '{data_dir}/' créé pour le cachage des données.")

    all_data = {}
    
    for ticker in tickers:
        file_path = os.path.join(data_dir, f'{ticker}.csv')
        
        # ===== TENTATIVE 1: Charger du cache =====
        if os.path.exists(file_path):
            print(f"✓ Chargement des données en cache pour {ticker}...")
            try:
                all_data[ticker] = pd.read_csv(file_path, header=[0, 1], index_col=0, parse_dates=True)
            except Exception as e:
                print(f"  ⚠ Erreur lors de la lecture du cache pour {ticker}: {e}")
                print(f"  → Nouvelle tentative de téléchargement...")
                # Continuer vers le téléchargement
        
        # ===== TENTATIVE 2: Télécharger depuis Yahoo Finance =====
        if ticker not in all_data:
            print(f"📥 Téléchargement des données pour {ticker}...")
            print(f"   Période: {start_date} à {end_date}")
            try:
                data = yf.download(ticker, start=start_date, end=end_date)
                
                if not data.empty:
                    # Sauvegarde en cache
                    data.to_csv(file_path)
                    all_data[ticker] = data
                    print(f"   ✓ {len(data)} jours de données téléchargées et mises en cache.")
                else:
                    print(f"   ⚠ Aucune donnée trouvée pour {ticker} sur la période spécifiée.")
                    
            except Exception as e:
                print(f"   ❌ ERREUR: Impossible de télécharger {ticker}: {str(e)}")
                print(f"   → Le ticker sera omis de l'analyse.")

    # Affiche un résumé final
    if all_data:
        print(f"\n✓ Total: {len(all_data)} actif(s) chargé(s) avec succès.")
    else:
        print("\n❌ ERREUR CRITIQUE: Aucune donnée n'a pu être chargée!")
        print("   Vérifiez la connexion internet et les symboles des tickers.")
    
    return all_data