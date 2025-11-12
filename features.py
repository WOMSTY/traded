"""
Module de calcul des indicateurs économophysiques.

Ce module implémente le calcul d'une suite d'indicateurs statistiques et économophysiques
pour l'analyse des données financières. Ces indicateurs sont essentiels pour:
    - Détecter les régimes de marché (crise, tendance, retour à la moyenne)
    - Évaluer le risque systémique des actifs
    - Identifier les anomalies et comportements extrêmes du marché

Les indicateurs calculés s'appuient sur:
    - La volatilité : mesure de la variabilité des rendements
    - L'entropie de Shannon : mesure du désordre/imprédictibilité
    - L'exposant de Hurst : indicateur de persistance/anti-persistance
    - L'exposant de queue : évaluation des événements extrêmes (fat tails)
    - L'asymétrie (skewness) : orientation des queues de distribution
    - L'aplatissement (kurtosis) : intensité des événements extrêmes

Auteur: De Martelaer Elie
Date: 2025-12-11
Version: 1.0.0
"""

import pandas as pd
import numpy as np
from scipy.stats import entropy, skew, kurtosis
import nolds


def rolling_volatility(data, ticker, window=20):
    """
    Calcule la volatilité glissante (écart-type des rendements).
    
    La volatilité est une mesure fondamentale du risque, quantifiant la variabilité
    des rendements d'un actif sur une période donnée. Une volatilité élevée indique
    une grande incertitude et une forte variabilité des prix.
    
    Args:
        data (pd.DataFrame): DataFrame contenant les données OHLC avec structure MultiIndex 
                             (niveau 0: 'Close', niveau 1: ticker).
        ticker (str): Symbole boursier (ex: 'SPY', 'QQQ', 'GLD').
        window (int, optionnel): Fenêtre temporelle en jours pour le calcul glissant.
                                 Par défaut: 20 jours (1 mois de trading).
    
    Returns:
        pd.Series: Série pandas contenant la volatilité glissante.
                   Les N-1 premières valeurs sont NaN (où N = window).
                   
    Notes:
        - Utilise l'écart-type des rendements logarithmiques quotidiens.
        - Une fenêtre de 20 jours correspond à un mois de données de marché.
        
    Exemple:
        >>> volatility = rolling_volatility(df, 'SPY', window=30)
        >>> print(volatility.iloc[30])  # Volatilité au 30e jour
    """
    return data[('Close', ticker)].pct_change().rolling(window=window).std()

def shannon_entropy(data, ticker, window=128, bins=10):
    """
    Calcule l'entropie de Shannon glissante des rendements.
    
    L'entropie de Shannon mesure le niveau de désordre ou d'imprévisibilité dans 
    les rendements. Une entropie élevée indique un marché chaotique et imprévisible,
    tandis qu'une faible entropie suggère des régularités et des patterns prévisibles.
    
    Cette métrique est issue de la théorie de l'information et aide à identifier
    les régimes de marché structurés (tendance) versus chaotiques (crise).
    
    Args:
        data (pd.DataFrame): DataFrame contenant les données OHLC avec structure MultiIndex.
        ticker (str): Symbole boursier (ex: 'SPY', 'QQQ', 'GLD').
        window (int, optionnel): Fenêtre temporelle pour le calcul glissant.
                                 Par défaut: 128 jours.
        bins (int, optionnel): Nombre de bins pour l'histogramme des rendements.
                               Par défaut: 10 bins.
    
    Returns:
        pd.Series: Série pandas contenant l'entropie de Shannon glissante.
                   Les valeurs initiales peuvent être NaN jusqu'à la première fenêtre complète.
    
    Notes:
        - L'entropie varie entre 0 (ordre parfait) et log(bins) (désordre maximum).
        - Un seuil typique de 1.5-2.0 distinguish les marchés ordonnés des chaotiques.
        
    Exemple:
        >>> entropy = shannon_entropy(df, 'SPY', window=128)
        >>> print(entropy.iloc[128])  # Entropie au 128e jour
    """
    returns = data[('Close', ticker)].pct_change().dropna()
    
    def get_entropy(x):
        """Calcule l'entropie pour une fenêtre donnée."""
        hist = np.histogram(x, bins=bins)[0]
        # Normalise l'histogramme pour obtenir une distribution de probabilité
        return entropy(hist / hist.sum())
    
    return returns.rolling(window=window).apply(get_entropy, raw=True)

def hurst_exponent(data, ticker, window=100):
    """
    Calcule l'exposant de Hurst glissant (Detrended Fluctuation Analysis).
    
    L'exposant de Hurst est un indicateur clé pour identifier la nature des mouvements
    de prix et la présence de mémoire longue dans les séries temporelles :
    
    - H = 0.5 : Marche aléatoire (mouvement brownien) - pas de persistance
    - H > 0.5 : Comportement persistant (tendanciel) - les mouvements passés influencent le futur
    - H < 0.5 : Comportement anti-persistant (retour à la moyenne) - inversion des tendances
    
    Args:
        data (pd.DataFrame): DataFrame contenant les données OHLC avec structure MultiIndex.
        ticker (str): Symbole boursier (ex: 'SPY', 'QQQ', 'GLD').
        window (int, optionnel): Fenêtre temporelle pour le calcul glissant.
                                 Par défaut: 100 jours.
    
    Returns:
        pd.Series: Série pandas contenant l'exposant de Hurst glissant.
                   Les valeurs initiales peuvent être NaN jusqu'à la fenêtre complète.
    
    Notes:
        - Utilise la méthode DFA (Detrended Fluctuation Analysis) via la librairie nolds.
        - Une valeur None/NaN indique que le calcul n'a pas pu être effectué (fenêtre trop petite).
        
    Exemple:
        >>> hurst = hurst_exponent(df, 'SPY', window=100)
        >>> print(hurst.iloc[100])  # Exposant de Hurst au 100e jour
    """
    returns = data[('Close', ticker)].pct_change().dropna()
    return returns.rolling(window=window).apply(lambda x: nolds.dfa(x) if len(x) >= window else np.nan, raw=True)

def tail_exponent(data, ticker, window=252, top_quantile=0.05):
    """
    Calcule l'exposant de queue glissant (estimateur de Hill).
    
    L'exposant de queue quantifie l'épaisseur des queues de distribution, un élément
    crucial pour évaluer le risque d'événements extrêmes (crash, rallies violents).
    
    - Exposant bas (< 2.0) : Queues très épaisses, forte probabilité d'événements extrêmes
    - Exposant modéré (2.0-3.0) : Queues normales avec quelques événements extrêmes
    - Exposant élevé (> 3.0) : Queues minces, événements extrêmes peu probables
    
    L'estimateur de Hill est l'une des méthodes les plus robustes pour estimer ce paramètre
    sur les données réelles avec des queues non-paramétriques.
    
    Args:
        data (pd.DataFrame): DataFrame contenant les données OHLC avec structure MultiIndex.
        ticker (str): Symbole boursier (ex: 'SPY', 'QQQ', 'GLD').
        window (int, optionnel): Fenêtre temporelle pour le calcul glissant.
                                 Par défaut: 252 jours (1 année de trading).
        top_quantile (float, optionnel): Fraction des observations extrêmes à utiliser.
                                         Par défaut: 0.05 (5% supérieurs).
    
    Returns:
        pd.Series: Série pandas contenant l'exposant de queue glissant.
                   Les valeurs NaN indiquent que le calcul n'a pas pu être effectué.
    
    Notes:
        - Utilise la valeur absolue des rendements pour capturer les deux queues.
        - Un seuil d'alerte : exposant < 2.5 indique un risque de crise.
        
    Exemple:
        >>> tail = tail_exponent(df, 'SPY', window=252)
        >>> print(tail.iloc[252])  # Exposant de queue au 252e jour
    """
    returns = data[('Close', ticker)].pct_change().abs().dropna()

    def hill_estimator(series):
        """
        Estime l'exposant de queue en utilisant l'estimateur de Hill.
        
        Cet estimateur maximise la vraisemblance basée sur les observations
        extrêmes du haut de la distribution.
        """
        if len(series) < 2 or np.isnan(series).all():
            return np.nan

        # Trie la série en ordre décroissant pour identifier les extrêmes
        sorted_series = np.sort(series)[::-1]

        # Détermine le nombre d'observations extrêmes à utiliser
        k = int(len(sorted_series) * top_quantile)
        if k < 2:
            return np.nan

        # Récupère les k observations les plus extrêmes
        top_k = sorted_series[:k]

        # Calcul de l'estimateur de Hill
        # α = (k-1) / Σ(ln(X_i / X_{k+1})) pour i=1..k-1
        log_sum = np.log(top_k[:-1] / top_k[-1]).sum()
        alpha = (k - 1) / log_sum if log_sum > 0 else np.nan
        return alpha

    return returns.rolling(window=window).apply(hill_estimator, raw=True)

def rolling_skewness(data, ticker, window=252):
    """
    Calcule l'asymétrie glissante (skewness) des rendements.
    
    L'asymétrie mesure l'orientation et la non-symétrie de la distribution des rendements :
    
    - Skewness = 0 : Distribution symétrique (comme la normale)
    - Skewness > 0 : Asymétrie positive (queue droite longue) - plus de hausses extrêmes
    - Skewness < 0 : Asymétrie négative (queue gauche longue) - plus de baisses extrêmes
    
    Une skewness négative élevée est un signal d'alerte pour les risques baissiers.
    
    Args:
        data (pd.DataFrame): DataFrame contenant les données OHLC avec structure MultiIndex.
        ticker (str): Symbole boursier (ex: 'SPY', 'QQQ', 'GLD').
        window (int, optionnel): Fenêtre temporelle pour le calcul glissant.
                                 Par défaut: 252 jours (1 année de trading).
    
    Returns:
        pd.Series: Série pandas contenant la skewness glissante.
    
    Exemple:
        >>> skew = rolling_skewness(df, 'SPY', window=252)
    """
    return data[('Close', ticker)].pct_change().rolling(window=window).skew()

def rolling_kurtosis(data, ticker, window=252):
    """
    Calcule l'aplatissement glissant (kurtosis) des rendements.
    
    Le kurtosis mesure l'importance des événements extrêmes (queues épaisses).
    La formule utilisée est l'excès de kurtosis (Fisher) :
    
    - Excès Kurtosis = 0 : Distribution normale (kurtosis de 3)
    - Excès Kurtosis > 0 : Queues épaisses (leptocurtique) - plus d'événements extrêmes
    - Excès Kurtosis < 0 : Queues fines (platycurtique) - moins d'événements extrêmes
    
    Un kurtosis élevé > 5 est un signal d'alerte indiquant des risques de crise.
    
    Args:
        data (pd.DataFrame): DataFrame contenant les données OHLC avec structure MultiIndex.
        ticker (str): Symbole boursier (ex: 'SPY', 'QQQ', 'GLD').
        window (int, optionnel): Fenêtre temporelle pour le calcul glissant.
                                 Par défaut: 252 jours (1 année de trading).
    
    Returns:
        pd.Series: Série pandas contenant le kurtosis glissant (excès de Fisher).
    
    Notes:
        - Cette implémentation retourne l'excès de kurtosis (kurtosis - 3).
        - Un kurtosis élevé indique que le modèle de gestion des risques doit être ajusté.
        
    Exemple:
        >>> kurt = rolling_kurtosis(df, 'SPY', window=252)
    """
    return data[('Close', ticker)].pct_change().rolling(window=window).kurt()

def calculate_features(df, ticker):
    """
    Calcule l'ensemble complet des indicateurs économophysiques pour un actif donné.
    
    Cette fonction est le point d'entrée principal pour l'extraction des caractéristiques
    économophysiques. Elle orchestr tous les calculs d'indicateurs et retourne un DataFrame
    consolidé prêt pour l'analyse des régimes de marché et les stratégies de trading.
    
    Les six indicateurs calculés sont:
    1. **Volatilité** : Variabilité des rendements (fenêtre: 20j)
    2. **Entropie de Shannon** : Niveau de désordre/imprédictibilité (fenêtre: 128j)
    3. **Exposant de Hurst** : Persistance et mémoire longue (fenêtre: 100j)
    4. **Exposant de Queue** : Épaisseur des queues (fenêtre: 252j)
    5. **Skewness** : Asymétrie de la distribution (fenêtre: 252j)
    6. **Kurtosis** : Intensité des événements extrêmes (fenêtre: 252j)
    
    Procédure:
        1. Création d'un DataFrame vide avec l'index de l'entrée
        2. Calcul itératif de chaque indicateur
        3. Attribution au DataFrame de sortie
        4. Retour du DataFrame consolidé
    
    Args:
        df (pd.DataFrame): DataFrame d'entrée contenant les données OHLC avec structure MultiIndex.
                           Structure attendue: MultiIndex(Level=('Close/Open/High/Low', 'Ticker'))
                           Index: DatetimeIndex (dates).
        ticker (str): Symbole boursier à analyser (ex: 'SPY', 'QQQ', 'GLD').

    Returns:
        pd.DataFrame: DataFrame contenant tous les indicateurs calculés.
                      Structure:
                      - Index: DatetimeIndex (même que df)
                      - Colonnes: ['volatility', 'shannon_entropy', 'hurst', 
                                   'tail_exponent', 'skewness', 'kurtosis']
                      - Les premières lignes peuvent contenir NaN (warm-up des fenêtres).
    
    Notes:
        - Les trois premiers indicateurs (volatilité, entropie, Hurst) utilisent des 
          fenêtres plus courtes pour une réactivité rapide aux changements.
        - Les trois derniers indicateurs utilisent une fenêtre d'un an (252j) pour
          la stabilité statistique.
        - Les valeurs NaN en début de série sont normales et reflètent le temps 
          nécessaire pour remplir chaque fenêtre.
    
    Exemple:
        >>> features = calculate_features(all_df, 'SPY')
        >>> print(features.head(20))  # Affiche les premières 20 lignes
        >>> print(features.describe())  # Statistiques descriptives
        >>> features.plot()  # Visualise tous les indicateurs
    
    Attention:
        - Assurez-vous que df contient au moins 252 jours de données pour une 
          stabilité optimale des indicateurs.
        - Les indicateurs dépendent de la structure MultiIndex du DataFrame d'entrée.
        - Les valeurs NaN sont propagées si les données d'entrée en contiennent.
    """
    features_df = pd.DataFrame(index=df.index)
    features_df['volatility'] = rolling_volatility(df, ticker)
    features_df['shannon_entropy'] = shannon_entropy(df, ticker)
    features_df['hurst'] = hurst_exponent(df, ticker)
    features_df['tail_exponent'] = tail_exponent(df, ticker)
    features_df['skewness'] = rolling_skewness(df, ticker)
    features_df['kurtosis'] = rolling_kurtosis(df, ticker)
    return features_df

