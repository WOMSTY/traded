import pandas as pd


class MarketRegimeDetector:
    """Détecteur de régimes de marché basé sur l'éconophysique"""
    
    def __init__(self, volatility_threshold=0.8, entropy_threshold=0.8, hurst_trend=0.6, hurst_mean_revert=0.4):
        self.volatility_threshold = volatility_threshold
        self.entropy_threshold = entropy_threshold
        self.hurst_trend = hurst_trend
        self.hurst_mean_revert = hurst_mean_revert
    
    def detect_regime(self, features_df):
        """
        Combine tous les indicateurs pour détecter le régime de marché
        """
        regime_signals = pd.DataFrame(index=features_df.index)
        
        # Calcul des quantiles dynamiques
        vol_quantile = features_df['volatility'].quantile(self.volatility_threshold)
        entropy_quantile = features_df['shannon_entropy'].quantile(self.entropy_threshold)
        entropy_low_quantile = features_df['shannon_entropy'].quantile(0.4)
        vol_low_quantile = features_df['volatility'].quantile(0.6)
        
        # 1. Régime de crise (fat tails + haute volatilité + désordre)
        crisis_conditions = (
            (features_df['tail_exponent'] < 2.5) |  # Queues épaisses
            (features_df['kurtosis'] > 3) |         # Événements extrêmes
            (features_df['volatility'] > vol_quantile) |
            (features_df['shannon_entropy'] > entropy_quantile)
        )
        
        # 2. Régime de tendance (mémoire longue + faible entropie)
        trending_conditions = (
            (features_df['hurst'] > self.hurst_trend) &          # Persistance
            (features_df['shannon_entropy'] < entropy_low_quantile) &
            (features_df['volatility'] < vol_low_quantile)
        )
        
        # 3. Régime mean-reverting (anti-persistant)
        mean_reverting_conditions = (
            (features_df['hurst'] < self.hurst_mean_revert) &    # Retour à la moyenne
            (features_df['volatility'] > features_df['volatility'].quantile(0.4))
        )
        
        # Score composite de régime
        regime_signals['crisis_score'] = crisis_conditions.astype(int)
        regime_signals['trend_score'] = trending_conditions.astype(int)
        regime_signals['mean_revert_score'] = mean_reverting_conditions.astype(int)
        
        # Régime dominant avec logique de priorité
        regime_signals['dominant_regime'] = self._get_dominant_regime(regime_signals)
        
        return regime_signals
    
    def _get_dominant_regime(self, regime_signals):
        """Détermine le régime dominant avec priorité pour les crises"""
        dominant = []
        for idx, row in regime_signals.iterrows():
            if row['crisis_score'] == 1:
                dominant.append('CRISIS')
            elif row['trend_score'] == 1:
                dominant.append('TRENDING')
            elif row['mean_revert_score'] == 1:
                dominant.append('MEAN_REVERTING')
            else:
                dominant.append('NEUTRAL')
        return dominant