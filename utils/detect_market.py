"""
Module de détection des régimes de marché basé sur l'économophysique.

Ce module implémente la classe MarketRegimeDetector qui combine plusieurs
indicateurs économophysiques pour identifier les trois régimes principaux
du marché et adapter la stratégie de trading en conséquence.

Les trois régimes identifiés sont:
    1. CRISE (CRISIS): Volatilité extrême, queues épaisses, désordre maximal
    2. TENDANCE (TRENDING): Mémoire longue, persistance, ordre structuré
    3. RETOUR À LA MOYENNE (MEAN_REVERTING): Anti-persistance, cycles réguliers

Auteur: Équipe de Développement
Version: 1.0.0
"""

import pandas as pd


class MarketRegimeDetector:
    """
    Détecteur intelligent de régimes de marché basé sur l'économophysique.
    
    Cette classe analyse les propriétés statistiques et économophysiques des rendements
    pour identifier automatiquement les régimes de marché. Elle combine des seuils
    adaptatifs basés sur les quantiles plutôt que des valeurs fixes, ce qui la rend
    robuste à différentes conditions de marché.
    
    Attributes:
        volatility_threshold (float): Quantile de volatilité pour déclencher une crise.
                                      Par défaut: 0.8 (80e percentile).
        entropy_threshold (float): Quantile d'entropie pour déclencher une crise.
                                   Par défaut: 0.8 (80e percentile).
        hurst_trend (float): Seuil d'exposant de Hurst pour identifier une tendance.
                             Par défaut: 0.6 (persistance modérée à forte).
        hurst_mean_revert (float): Seuil d'exposant de Hurst pour retour à la moyenne.
                                   Par défaut: 0.4 (anti-persistance).
    
    Exemple d'utilisation:
        >>> detector = MarketRegimeDetector()
        >>> regimes = detector.detect_regime(features_df)
        >>> print(regimes['dominant_regime'].value_counts())
    """
    
    def __init__(self, volatility_threshold=0.8, entropy_threshold=0.8, 
                 hurst_trend=0.6, hurst_mean_revert=0.4):
        """
        Initialise le détecteur de régimes avec les paramètres de seuils.
        
        Args:
            volatility_threshold (float, optionnel): Quantile de volatilité (0-1).
                                                     Par défaut: 0.8 (80e percentile).
            entropy_threshold (float, optionnel): Quantile d'entropie (0-1).
                                                  Par défaut: 0.8 (80e percentile).
            hurst_trend (float, optionnel): Seuil de Hurst pour tendance.
                                            Par défaut: 0.6.
            hurst_mean_revert (float, optionnel): Seuil de Hurst pour mean-reversion.
                                                  Par défaut: 0.4.
        
        Notes:
            - Les seuils de quantiles (0-1) permettent une adaptation automatique.
            - Les seuils de Hurst sont des valeurs absolues (pas des quantiles).
            - Ces valeurs par défaut reflètent des paramètres expérimentaux robustes.
        """
        self.volatility_threshold = volatility_threshold
        self.entropy_threshold = entropy_threshold
        self.hurst_trend = hurst_trend
        self.hurst_mean_revert = hurst_mean_revert
    
    def detect_regime(self, features_df):
        """
        Détecte le régime de marché pour chaque timestamp en combinant tous les indicateurs.
        
        Processus de détection:
            1. Calcule les quantiles dynamiques pour volatilité et entropie
            2. Évalue chaque condition de régime (crise, tendance, mean-revert)
            3. Crée des scores binaires (0 ou 1) pour chaque régime
            4. Détermine le régime dominant avec priorité aux crises
        
        Règles de détection:
            
            A. CRISE (priorité maximale):
               - Exposant de queue < 2.5 (queues très épaisses) OU
               - Kurtosis > 3 (événements extrêmes abondants) OU
               - Volatilité > 80e percentile OU
               - Entropie > 80e percentile
            
            B. TENDANCE (si pas de crise):
               - Hurst > 0.6 (persistance modérée à forte) ET
               - Entropie < 40e percentile (ordre, pas de chaos) ET
               - Volatilité < 60e percentile (calme relatif)
            
            C. MEAN-REVERTING (si pas de crise/tendance):
               - Hurst < 0.4 (anti-persistance) ET
               - Volatilité > 40e percentile (mais moins qu'une crise)
            
            D. NEUTRAL: Aucune condition satisfaite
        
        Args:
            features_df (pd.DataFrame): DataFrame contenant les 6 indicateurs calculés.
                                       Colonnes requises: 'volatility', 'shannon_entropy',
                                       'tail_exponent', 'kurtosis', 'hurst'.
        
        Returns:
            pd.DataFrame: DataFrame des régimes avec structure:
                         - Index: DatetimeIndex (même que features_df)
                         - Colonnes:
                           * 'crisis_score': 1 si crise, 0 sinon
                           * 'trend_score': 1 si tendance, 0 sinon
                           * 'mean_revert_score': 1 si mean-revert, 0 sinon
                           * 'dominant_regime': Régime principal ('CRISIS', 'TRENDING',
                                               'MEAN_REVERTING', 'NEUTRAL')
        
        Notes:
            - Les seuils de quantiles s'adaptent dynamiquement à l'historique.
            - La priorité est donnée aux crises (les risques extrêmes dominent).
            - Un seul régime dominant par timestamp (pas de régimes mixtes).
        
        Exemple:
            >>> regimes = detector.detect_regime(features)
            >>> print(regimes.tail(10))
            >>> print(regimes['dominant_regime'].value_counts())
            NEUTRAL           150
            TRENDING           80
            MEAN_REVERTING     45
            CRISIS             25
        """
        # Crée un DataFrame pour stocker les signaux de régimes
        regime_signals = pd.DataFrame(index=features_df.index)
        
        # ===== SEUILS DYNAMIQUES (adaptés à l'historique) =====
        vol_quantile = features_df['volatility'].quantile(self.volatility_threshold)
        entropy_quantile = features_df['shannon_entropy'].quantile(self.entropy_threshold)
        entropy_low_quantile = features_df['shannon_entropy'].quantile(0.4)
        vol_low_quantile = features_df['volatility'].quantile(0.6)
        
        # ===== RÉGIME 1: CRISE =====
        # Volatilité extrême + fat tails + désordre maximal
        crisis_conditions = (
            (features_df['tail_exponent'] < 2.5) |  # Queues épaisses = risque extrême
            (features_df['kurtosis'] > 3) |         # Événements rares et extrêmes
            (features_df['volatility'] > vol_quantile) |  # Volatilité haute
            (features_df['shannon_entropy'] > entropy_quantile)  # Marché chaotique
        )
        
        # ===== RÉGIME 2: TENDANCE =====
        # Persistance + ordre + faible volatilité
        trending_conditions = (
            (features_df['hurst'] > self.hurst_trend) &          # Persistance (H > 0.6)
            (features_df['shannon_entropy'] < entropy_low_quantile) &  # Ordre structuré
            (features_df['volatility'] < vol_low_quantile)  # Calme relatif
        )
        
        # ===== RÉGIME 3: MEAN-REVERTING =====
        # Anti-persistance + volatilité modérée
        mean_reverting_conditions = (
            (features_df['hurst'] < self.hurst_mean_revert) &    # Anti-persistance (H < 0.4)
            (features_df['volatility'] > features_df['volatility'].quantile(0.4))  # Vol modérée
        )
        
        # ===== SCORES COMPOSITES =====
        # Convertit les conditions booléennes en scores binaires (0 ou 1)
        regime_signals['crisis_score'] = crisis_conditions.astype(int)
        regime_signals['trend_score'] = trending_conditions.astype(int)
        regime_signals['mean_revert_score'] = mean_reverting_conditions.astype(int)
        
        # ===== RÉGIME DOMINANT =====
        # Applique la logique de priorité (crise > tendance > mean-revert > neutral)
        regime_signals['dominant_regime'] = self._get_dominant_regime(regime_signals)
        
        return regime_signals
    
    def _get_dominant_regime(self, regime_signals):
        """
        Détermine le régime dominant avec logique de priorité.
        
        Priorités (du plus haut au plus bas):
            1. CRISIS : Doit être gérée immédiatement (préservation du capital)
            2. TRENDING : Opportunité de profit (si pas de crise)
            3. MEAN_REVERTING : Stratégie anti-cyclique modérée
            4. NEUTRAL : Aucune condition significative
        """
        dominant = []
        for idx, row in regime_signals.iterrows():
            # Hiérarchie de priorité stricte
            if row['crisis_score'] == 1:
                dominant.append('CRISIS')
            elif row['trend_score'] == 1:
                dominant.append('TRENDING')
            elif row['mean_revert_score'] == 1:
                dominant.append('MEAN_REVERTING')
            else:
                dominant.append('NEUTRAL')
        return dominant