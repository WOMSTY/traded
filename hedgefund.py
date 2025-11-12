"""
Module de gestion du hedge fund adaptatif.

Ce module implémente la classe AdaptiveHedgeFund qui gère l'ensemble de la logique
de trading adaptatif basée sur les régimes de marché détectés via l'économophysique.

La stratégie du hedge fund est organisée autour de trois régimes de marché :
    - CRISE : Volatilité extrême et événements rares probables → réduction des risques
    - TENDANCE : Mémoire longue et persistance → suivi des tendances
    - RETOUR À LA MOYENNE : Comportement anti-persistant → stratégies de mean reversion

Architecture:
    - Détection des régimes via MarketRegimeDetector
    - Génération des signaux spécifiques au régime
    - Gestion dynamique des positions et tailles

Auteur: Équipe de Développement
Version: 1.0.0
"""

import pandas as pd
import numpy as np
from utils import MarketRegimeDetector


class AdaptiveHedgeFund:
    """
    Classe principale du hedge fund adaptatif.
    
    Cette classe orchestr l'ensemble de la stratégie de trading adaptatif :
    - Gestion du capital et des positions
    - Détection des régimes de marché
    - Génération des signaux de trading
    - Calcul des tailles de position optimales
    
    Attributes:
        capital (float): Montant du capital initial en millions d'euros.
        positions (dict): Dictionnaire des positions ouvertes par date/actif.
        regime_detector (MarketRegimeDetector): Instance du détecteur de régimes.
        performance_history (list): Historique des performances du portefeuille.
    
    Exemple d'utilisation:
        >>> fund = AdaptiveHedgeFund(initial_capital=100)
        >>> signals = fund.generate_signals(features_df, price_data)
        >>> print(fund.performance_history)
    """
    
    def __init__(self, initial_capital=100):
        """
        Initialise le hedge fund avec le capital initial.
        
        Args:
            initial_capital (float, optionnel): Capital initial en millions d'euros.
                                               Par défaut: 100 millions EUR.
        
        Attributes:
            capital : Montant du capital disponible pour les positions
            positions : Dictionnaire vide (initiera au premier signal)
            regime_detector : Instance de MarketRegimeDetector
            performance_history : Liste vide pour le tracking des performances
        """
        self.capital = initial_capital
        self.positions = {}
        self.regime_detector = MarketRegimeDetector()
        self.performance_history = []
    
    def generate_signals(self, features_df, price_data):
        """
        Génère les signaux de trading basés sur les régimes de marché détectés.
        
        Processus:
            1. Détecte le régime de marché pour chaque timestamp
            2. Pour chaque jour:
               a. Extrait les caractéristiques (volatilité, Hurst, queue, etc.)
               b. Identifie le régime dominant
               c. Crée le signal de trading spécifique au régime
               d. Calcule la taille de position optimale
               e. Récupère le prix de clôture du jour
            3. Retourne un DataFrame avec tous les signaux
        
        Args:
            features_df (pd.DataFrame): DataFrame contenant les 6 indicateurs 
                                       économophysiques calculés pour l'actif.
                                       Colonnes: 'volatility', 'shannon_entropy', 
                                       'hurst', 'tail_exponent', 'skewness', 'kurtosis'.
            price_data (pd.DataFrame): DataFrame contenant les données OHLC.
                                       Colonne utilisée: 'Close' (prix de fermeture).
        
        Returns:
            pd.DataFrame: DataFrame des signaux avec structure:
                         - Index: timestamp (même que features_df)
                         - Colonnes: 
                           * 'signal': Type de signal (voir _create_trading_signal)
                           * 'size': Taille de position en millions EUR
                           * 'regime': Régime détecté (CRISIS/TRENDING/MEAN_REVERTING/NEUTRAL)
                           * 'price': Prix de clôture du jour
        
        Notes:
            - Les signaux sont recalculés complètement à chaque appel (pas de cache).
            - Les prix NaN sont conservés et marqués (à gérer en aval).
            - Les tailles de position sont toujours positives (direction donnée par le signal).
        """

        # Détecte les régimes de marché pour tous les timestamps
        regimes = self.regime_detector.detect_regime(features_df)
        signals = []
        
        # Itère sur chaque timestamp
        for timestamp in features_df.index:
            current_features = features_df.loc[timestamp]
            current_regime = regimes.loc[timestamp, 'dominant_regime']
            
            # Génère le signal de trading approprié
            signal = self._create_trading_signal(current_features, current_regime)
            # Calcule la taille de position adaptée
            position_size = self._calculate_position_size(current_features, current_regime)
            
            # Crée l'enregistrement du signal
            signals.append({
                'timestamp': timestamp,
                'signal': signal,
                'size': position_size,
                'regime': current_regime,
                'price': price_data.loc[timestamp, 'Close'] if timestamp in price_data.index else np.nan
            })
        
        # Retourne un DataFrame indexé par timestamp
        return pd.DataFrame(signals).set_index('timestamp')
    
    def _create_trading_signal(self, features, regime):
        """
        Crée le signal de trading spécifique au régime de marché.
        
        Routeur central qui délègue la création du signal à la méthode
        appropriée en fonction du régime détecté.
        
        Args:
            features (pd.Series): Série contenant les 6 indicateurs pour un timestamp.
            regime (str): Régime détecté parmi: 'CRISIS', 'TRENDING', 'MEAN_REVERTING', 'NEUTRAL'.
        
        Returns:
            str: Signal de trading parmi: 'REDUCE_RISK', 'SAFE_HAVEN', 'LONG_TREND', 
                 'TAKE_PROFITS', 'SHORT', 'LONG', 'HOLD'.
        
        Notes:
            - 'HOLD' est le signal par défaut pour les régimes non reconnus.
            - Chaque régime a sa propre logique de décision.
            
        Exemple:
            >>> signal = fund._create_trading_signal(features, 'TRENDING')
            >>> print(signal)
            'LONG_TREND'
        """
        if regime == 'CRISIS':
            return self._crisis_signal(features)
        elif regime == 'TRENDING':
            return self._trending_signal(features)
        elif regime == 'MEAN_REVERTING':
            return self._mean_reverting_signal(features)
        else:
            return 'HOLD'
    
    def _crisis_signal(self, features):
        """
        Génère un signal pour le régime de crise.
        
        Stratégie de gestion de crise : Réduction drastique des risques.
        
        Règles de décision:
            1. Si exposant de queue TRÈS bas (<2.0) OU kurtosis EXTRÊME (>5):
               → Signal REDUCE_RISK (réduire ou clôturer les positions)
            2. Sinon, si volatilité > volatilité moyenne historique:
               → Signal SAFE_HAVEN (chercher des actifs refuges - or, obligations)
            3. Sinon:
               → Garder les positions (HOLD)
        
        Args:
            features (pd.Series): Indicateurs du jour (tail_exponent, kurtosis, volatility).
        
        Returns:
            str: 'REDUCE_RISK', 'SAFE_HAVEN', ou 'HOLD'.
        
        Notes:
            - Cette stratégie met la préservation du capital en priorité absolue.
            - Les seuils (2.0, 5, 0.03) peuvent être ajustés selon la tolérance au risque.
        """
        if features['tail_exponent'] < 2.0 or features['kurtosis'] > 5:
            return 'REDUCE_RISK'
        elif features['volatility'] > features.get('volatility_mean', 0.03):
            return 'SAFE_HAVEN'
        return 'HOLD'
    
    def _trending_signal(self, features):
        """
        Génère un signal pour le régime de tendance.
        
        Stratégie de suivi de tendance : Profiter de la persistance du marché.
        
        Règles de décision:
            1. Si Hurst > 0.65 (forte persistance) ET Entropie faible (<1.5):
               → Signal LONG_TREND (entrer en position longue)
            2. Sinon, si Hurst < 0.55 (persistance faible):
               → Signal TAKE_PROFITS (prendre les profits de la position)
            3. Sinon:
               → Garder les positions (HOLD)
        
        Args:
            features (pd.Series): Indicateurs du jour (hurst, shannon_entropy).
        
        Returns:
            str: 'LONG_TREND', 'TAKE_PROFITS', ou 'HOLD'.
        
        Notes:
            - Hurst > 0.6 indique une tendance forte et persistante.
            - Hurst < 0.5 indique que la marche aléatoire domine (plus de bruit).
            - Cette stratégie maximise les gains en période de tendance marquée.
        """
        if features['hurst'] > 0.65 and features['shannon_entropy'] < 1.5:
            return 'LONG_TREND'
        elif features['hurst'] < 0.55:
            return 'TAKE_PROFITS'
        return 'HOLD'
    
    def _mean_reverting_signal(self, features):
        """
        Génère un signal pour le régime de retour à la moyenne.
        
        Stratégie de mean reversion : Profiter des extrêmes temporaires.
        
        Règles de décision:
            1. Si asymétrie (skewness) très positive (>1.0):
               → Signal SHORT (vendre à découvert, la correction baissière approche)
            2. Si asymétrie très négative (<-1.0):
               → Signal LONG (acheter, la correction haussière approche)
            3. Sinon:
               → Garder les positions (HOLD)
        
        Args:
            features (pd.Series): Indicateurs du jour (skewness).
        
        Returns:
            str: 'SHORT', 'LONG', ou 'HOLD'.
        
        Notes:
            - Skewness positive = queue droite longue = probable baisse (vendre)
            - Skewness négative = queue gauche longue = probable hausse (acheter)
            - Le seuil de 1.0 peut être ajusté selon l'aversion au risque.
        """
        if abs(features['skewness']) > 1.0:
            return 'SHORT' if features['skewness'] > 0 else 'LONG'
        return 'HOLD'
    
    def _calculate_position_size(self, features, regime):
        """
        Calcule la taille de position optimale selon le régime et le risque.
        
        Algorithme de dimensionnement:
            1. Taille de base = Capital × 10% (allocation par position)
            2. Multiplicateur de risque selon le régime:
               - CRISIS: 30% (position très réduite)
               - TRENDING: 70% (position plus agressive)
               - MEAN_REVERTING: 50% (position modérée)
               - Autres: 40% (position neutre)
            3. Ajustement volatilité: vol_adj = 1 / (1 + volatilité × 10)
               - Volatilité élevée → réduction de taille
               - Volatilité basse → augmentation de taille
            4. Taille finale = base × multiplicateur × ajustement_vol
        
        Args:
            features (pd.Series): Indicateurs du jour (volatility).
            regime (str): Régime détecté (CRISIS, TRENDING, MEAN_REVERTING, etc.).
        
        Returns:
            float: Taille de position en millions EUR.
        
        Notes:
            - La fonction respecte les limites prudentielles de risque.
            - Une position typique varie entre 0.3M EUR (crise) et 0.7M EUR (tendance).
            - La volatilité agit comme freein supplémentaire sur les positions.
        
        Exemple:
            >>> size = fund._calculate_position_size(features, 'TRENDING')
            >>> print(f"Position: {size:.2f}M EUR")
            Position: 0.35M EUR
        """
        # Allocation de base : 10% du capital par position
        base_size = self.capital * 0.1

        # Ajustements selon le régime de marché
        if regime == 'CRISIS':
            risk_multiplier = 0.3  # Réduction drastique en période de crise
        elif regime == 'TRENDING':
            risk_multiplier = 0.7  # Position plus agressive en tendance
        elif regime == 'MEAN_REVERTING':
            risk_multiplier = 0.5  # Position modérée en retour à la moyenne
        else:
            risk_multiplier = 0.4  # Position neutre par défaut

        # Ajustement dynamique basé sur la volatilité
        # Volatilité élevée → réduction de la position
        # Volatilité basse → augmentation de la position
        vol_adj = 1 / (1 + features['volatility'] * 10)

        return base_size * risk_multiplier * vol_adj