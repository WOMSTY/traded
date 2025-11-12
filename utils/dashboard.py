"""
Module de création d'un dashboard de monitoring en temps réel.

Ce module fournit des outils de visualisation pour suivre les performances du hedge fund
et les indicateurs économophysiques en temps réel. Il génère une figure multi-panneaux
permettant une surveillance complète de la stratégie.

Auteur: De Martelaer Elie
Date: 2025-12-11
Version: 1.0.0
"""

from . import MarketRegimeDetector
import matplotlib.pyplot as plt


def create_monitoring_dashboard(features_df, portfolio, signals):
    """
    Crée un dashboard de monitoring complet du hedge fund en temps réel.
    
    Le dashboard affiche 8 panneaux d'information clés pour suivre:
    - Performance globale du portefeuille
    - Détection et évolution des régimes de marché
    - Indicateurs de risque (exposant de queue, volatilité)
    - Relations entre les variables économophysiques
    
    Disposition (4 lignes × 2 colonnes):
    ┌────────────────────────────────┬────────────────────────────────┐
    │ Performance du Portefeuille     │ Régimes de Marché              │
    ├────────────────────────────────┼────────────────────────────────┤
    │ Risque de Queue                 │ Volatilité vs Entropie         │
    ├────────────────────────────────┼────────────────────────────────┤
    │ Signaux de Trading              │ Allocation des Positions       │
    ├────────────────────────────────┼────────────────────────────────┤
    │ Drawdown (Perte Maximale)       │ Statistiques Descriptives      │
    └────────────────────────────────┴────────────────────────────────┘
    
    Procédure:
        1. Crée une figure 4×2 (4 lignes, 2 colonnes) de taille 20×16 pouces
        2. Récupère les régimes détectés
        3. Trace chaque indicateur sur son subplot dédié
        4. Ajoute les légendes, labels, grilles et seuils d'alerte
        5. Applique le tight_layout pour une meilleure présentation
        6. Retourne la figure pour sauvegarde ou affichage
    
    Args:
        features_df (pd.DataFrame): DataFrame contenant tous les indicateurs calculés.
                                   Colonnes requises: 'volatility', 'shannon_entropy',
                                   'tail_exponent', 'hurst', 'skewness', 'kurtosis'.
        portfolio (pd.DataFrame): DataFrame contenant la valeur du portefeuille.
                                 Colonne requise: 'total' (valeur en millions EUR).
                                 Index: DatetimeIndex.
        signals (pd.DataFrame): DataFrame contenant les signaux de trading générés.
                               Colonnes requises: 'signal', 'size', 'regime', 'price'.
                               Index: DatetimeIndex.
    
    Returns:
        matplotlib.figure.Figure: Figure complète contenant tous les panneaux.
                                 Peut être sauvegardée avec fig.savefig() ou
                                 affichée avec plt.show().
    
    Side Effects:
        - Crée une figure matplotlib de grande taille (20×16 pouces)
        - N'affiche pas automatiquement (utiliser plt.show() si nécessaire)
        - Occupe une quantité significative de mémoire
    
    Panneaux détaillés:
    
    1. [0,0] - Performance du Portefeuille:
       Courbe de la valeur totale du portefeuille au cours du temps.
       Permet de visualiser les gains/pertes cumulés de la stratégie.
    
    2. [0,1] - Régimes de Marché:
       Deux courbes montrant les scores de crise et tendance.
       Score = 1: Régime actif, Score = 0: Régime inactif.
       Permet d'identifier quand chaque régime était dominant.
    
    3. [1,0] - Risque de Queue (Tail Exponent):
       Exposant de queue avec seuil d'alerte à 2.5.
       Exposant bas = queues épaisses = risque extrême.
       Seuil rouge indique quand le risque est élevé.
    
    4. [1,1] - Volatilité vs Entropie:
       Scatter plot montrant la relation entre volatilité et entropie.
       Couleur indique l'exposant de Hurst (code couleur viridis).
       Permet d'identifier les clusters de conditions de marché similaires.
    
    5. [2,0] - Signaux de Trading:
       Historique des signaux générés avec leurs tailles de position.
       Couleur indique le type de signal (LONG, SHORT, etc.).
    
    6. [2,1] - Allocation des Positions:
       Tailles de position au cours du temps.
       Montre comment le risque exposé varie avec les régimes.
    
    7. [3,0] - Drawdown (Perte Maximale):
       Calcule et affiche le drawdown cumulatif depuis le pic antérieur.
       Drawdown < 0: Chute depuis le maximum historique.
       Visualise les périodes de baisse les plus difficiles.
    
    8. [3,1] - Statistiques Descriptives:
       Tableau textuel avec les statistiques clés (moyenne, std, min, max, etc.)
       des performances.
    
    Notes:
        - Les régimes sont recalculés à partir de features_df (ne vient pas de signals).
        - La taille de la figure (20×16) est optimale pour écrans haute résolution.
        - Les seuils d'alerte (2.5 pour la queue) sont fixes dans le code.
    
    Exemple d'utilisation:
        >>> features = calculate_features(df, 'SPY')
        >>> signals = fund.generate_signals(features, prices)
        >>> portfolio = calculate_portfolio_value(signals, prices)
        >>> 
        >>> fig = create_monitoring_dashboard(features, portfolio, signals)
        >>> fig.savefig('dashboard.png', dpi=150, bbox_inches='tight')
        >>> plt.show()
    
    Exemple avancé avec sauvegarde:
        >>> # Crée et sauvegarde le dashboard
        >>> fig = create_monitoring_dashboard(features, portfolio, signals)
        >>> 
        >>> # Ajoute un titre général
        >>> fig.suptitle('Monitoring du Hedge Fund Adaptatif', fontsize=20, y=0.995)
        >>> 
        >>> # Sauvegarde en haute résolution
        >>> fig.savefig('dashboard_highres.png', dpi=300, bbox_inches='tight')
        >>> plt.close(fig)
    """
    fig, axes = plt.subplots(4, 2, figsize=(20, 16))
    
    # ===== PANNEAU [0,0]: Performance du Portefeuille =====
    axes[0, 0].plot(portfolio.index, portfolio['total'], label='Valeur Portefeuille', 
                    linewidth=2, color='navy')
    axes[0, 0].fill_between(portfolio.index, portfolio['total'], alpha=0.3, color='lightblue')
    axes[0, 0].set_title('Performance du Fonds', fontsize=14, fontweight='bold')
    axes[0, 0].set_ylabel('Valeur (millions EUR)', fontsize=11)
    axes[0, 0].legend(loc='best')
    axes[0, 0].grid(True, alpha=0.3)

    # ===== PANNEAU [0,1]: Régimes de Marché =====
    # Recalcule les régimes pour visualisation
    regimes = MarketRegimeDetector().detect_regime(features_df)
    axes[0, 1].plot(regimes.index, regimes['crisis_score'], label='Score Crise', 
                    marker='o', alpha=0.7, linewidth=2, markersize=3)
    axes[0, 1].plot(regimes.index, regimes['trend_score'], label='Score Tendance', 
                    marker='s', alpha=0.7, linewidth=2, markersize=3)
    axes[0, 1].fill_between(regimes.index, regimes['crisis_score'], alpha=0.2, color='red')
    axes[0, 1].fill_between(regimes.index, regimes['trend_score'], alpha=0.2, color='green')
    axes[0, 1].set_title('Régimes de Marché Détectés', fontsize=14, fontweight='bold')
    axes[0, 1].set_ylabel('Score (0 ou 1)', fontsize=11)
    axes[0, 1].set_ylim(-0.1, 1.1)
    axes[0, 1].legend(loc='best')
    axes[0, 1].grid(True, alpha=0.3)

    # ===== PANNEAU [1,0]: Risque de Queue =====
    axes[1, 0].plot(features_df.index, features_df['tail_exponent'], label='Tail Exponent', 
                    linewidth=2, color='darkred')
    axes[1, 0].axhline(y=2.5, color='r', linestyle='--', label='Seuil Alerte (2.5)', linewidth=2)
    axes[1, 0].fill_between(features_df.index, features_df['tail_exponent'], 
                            alpha=0.2, color='red', label='Zone de Risque')
    axes[1, 0].set_title('Risque de Queue (Événements Extrêmes)', fontsize=14, fontweight='bold')
    axes[1, 0].set_ylabel('Exposant de Queue', fontsize=11)
    axes[1, 0].legend(loc='best')
    axes[1, 0].grid(True, alpha=0.3)

    # ===== PANNEAU [1,1]: Volatilité vs Entropie =====
    scatter = axes[1, 1].scatter(features_df['volatility'], features_df['shannon_entropy'], 
                                c=features_df['hurst'], cmap='viridis', 
                                s=50, alpha=0.6, edgecolors='black', linewidth=0.5)
    axes[1, 1].set_title('Volatilité vs Entropie (Couleur = Hurst)', 
                         fontsize=14, fontweight='bold')
    axes[1, 1].set_xlabel('Volatilité', fontsize=11)
    axes[1, 1].set_ylabel('Entropie de Shannon', fontsize=11)
    axes[1, 1].grid(True, alpha=0.3)
    cbar = plt.colorbar(scatter, ax=axes[1, 1])
    cbar.set_label('Hurst Exponent', fontsize=10)

    # ===== PANNEAU [2,0]: Signaux de Trading (Stock du signaux) =====
    # Affiche les signaux comme des barres de position
    axes[2, 0].bar(signals.index, signals['size'], color='steelblue', alpha=0.7, width=1)
    axes[2, 0].set_title('Tailles de Position Générées', fontsize=14, fontweight='bold')
    axes[2, 0].set_ylabel('Taille (millions EUR)', fontsize=11)
    axes[2, 0].grid(True, alpha=0.3, axis='y')

    # ===== PANNEAU [2,1]: Allocation des Positions =====
    axes[2, 1].plot(signals.index, signals['size'], marker='o', linewidth=2, 
                    markersize=4, color='darkgreen', label='Exposition')
    axes[2, 1].fill_between(signals.index, signals['size'], alpha=0.3, color='green')
    axes[2, 1].set_title('Évolution de l\'Exposition au Marché', fontsize=14, fontweight='bold')
    axes[2, 1].set_ylabel('Taille (millions EUR)', fontsize=11)
    axes[2, 1].grid(True, alpha=0.3)
    axes[2, 1].legend(loc='best')

    # ===== PANNEAU [3,0]: Drawdown (Perte Maximale depuis le pic) =====
    portfolio_copy = portfolio['total'].copy()
    cummax = portfolio_copy.cummax()
    drawdown = (portfolio_copy - cummax) / cummax * 100
    axes[3, 0].fill_between(drawdown.index, drawdown, 0, alpha=0.6, color='red', label='Drawdown')
    axes[3, 0].plot(drawdown.index, drawdown, linewidth=2, color='darkred')
    axes[3, 0].set_title('Drawdown (Perte depuis le Pic)', fontsize=14, fontweight='bold')
    axes[3, 0].set_ylabel('Drawdown (%)', fontsize=11)
    axes[3, 0].set_xlabel('Date', fontsize=11)
    axes[3, 0].grid(True, alpha=0.3)
    axes[3, 0].legend(loc='best')

    # ===== PANNEAU [3,1]: Statistiques Descriptives =====
    axes[3, 1].axis('off')
    stats_text = f"""
    STATISTIQUES DE PERFORMANCE
    ═══════════════════════════════════════
    
    Valeur Initiale:        {portfolio['total'].iloc[0]:>12.2f} M EUR
    Valeur Finale:          {portfolio['total'].iloc[-1]:>12.2f} M EUR
    Rendement Total:        {((portfolio['total'].iloc[-1] / portfolio['total'].iloc[0]) - 1) * 100:>12.2f}%
    
    Rendement Moyen/Jour:   {portfolio['total'].pct_change().mean() * 100:>12.4f}%
    Volatilité:             {portfolio['total'].pct_change().std() * 100:>12.4f}%
    
    Maximum:                {portfolio['total'].max():>12.2f} M EUR
    Minimum:                {portfolio['total'].min():>12.2f} M EUR
    
    Drawdown Max:           {(drawdown.min()):>12.2f}%
    Jours de Crise:         {(regimes['crisis_score'].sum()):>12.0f}
    Jours de Tendance:      {(regimes['trend_score'].sum()):>12.0f}
    
    Nombre de Signaux:      {len(signals):>12.0f}
    Taille Moyenne Position:{signals['size'].mean():>12.2f} M EUR
    """
    axes[3, 1].text(0.1, 0.95, stats_text, transform=axes[3, 1].transAxes,
                    fontsize=10, verticalalignment='top', fontfamily='monospace',
                    bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))

    # Ajustement global
    plt.tight_layout()
    return fig