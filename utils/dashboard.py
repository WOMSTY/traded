from . import MarketRegimeDetector
import matplotlib.pyplot as plt


def create_monitoring_dashboard(features_df, portfolio, signals):
    """Crée un dashboard de monitoring en temps réel"""
    fig, axes = plt.subplots(4, 2, figsize=(20, 16))
    
    # Prix et signaux
    axes[0,0].plot(portfolio.index, portfolio['total'], label='Valeur Portefeuille')
    axes[0,0].set_title('Performance du Fonds')
    
    # Régimes de marché
    regimes = MarketRegimeDetector(features_df)
    axes[0,1].plot(regimes.index, regimes['crisis_score'], label='Crise', alpha=0.7)
    axes[0,1].plot(regimes.index, regimes['trend_score'], label='Tendance', alpha=0.7)
    axes[0,1].set_title('Régimes de Marché')
    
    # Indicateurs de risque
    axes[1,0].plot(features_df.index, features_df['tail_exponent'], label='Tail Exponent')
    axes[1,0].axhline(y=2.5, color='r', linestyle='--', label='Seuil Risque')
    axes[1,0].set_title('Risque de Queue')
    
    # Volatilité vs Entropie
    axes[1,1].scatter(features_df['volatility'], features_df['shannon_entropy'], 
                     c=features_df['hurst'], cmap='viridis')
    axes[1,1].set_title('Volatilité vs Entropie (couleur=Hurst)')
    
    plt.tight_layout()
    return fig