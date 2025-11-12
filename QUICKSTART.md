# Démarrage Rapide - Hedge Fund Adaptatif

## ⚡ 5 minutes pour commencer

### Étape 1: Installation (2 minutes)

```bash
# 1a. Vérifiez Python 3.8+
python --version

# 1b. Installez les dépendances
pip install pandas yfinance scipy nolds matplotlib

# Optionnel: Utilisez le script d'installation
python INSTALL.py
```

### Étape 2: Première exécution (2-3 minutes)

```bash
python main.py
```

**Ce qu'il se passe:**
1. ✅ Télécharge 3 actifs (SPY, QQQ, GLD)
2. 💾 Les met en cache dans `data/`
3. 📊 Calcule 6 indicateurs par actif
4. 📈 Génère 3 graphiques dans `plots/`

**Résultat:**
- `data/SPY.csv`, `data/QQQ.csv`, `data/GLD.csv` (~3 MB total)
- `plots/SPY_features.png`, `plots/QQQ_features.png`, `plots/GLD_features.png`

### Étape 3: Explorez les résultats (1 minute)

Ouvrez les fichiers PNG générés:
```
plots/SPY_features.png  → 3 graphiques (Volatilité, Hurst, Tail Exponent)
plots/QQQ_features.png  → Idem
plots/GLD_features.png  → Idem
```

## 🎯 Comprendre les graphiques

### Graphique 1: Volatilité (20 jours)

**Qu'est-ce?** Variabilité des rendements quotidiens

**Comment lire:**
- **Pic haut** = Marché turbulent (crise probable)
- **Pic bas** = Marché calme (tendance possible)

**Seuils:**
- Vol < 0.01 (1%): Normal
- Vol > 0.03 (3%): Élevé (attention)

### Graphique 2: Exposant de Hurst (100 jours)

**Qu'est-ce?** Indicateur de tendance (0.5 = aléatoire)

**Comment lire:**
- **Ligne rouge (H=0.5)**: Référence (marche aléatoire)
- **Au-dessus de 0.5**: **Tendance** (momentum persistent)
- **Au-dessous de 0.5**: **Mean-reversion** (retour à la moyenne)

**Seuils:**
- H > 0.6: Tendance forte → **ACHETER**
- H < 0.4: Retour à la moyenne fort → **Contrarian trade**

### Graphique 3: Exposant de Queue (252 jours)

**Qu'est-ce?** Épaisseur des queues (probabilité d'extrêmes)

**Comment lire:**
- **Ligne rouge (seuil=2.5)**: Zone d'alerte crise
- **Au-dessus de 2.5**: Queues minces (événements extrêmes rares)
- **Au-dessous de 2.5**: Queues épaisses (crise probable)

**Seuils:**
- Tail > 3.0: Calme, risque bas
- Tail < 2.0: **ALERTE CRISE** (réduire positions)

## 📊 Interpréter les régimes

### Régime CRISE 🔴

**Détecté quand:**
- Volatilité très haute OU
- Tail Exponent < 2.5 OU
- Kurtosis > 3

**Action recommandée:**
- Réduire drastiquement les positions
- Chercher des actifs refuges (or, obligations)
- Préserver le capital

**Exemple:** Crise 2008, Krach de 2020

### Régime TENDANCE 🟢

**Détecté quand:**
- Hurst > 0.6 ET
- Volatilité < 60e percentile ET
- Entropie < 40e percentile

**Action recommandée:**
- Positions longues
- Suivre le momentum
- Maximiser les gains

**Exemple:** Bull market 2021-2024

### Régime MEAN-REVERTING 🟡

**Détecté quand:**
- Hurst < 0.4 (anti-persistance) ET
- Volatilité modérée

**Action recommandée:**
- Stratégies contrarian
- Court en cas d'extrêmes positifs
- Long en cas d'extrêmes négatifs

**Exemple:** Trading de range, oscillation marché

## 🔧 Personnaliser votre analyse

### Modifier les actifs

Éditez `main.py`:
```python
def main():
    # Changez cette ligne
    tickers = ['SPY', 'QQQ', 'GLD']  # Par défaut
    
    # Vos actifs personnalisés
    tickers = ['AAPL', 'MSFT', 'GOOGL', 'TSLA', 'AMZN']
```

Puis exécutez: `python main.py`

### Modifier les seuils de détection

Éditez `utils/detect_market.py`:
```python
detector = MarketRegimeDetector(
    volatility_threshold=0.8,      # P80 (80e percentile)
    entropy_threshold=0.8,          # P80
    hurst_trend=0.6,                # Seuil tendance (plus bas = plus sensible)
    hurst_mean_revert=0.4           # Seuil retour à la moyenne
)
```

**Astuce:** Valeurs plus basses = détection plus sensible

### Ajouter vos propres indicateurs

Éditez `features.py`:
```python
def calculate_features(df, ticker):
    features_df = pd.DataFrame(index=df.index)
    
    # Indicateurs existants
    features_df['volatility'] = rolling_volatility(df, ticker)
    # ...
    
    # AJOUTEZ VOS INDICATEURS ICI:
    features_df['my_indicator'] = my_custom_function(df, ticker)
    
    return features_df
```

## 📈 Cas d'usage avancés

### Comparer deux périodes

```python
# Période 1: Avant crise (calm market)
data_pre = get_data(['SPY'], start_date='2017-01-01', end_date='2019-12-31')

# Période 2: Crise (crash)
data_crisis = get_data(['SPY'], start_date='2020-02-01', end_date='2020-04-01')
```

### Analyser un portefeuille multi-actifs

```python
# Analysez 10 actions tech
tickers = ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'META', 'NVDA', 'TSLA', 'AMD', 'CRM', 'SQ']
data = get_data(tickers)
```

### Backtest de la stratégie

```python
# À implémenter dans backtest.py
from hedgefund import AdaptiveHedgeFund

fund = AdaptiveHedgeFund(initial_capital=100)  # 100M EUR
signals = fund.generate_signals(features, prices)

# Calculer la performance du portefeuille
# À faire avec vos données
```

## ❓ Questions fréquemment posées

### Q: Quel est le premier timing de téléchargement?
**A:** 10-30 secondes dépend de votre bande passante et du nombre d'actifs.

### Q: Pourquoi certaines valeurs sont NaN au début?
**A:** Les fenêtres glissantes ont besoin de N jours pour être calculées:
- Volatilité: 20 jours
- Hurst: 100 jours
- Tail Exponent: 252 jours
C'est normal, ce sont les "warm-up" périodes.

### Q: Où sont stockées les données?
**A:** Dans le répertoire `data/` local:
```
data/
  ├── SPY.csv    (données Yahoo Finance)
  ├── QQQ.csv
  └── GLD.csv
```

### Q: Comment modifier la date de début/fin?
**A:** Éditez `data.py`:
```python
def get_data(tickers, start_date='2010-01-01', end_date='2023-12-31'):
    # Changez ces valeurs par défaut
    start_date='2020-01-01'  # À partir de 2020
    end_date='2024-01-01'    # Jusqu'à 2024
```

### Q: Puis-je utiliser d'autres sources de données?
**A:** Oui! Modifiez `data.py`:
```python
def get_data(tickers):
    # Remplacez yfinance par votre source favorite
    # (Alpha Vantage, Quandl, votre broker, etc.)
```

### Q: Comment sauvegarder le dashboard?
**A:** Ajoutez à `main.py`:
```python
from utils import create_monitoring_dashboard

fig = create_monitoring_dashboard(features, portfolio, signals)
fig.savefig('dashboard.png', dpi=300, bbox_inches='tight')
```

## 🚀 Prochaines étapes

1. **Exploration:**
   - Examinez les 3 graphiques générés
   - Cherchez les transitions entre régimes
   - Identifiez les crises (Hurst > 0.6, Tail < 2.5)

2. **Apprentissage:**
   - Lisez `DOCUMENTATION.md` pour la théorie
   - Consultez le code source commenté
   - Modifiez les paramètres et observez les effets

3. **Développement:**
   - Implémentez `backtest.py` pour tester la stratégie
   - Ajoutez vos propres indicateurs
   - Créez un dashboard interactif (Plotly/Dash)

4. **Trading réel:**
   - Validez sur données réelles
   - Implémentez la connexion à un broker
   - Gérez les risques et les frais de transaction

## 📚 Ressources

- **README.md**: Vue d'ensemble complète du projet
- **DOCUMENTATION.md**: Détails techniques et formules
- **Code source**: Tous les fichiers sont fortement commentés en français

## 💡 Conseils pro

1. **Ne jamais trader la vraie monnaie sans backtest complet**
2. **Vérifier les résultats sur plusieurs actifs et périodes**
3. **Ajuster les paramètres progressivement**
4. **Surveiller les performances avec le dashboard**
5. **Rester discipliné et suivre la stratégie**

## 🐛 Dépannage rapide

| Problème | Solution |
|----------|----------|
| `ModuleNotFoundError: No module named 'pandas'` | `pip install pandas` |
| `No data found for SPY` | Vérifiez votre connexion internet |
| Les graphiques n'apparaissent pas | Ouvrez les fichiers PNG dans `plots/` |
| Fichier CSV corrompu | Supprimez `data/XXX.csv` et réexécutez |
| `ImportError: No module named 'nolds'` | `pip install --upgrade nolds` |

---

**Bon trading! 📈**

*Pour plus de détails, consultez le README.md*
