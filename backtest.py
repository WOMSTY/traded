from hedgefund import AdaptiveHedgeFund
import pandas as pd 
import matplotlib.pyplot as plt
from datetime import datetime
import numpy as np
from features import calculate_features
from data import get_data

class AdaptiveHedgeFundBacktester:
    """
    Backtester pour la stratégie Adaptive Hedge Fund.
    """
    
    def __init__(self, initial_capital=100):
        """Initialise le backtester avec une instance de la stratégie."""
        self.hedge_fund = AdaptiveHedgeFund(initial_capital)
        self.initial_capital = initial_capital
        self.transaction_cost = 0.001  # 0.1% par transaction
        self.results = {}

    def run_backtest(self, features_df, price_data, start_date=None, end_date=None):
        """
        Exécute le backtest en utilisant VOTRE logique de génération de signaux.
        """
        print("🚀 Démarrage du backtest AdaptiveHedgeFund...")
        
        # Filtrage des dates
        if start_date:
            features_df = features_df.loc[start_date:]
            price_data = price_data.loc[start_date:]
        if end_date:
            features_df = features_df.loc[:end_date]
            price_data = price_data.loc[:end_date]
        
        # Génération des signaux avec VOTRE logique
        print("📊 Génération des signaux avec AdaptiveHedgeFund...")
        signals_df = self.hedge_fund.generate_signals(features_df, price_data)
        
        # Simulation du trading basée sur vos signaux
        print("💰 Simulation des trades selon votre stratégie...")
        portfolio_history = self._simulate_adaptive_trading(signals_df)
        
        # Calcul des performances spécifiques
        print("📈 Analyse des performances...")
        self._calculate_adaptive_performance(portfolio_history, signals_df)
        
        print("✅ Backtest terminé avec succès!")
        return self.results
    
    def _simulate_adaptive_trading(self, signals_df):
        """
        Simule l'exécution de VOS signaux de trading.
        """
        portfolio = {
            'cash': self.initial_capital,
            'position_value': 0,
            'position_size': 0,
            'position_type': None,
            'portfolio_value': self.initial_capital,
            'trades': []
        }
        
        portfolio_history = []
        
        for timestamp, signal_row in signals_df.iterrows():
            current_price = signal_row['price']
            signal = signal_row['signal']
            position_size = signal_row['size']
            regime = signal_row['regime']
            
            # Éviter les prix NaN
            if np.isnan(current_price) or np.isnan(position_size):
                continue
            
            # Exécution de VOS règles de trading
            if signal in ['LONG', 'LONG_TREND']:
                self._execute_adaptive_long(portfolio, position_size, current_price, timestamp, signal)
            elif signal == 'SHORT':
                self._execute_adaptive_short(portfolio, position_size, current_price, timestamp)
            elif signal == 'REDUCE_RISK':
                self._execute_reduce_risk(portfolio, current_price, timestamp)
            elif signal == 'TAKE_PROFITS':
                self._execute_take_profits(portfolio, current_price, timestamp)
            elif signal == 'SAFE_HAVEN':
                self._execute_safe_haven(portfolio, current_price, timestamp)
            # 'HOLD' → on ne change rien
            
            # Calcul de la valeur totale du portefeuille
            portfolio['portfolio_value'] = portfolio['cash'] + portfolio['position_value']
            
            # Enregistrement de l'état
            portfolio_history.append({
                'timestamp': timestamp,
                'portfolio_value': portfolio['portfolio_value'],
                'cash': portfolio['cash'],
                'position_value': portfolio['position_value'],
                'position_type': portfolio['position_type'],
                'position_size': portfolio['position_size'],
                'price': current_price,
                'signal': signal,
                'regime': regime
            })
        
        return pd.DataFrame(portfolio_history).set_index('timestamp')
    
    def _execute_adaptive_long(self, portfolio, position_size, price, timestamp, signal_type):
        """Exécute un trade long selon votre logique."""
        # Liquidation de la position courte si existante
        if portfolio['position_type'] == 'SHORT':
            portfolio['cash'] += portfolio['position_value'] * (1 - self.transaction_cost)
            portfolio['position_value'] = 0
            portfolio['position_type'] = None
        
        # Calcul basé sur votre taille de position
        if position_size > 0 and portfolio['cash'] >= position_size:
            # Utilisation directe de votre taille en millions
            portfolio['cash'] -= position_size
            portfolio['position_value'] = position_size
            portfolio['position_size'] = position_size
            portfolio['position_type'] = 'LONG'
            
            portfolio['trades'].append({
                'timestamp': timestamp,
                'type': signal_type,
                'size': position_size,
                'price': price
            })
    
    def _execute_adaptive_short(self, portfolio, position_size, price, timestamp):
        """Exécute un trade short selon votre logique."""
        # Liquidation de la position longue si existante
        if portfolio['position_type'] == 'LONG':
            portfolio['cash'] += portfolio['position_value'] * (1 - self.transaction_cost)
            portfolio['position_value'] = 0
            portfolio['position_type'] = None
        
        # Vente à découvert
        if position_size > 0:
            portfolio['cash'] += position_size * (1 - self.transaction_cost)
            portfolio['position_value'] = -position_size
            portfolio['position_size'] = position_size
            portfolio['position_type'] = 'SHORT'
            
            portfolio['trades'].append({
                'timestamp': timestamp,
                'type': 'SHORT',
                'size': position_size,
                'price': price
            })
    
    def _execute_reduce_risk(self, portfolio, price, timestamp):
        """Exécute votre stratégie de réduction de risque."""
        if portfolio['position_type'] is not None:
            liquidation_value = abs(portfolio['position_value']) * (1 - self.transaction_cost)
            
            if portfolio['position_type'] == 'LONG':
                portfolio['cash'] += liquidation_value
            else:  # SHORT
                portfolio['cash'] -= liquidation_value
            
            portfolio['trades'].append({
                'timestamp': timestamp,
                'type': 'REDUCE_RISK',
                'previous_position': portfolio['position_type'],
                'size': portfolio['position_size'],
                'price': price
            })
            
            portfolio['position_value'] = 0
            portfolio['position_size'] = 0
            portfolio['position_type'] = None
    
    def _execute_take_profits(self, portfolio, price, timestamp):
        """Exécute votre stratégie de prise de profits."""
        if portfolio['position_type'] == 'LONG' and portfolio['position_value'] > 0:
            profit_taking_value = portfolio['position_value'] * 0.5
            portfolio['cash'] += profit_taking_value * (1 - self.transaction_cost)
            portfolio['position_value'] *= 0.5
            portfolio['position_size'] *= 0.5
            
            portfolio['trades'].append({
                'timestamp': timestamp,
                'type': 'TAKE_PROFITS',
                'size': profit_taking_value,
                'price': price
            })
    
    def _execute_safe_haven(self, portfolio, price, timestamp):
        """Exécute votre stratégie safe haven."""
        self._execute_reduce_risk(portfolio, price, timestamp)
    
    def _calculate_adaptive_performance(self, portfolio_history, signals_df):
        """Calcule les métriques de performance adaptées à votre stratégie."""
        portfolio_values = portfolio_history['portfolio_value']
        
        # Returns
        returns = portfolio_values.pct_change().fillna(0)
        cumulative_returns = (1 + returns).cumprod()
        
        # Métriques
        total_return_pct = (portfolio_values.iloc[-1] / portfolio_values.iloc[0] - 1) * 100
        if len(portfolio_values) > 252:
            annual_return = (portfolio_values.iloc[-1] / portfolio_values.iloc[0]) ** (252/len(portfolio_values)) - 1
        else:
            annual_return = total_return_pct / 100
        
        # Volatilité
        volatility = returns.std() * np.sqrt(252) if len(returns) > 1 else 0
        
        # Sharpe Ratio
        sharpe_ratio = annual_return / volatility if volatility > 0 else 0
        
        # Drawdown
        rolling_max = portfolio_values.expanding().max()
        drawdown = (portfolio_values - rolling_max) / rolling_max
        max_drawdown = drawdown.min() * 100 if len(drawdown) > 0 else 0
        
        # Analyses
        regime_performance = self._analyze_regime_performance(portfolio_history, signals_df)
        signal_analysis = self._analyze_signal_performance(portfolio_history)
        
        self.results = {
            'portfolio_history': portfolio_history,
            'signals_df': signals_df,
            'returns': returns,
            'cumulative_returns': cumulative_returns,
            'total_return': total_return_pct,
            'annual_return': annual_return,
            'volatility': volatility,
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown': max_drawdown,
            'regime_performance': regime_performance,
            'signal_analysis': signal_analysis,
            'final_portfolio_value': portfolio_values.iloc[-1] if len(portfolio_values) > 0 else self.initial_capital,
            'total_trades': len([t for t in portfolio_history['signal'] if t != 'HOLD'])
        }
    
    def _analyze_regime_performance(self, portfolio_history, signals_df):
        """Analyse la performance par régime de marché."""
        try:
            merged_data = portfolio_history.join(signals_df[['regime']], how='left')
            regime_stats = {}
            
            for regime in ['CRISIS', 'TRENDING', 'MEAN_REVERTING', 'NEUTRAL']:
                regime_data = merged_data[merged_data['regime'] == regime]
                if len(regime_data) > 1:
                    regime_returns = regime_data['portfolio_value'].pct_change().fillna(0)
                    regime_stats[regime] = {
                        'days': len(regime_data),
                        'avg_daily_return': regime_returns.mean(),
                        'total_return': (regime_data['portfolio_value'].iloc[-1] / regime_data['portfolio_value'].iloc[0] - 1) * 100,
                        'volatility': regime_returns.std()
                    }
            
            return regime_stats
        except:
            return {}
    
    def _analyze_signal_performance(self, portfolio_history):
        """Analyse l'efficacité de chaque type de signal."""
        try:
            signals = ['LONG', 'LONG_TREND', 'SHORT', 'REDUCE_RISK', 'TAKE_PROFITS', 'SAFE_HAVEN', 'HOLD']
            signal_stats = {}
            
            for signal in signals:
                signal_data = portfolio_history[portfolio_history['signal'] == signal]
                if len(signal_data) > 1:
                    next_day_returns = []
                    for i in range(len(signal_data) - 1):
                        current_idx = portfolio_history.index.get_loc(signal_data.index[i])
                        if current_idx + 1 < len(portfolio_history):
                            current_val = signal_data.iloc[i]['portfolio_value']
                            next_val = portfolio_history.iloc[current_idx + 1]['portfolio_value']
                            next_day_returns.append(next_val / current_val - 1)
                    
                    if next_day_returns:
                        signal_stats[signal] = {
                            'occurrences': len(signal_data),
                            'avg_next_day_return': np.mean(next_day_returns) * 100,
                            'win_rate': (np.array(next_day_returns) > 0).mean() * 100
                        }
            
            return signal_stats
        except:
            return {}

    def plot_adaptive_results(self, benchmark_data=None):
        """Génère des graphiques spécialisés pour votre stratégie adaptative."""
        if len(self.results['portfolio_history']) == 0:
            print("❌ Aucune donnée à afficher")
            return
            
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        
        # 1. Valeur du portefeuille vs Benchmark
        portfolio_history = self.results['portfolio_history']
        axes[0, 0].plot(portfolio_history.index, 
                       portfolio_history['portfolio_value'], 
                       label='Votre Stratégie', linewidth=2, color='blue')
        
        if benchmark_data is not None:
            # S'assurer que les dates correspondent
            common_dates = portfolio_history.index.intersection(benchmark_data.index)
            if len(common_dates) > 0:
                benchmark_subset = benchmark_data.loc[common_dates]
                benchmark_normalized = benchmark_subset / benchmark_subset.iloc[0] * self.initial_capital
                axes[0, 0].plot(common_dates, benchmark_normalized, 
                               label='Benchmark (Buy & Hold)', alpha=0.7, color='gray')
        
        axes[0, 0].set_title('📈 Performance: Votre Stratégie vs Benchmark')
        axes[0, 0].set_ylabel('Valeur (M€)')
        axes[0, 0].legend()
        axes[0, 0].grid(True, alpha=0.3)
        
        # 2. Drawdown
        rolling_max = portfolio_history['portfolio_value'].expanding().max()
        drawdown = (portfolio_history['portfolio_value'] - rolling_max) / rolling_max
        
        axes[0, 1].fill_between(drawdown.index, drawdown * 100, 0, alpha=0.3, color='red')
        axes[0, 1].plot(drawdown.index, drawdown * 100, color='red', linewidth=1)
        axes[0, 1].set_title('📉 Drawdown de la Stratégie')
        axes[0, 1].set_ylabel('Drawdown (%)')
        axes[0, 1].grid(True, alpha=0.3)
        
        # 3. Signaux de trading
        signals_plot = self.results['signals_df'].copy()
        signal_map = {'HOLD': 0, 'LONG': 1, 'SHORT': -1, 'LONG_TREND': 1.5, 
                     'REDUCE_RISK': -0.5, 'TAKE_PROFITS': 0.5, 'SAFE_HAVEN': -0.8}
        signals_plot['signal_numeric'] = signals_plot['signal'].map(signal_map)
        
        colors = {'LONG': 'green', 'SHORT': 'red', 'LONG_TREND': 'darkgreen', 
                 'REDUCE_RISK': 'orange', 'TAKE_PROFITS': 'blue', 'SAFE_HAVEN': 'purple', 'HOLD': 'gray'}
        
        for signal, value in signal_map.items():
            signal_points = signals_plot[signals_plot['signal'] == signal]
            if len(signal_points) > 0:
                axes[1, 0].scatter(signal_points.index, signal_points['signal_numeric'], 
                                 color=colors.get(signal, 'gray'), label=signal, s=20, alpha=0.6)
        
        axes[1, 0].set_title('🎯 Signaux de Trading')
        axes[1, 0].set_ylabel('Type de Signal')
        axes[1, 0].set_yticks([-1, -0.8, -0.5, 0, 0.5, 1, 1.5])
        axes[1, 0].set_yticklabels(['SHORT', 'SAFE_HAVEN', 'REDUCE', 'HOLD', 'TAKE_PROF', 'LONG', 'LONG_TREND'])
        axes[1, 0].legend(bbox_to_anchor=(1.05, 1), loc='upper left', fontsize=8)
        axes[1, 0].grid(True, alpha=0.3)
        
        # 4. Taille des positions
        axes[1, 1].plot(portfolio_history.index, 
                       portfolio_history['position_size'], 
                       color='purple', linewidth=1)
        axes[1, 1].set_title('💰 Taille des Positions (M€)')
        axes[1, 1].set_ylabel('Taille (M€)')
        axes[1, 1].grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.show()
    
    def print_adaptive_report(self):
        """Affiche un rapport détaillé adapté à votre stratégie."""
        print("\n" + "="*70)
        print("🎯 RAPPORT ADAPTATIVE HEDGE FUND - Analyse Économophysique")
        print("="*70)
        
        print(f"\n💰 CAPITAL:")
        print(f"  Initial: {self.initial_capital:.2f} M€")
        print(f"  Final: {self.results['final_portfolio_value']:.2f} M€")
        print(f"  Performance totale: {self.results['total_return']:.2f}%")
        
        print(f"\n📈 PERFORMANCE:")
        print(f"  Annualisée: {self.results['annual_return']*100:.2f}%")
        print(f"  Volatilité: {self.results['volatility']*100:.2f}%")
        print(f"  Ratio de Sharpe: {self.results['sharpe_ratio']:.2f}")
        print(f"  Max Drawdown: {self.results['max_drawdown']:.2f}%")
        print(f"  Nombre de trades: {self.results['total_trades']}")
        
        if self.results['regime_performance']:
            print(f"\n🎭 PERFORMANCE PAR RÉGIME:")
            for regime, stats in self.results['regime_performance'].items():
                print(f"  {regime:15} : {stats['total_return']:6.1f}% sur {stats['days']:3} jours")
        
        if self.results['signal_analysis']:
            print(f"\n📊 EFFICACITÉ DES SIGNALS:")
            for signal, stats in self.results['signal_analysis'].items():
                print(f"  {signal:12} : {stats['avg_next_day_return']:5.2f}% (Win Rate: {stats['win_rate']:.1f}%)")

def run_backtest_analysis():
    """Lance le backtest de votre stratégie AdaptiveHedgeFund"""
    
    # Chargement des données - CORRECTION ICI
    tickers = ['SPY']
    print("📥 Chargement des données pour le backtest...")
    data = get_data(tickers)
    
    # CORRECTION : Création correcte du DataFrame MultiIndex
    all_df = pd.concat(data.values(), axis=1, keys=data.keys())
    
    # CORRECTION : Vérifier la structure des colonnes
    print(f"Structure des colonnes: {all_df.columns[:5]}")  # Afficher les 5 premières colonnes
    
    # Backtest sur SPY
    ticker = 'SPY'
    print(f"\n🧪 BACKTEST SUR {ticker}")
    print("="*50)
    
    # Calcul des indicateurs - CORRECTION ICI
    print("📊 Calcul des indicateurs économophysiques...")
    features = calculate_features(all_df, ticker)
    
    # CORRECTION : Préparation correcte des données de prix
    # Vérifier si nous avons une structure MultiIndex ou non
    if isinstance(all_df.columns, pd.MultiIndex):
        price_data = all_df.xs('Close', level=0, axis=1)[ticker].to_frame()
        price_data.columns = ['Close']
    else:
        # Si ce n'est pas un MultiIndex, utiliser directement
        price_data = all_df[['Close']].copy() if 'Close' in all_df.columns else all_df.iloc[:, 0].to_frame()
        price_data.columns = ['Close']
    
    print(f"📅 Période des données: {price_data.index[0].date()} à {price_data.index[-1].date()}")
    print(f"📈 Nombre de jours: {len(price_data)}")
    
    # Filtrer pour avoir des données complètes
    start_date = '2015-01-01'
    features = features.loc[start_date:].dropna()
    price_data = price_data.loc[start_date:]
    
    print(f"📊 Jours avec indicateurs complets: {len(features)}")
    
    # Vérifier que nous avons des données
    if len(features) == 0:
        print("❌ Aucune donnée valide après filtrage")
        return None
    
    # Lancement du backtest
    backtester = AdaptiveHedgeFundBacktester(initial_capital=100)
    results = backtester.run_backtest(features, price_data)
    
    # Affichage des résultats
    backtester.print_adaptive_report()
    backtester.plot_adaptive_results(benchmark_data=price_data['Close'])
    
    return results

if __name__ == '__main__':
    backtest_results = run_backtest_analysis()