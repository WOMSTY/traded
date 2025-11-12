"""
API.md - Référence d'API complète du projet

Ce document est une référence exhaustive de toutes les fonctions, 
classes et méthodes disponibles dans le projet.
"""

# 📦 Référence complète de l'API

## Modules et structure

### 📊 `data.py`

#### Fonction: `get_data()`

**Signature:**
```python
def get_data(tickers: list[str], 
             start_date: str = '2010-01-01',
             end_date: str = '2023-12-31') -> dict[str, pd.DataFrame]
```

**Paramètres:**
| Param | Type | Par défaut | Description |
|-------|------|-----------|------------|
| `tickers` | list[str] | - | Symboles boursiers ex: ['SPY', 'QQQ'] |
| `start_date` | str | '2010-01-01' | Date début YYYY-MM-DD |
| `end_date` | str | '2023-12-31' | Date fin YYYY-MM-DD |

**Retourne:**
- dict avec clés = tickers, valeurs = DataFrames OHLCV

**Raises:**
- `Exception`: Si le téléchargement Yahoo Finance échoue

**Exemple:**
```python
from data import get_data

# Utilisation simple
data = get_data(['SPY', 'QQQ', 'GLD'])

# Plage de dates personnalisée
data = get_data(['AAPL'], start_date='2022-01-01', end_date='2023-12-31')

# Accès aux données
spy_df = data['SPY']
print(spy_df.shape)  # (nombre de jours, 5 colonnes)
```

**Structure de sortie:**
```
data['SPY']:
              Open      High       Low     Close      Volume
Date
2010-01-04   113.33   113.39    109.80   113.33   118944600
2010-01-05   113.71   116.28    113.20   115.51   111876600
...
```

**Notes:**
- Première exécution: télécharge et met en cache
- Exécutions suivantes: charge depuis cache
- Gère automatiquement les erreurs de téléchargement

---

### 📊 `features.py`

#### Fonction: `calculate_features()`

**Signature:**
```python
def calculate_features(df: pd.DataFrame, 
                      ticker: str) -> pd.DataFrame
```

**Paramètres:**
| Param | Type | Description |
|-------|------|------------|
| `df` | pd.DataFrame | DataFrame MultiIndex avec données OHLC |
| `ticker` | str | Symbole du ticker à analyser |

**Retourne:**
- DataFrame contenant les 6 indicateurs calculés

**Raises:**
- `KeyError`: Si le ticker n'existe pas dans df
- `ValueError`: Si les données sont vides

**Exemple:**
```python
from data import get_data
from features import calculate_features

data = get_data(['SPY', 'QQQ'])
# Combine les données
all_df = pd.concat(data.values(), axis=1, keys=data.keys())
all_df.columns = all_df.columns.swaplevel(0, 1)

# Calcule les features
features = calculate_features(all_df, 'SPY')
print(features.columns)
# Index(['volatility', 'shannon_entropy', 'hurst', 
#        'tail_exponent', 'skewness', 'kurtosis'],)

print(features.shape)  # (nombre de jours, 6 indicateurs)
```

**Structure de sortie:**
```python
features:
           volatility  shannon_entropy   hurst  tail_exponent  skewness  kurtosis
Date
2010-01-20    NaN         NaN           NaN      NaN            NaN       NaN
2010-05-20   0.0102       1.24          0.52    3.21           -0.15      1.45
...
2023-12-29   0.0087       1.15          0.58    2.98            0.05      0.82
```

**Colonnes détaillées:**

| Colonne | Type | Interprétation |
|---------|------|-----------------|
| `volatility` | float | Écart-type 20j (0.01 = 1%) |
| `shannon_entropy` | float | Désordre 128j (0-2.3) |
| `hurst` | float | Persistance 100j (0.2-0.8) |
| `tail_exponent` | float | Fat tails 252j (1-4) |
| `skewness` | float | Asymétrie 252j (-2 à +2) |
| `kurtosis` | float | Extrêmes 252j (0 à 10+) |

**Notes:**
- Premières lignes contiennent NaN (warm-up)
- Chaque indicateur a sa propre fenêtre glissante
- Calculé par ticker (pas de cross-correlation)

#### Fonction: `rolling_volatility()`

**Signature:**
```python
def rolling_volatility(data: pd.DataFrame, 
                      ticker: str, 
                      window: int = 20) -> pd.Series
```

**Exemple:**
```python
vol = rolling_volatility(all_df, 'SPY', window=30)
print(vol.iloc[30])  # Volatilité au jour 30
```

#### Fonction: `shannon_entropy()`

**Signature:**
```python
def shannon_entropy(data: pd.DataFrame, 
                   ticker: str, 
                   window: int = 128,
                   bins: int = 10) -> pd.Series
```

#### Fonction: `hurst_exponent()`

**Signature:**
```python
def hurst_exponent(data: pd.DataFrame, 
                  ticker: str, 
                  window: int = 100) -> pd.Series
```

#### Fonction: `tail_exponent()`

**Signature:**
```python
def tail_exponent(data: pd.DataFrame, 
                 ticker: str, 
                 window: int = 252,
                 top_quantile: float = 0.05) -> pd.Series
```

#### Fonction: `rolling_skewness()`

**Signature:**
```python
def rolling_skewness(data: pd.DataFrame, 
                    ticker: str, 
                    window: int = 252) -> pd.Series
```

#### Fonction: `rolling_kurtosis()`

**Signature:**
```python
def rolling_kurtosis(data: pd.DataFrame, 
                    ticker: str, 
                    window: int = 252) -> pd.Series
```

---

### 🎯 `hedgefund.py`

#### Classe: `AdaptiveHedgeFund`

**Initialisation:**
```python
class AdaptiveHedgeFund:
    def __init__(self, initial_capital: float = 100):
        """
        Initialise le hedge fund.
        
        Args:
            initial_capital: Capital en millions EUR (défaut: 100M)
        """
```

**Exemple:**
```python
from hedgefund import AdaptiveHedgeFund

fund = AdaptiveHedgeFund(initial_capital=100)  # 100M EUR
```

**Attributs:**
| Attribut | Type | Description |
|----------|------|------------|
| `capital` | float | Capital initial (M EUR) |
| `positions` | dict | Positions ouvertes (clé: timestamp) |
| `regime_detector` | MarketRegimeDetector | Détecteur de régimes |
| `performance_history` | list | Historique de performance |

**Méthode: `generate_signals()`**

**Signature:**
```python
def generate_signals(self, 
                    features_df: pd.DataFrame,
                    price_data: pd.DataFrame) -> pd.DataFrame
```

**Paramètres:**
| Param | Type | Description |
|-------|------|------------|
| `features_df` | pd.DataFrame | Indicateurs calculés (6 colonnes) |
| `price_data` | pd.DataFrame | Données OHLCV avec colonne 'Close' |

**Retourne:**
- DataFrame avec colonnes: 'signal', 'size', 'regime', 'price'

**Exemple:**
```python
# Avec données du fond
signals = fund.generate_signals(features, prices)

# Afficher les signaux
print(signals[['signal', 'regime', 'size']])

# Voir les signaux du jour
print(signals.iloc[-1])
#signal                        LONG_TREND
#size                              6.86
#regime                        TRENDING
#price                           485.24
```

**Structure de sortie:**
```python
signals:
            signal              size     regime   price
Date
2010-02-01  HOLD               4.000      NEUTRAL  113.45
2010-02-02  HOLD               4.000      NEUTRAL  114.56
2020-03-16  REDUCE_RISK        1.500      CRISIS   246.31
2020-03-17  REDUCE_RISK        1.450      CRISIS   245.92
2021-01-15  LONG_TREND         7.000      TRENDING 384.33
```

**Signaux possibles:**
- `REDUCE_RISK`: Réduire drastiquement en crise
- `SAFE_HAVEN`: Basculer sur actifs refuges
- `LONG_TREND`: Acheter en tendance haussière
- `TAKE_PROFITS`: Prendre les profits
- `LONG`: Acheter en retour à la moyenne
- `SHORT`: Vendre à découvert
- `HOLD`: Garder les positions

**Méthode: `_create_trading_signal()`**

**Signature (privée):**
```python
def _create_trading_signal(self, 
                          features: pd.Series,
                          regime: str) -> str
```

**Retourne:** Signal correspondant au régime

**Méthode: `_crisis_signal()`**

**Signature (privée):**
```python
def _crisis_signal(self, features: pd.Series) -> str
```

**Retourne:** 'REDUCE_RISK', 'SAFE_HAVEN', ou 'HOLD'

**Méthode: `_trending_signal()`**

**Signature (privée):**
```python
def _trending_signal(self, features: pd.Series) -> str
```

**Retourne:** 'LONG_TREND', 'TAKE_PROFITS', ou 'HOLD'

**Méthode: `_mean_reverting_signal()`**

**Signature (privée):**
```python
def _mean_reverting_signal(self, features: pd.Series) -> str
```

**Retourne:** 'SHORT', 'LONG', ou 'HOLD'

**Méthode: `_calculate_position_size()`**

**Signature (privée):**
```python
def _calculate_position_size(self, 
                            features: pd.Series,
                            regime: str) -> float
```

**Retourne:** Taille de position en millions EUR

**Logique de calcul:**
```
base_size = 10% du capital
multiplier[CRISIS] = 0.3      → 3% du capital max
multiplier[TRENDING] = 0.7    → 7% du capital max
multiplier[MEAN_REVERTING] = 0.5  → 5% du capital max
multiplier[NEUTRAL] = 0.4     → 4% du capital max

vol_adjustment = 1 / (1 + volatilité × 10)
# Vol haute → réduction
# Vol basse → augmentation

final_size = base_size × multiplier × vol_adjustment
```

---

### 📍 `utils/detect_market.py`

#### Classe: `MarketRegimeDetector`

**Initialisation:**
```python
class MarketRegimeDetector:
    def __init__(self, 
                volatility_threshold: float = 0.8,
                entropy_threshold: float = 0.8,
                hurst_trend: float = 0.6,
                hurst_mean_revert: float = 0.4):
        """
        Détecteur de régimes adaptatif.
        
        Args:
            volatility_threshold: Quantile vol pour crise (0-1)
            entropy_threshold: Quantile entropie pour crise (0-1)
            hurst_trend: Seuil Hurst pour tendance (0-1)
            hurst_mean_revert: Seuil Hurst pour retour à la moyenne
        """
```

**Exemple:**
```python
from utils import MarketRegimeDetector

detector = MarketRegimeDetector(
    volatility_threshold=0.75,  # Plus sensible
    entropy_threshold=0.80,
    hurst_trend=0.58,           # Détecte plus de tendances
    hurst_mean_revert=0.42
)

regimes = detector.detect_regime(features)
```

**Attributs:**
| Attribut | Type | Description |
|----------|------|------------|
| `volatility_threshold` | float | Quantile volatilité (0-1) |
| `entropy_threshold` | float | Quantile entropie (0-1) |
| `hurst_trend` | float | Seuil tendance (0-1) |
| `hurst_mean_revert` | float | Seuil mean-revert (0-1) |

**Méthode: `detect_regime()`**

**Signature:**
```python
def detect_regime(self, features_df: pd.DataFrame) -> pd.DataFrame
```

**Paramètres:**
| Param | Type | Description |
|-------|------|------------|
| `features_df` | pd.DataFrame | Indicateurs calculés |

**Retourne:**
- DataFrame avec colonnes: 'crisis_score', 'trend_score', 'mean_revert_score', 'dominant_regime'

**Exemple:**
```python
regimes = detector.detect_regime(features)

print(regimes.columns)
# Index(['crisis_score', 'trend_score', 'mean_revert_score', 'dominant_regime'])

print(regimes['dominant_regime'].value_counts())
# NEUTRAL           150
# TRENDING           80
# MEAN_REVERTING     45
# CRISIS             25

# Voir le régime aujourd'hui
print(regimes.iloc[-1]['dominant_regime'])  # 'TRENDING'
```

**Structure de sortie:**
```python
regimes:
           crisis_score  trend_score  mean_revert_score dominant_regime
Date
2010-02-01           0            0                  0        NEUTRAL
2010-02-02           0            0                  1   MEAN_REVERTING
2020-03-16           1            0                  0           CRISIS
2021-01-15           0            1                  0        TRENDING
```

**Méthode: `_get_dominant_regime()`**

**Signature (privée):**
```python
def _get_dominant_regime(self, regime_signals: pd.DataFrame) -> list[str]
```

**Retourne:** Liste de régimes avec priorité (CRISIS > TRENDING > MEAN_REVERTING > NEUTRAL)

---

### 📊 `utils/dashboard.py`

#### Fonction: `create_monitoring_dashboard()`

**Signature:**
```python
def create_monitoring_dashboard(features_df: pd.DataFrame,
                               portfolio: pd.DataFrame,
                               signals: pd.DataFrame) -> matplotlib.figure.Figure
```

**Paramètres:**
| Param | Type | Description |
|-------|------|------------|
| `features_df` | pd.DataFrame | Indicateurs (6 colonnes) |
| `portfolio` | pd.DataFrame | Valeur portefeuille (colonne 'total') |
| `signals` | pd.DataFrame | Signaux de trading |

**Retourne:**
- Figure matplotlib 4×2 prête à afficher ou sauvegarder

**Exemple:**
```python
from utils import create_monitoring_dashboard
import matplotlib.pyplot as plt

# Créer le dashboard
fig = create_monitoring_dashboard(features, portfolio, signals)

# Sauvegarder
fig.savefig('dashboard.png', dpi=150, bbox_inches='tight')

# Afficher
plt.show()

# Fermer
plt.close(fig)
```

**Panneaux du dashboard:**
| Position | Titre | Contenu |
|----------|-------|---------|
| [0,0] | Performance | Valeur portefeuille |
| [0,1] | Régimes | Scores crise/tendance |
| [1,0] | Risque Queue | Tail Exponent |
| [1,1] | Vol vs Entropie | Scatter coloré par Hurst |
| [2,0] | Signaux | Barres de position |
| [2,1] | Allocation | Exposition au temps |
| [3,0] | Drawdown | Perte depuis le pic |
| [3,1] | Statistiques | Tableau textuel |

---

### 📄 `main.py`

#### Fonction: `plot_features()`

**Signature:**
```python
def plot_features(features_df: pd.DataFrame, ticker: str) -> None
```

**Paramètres:**
| Param | Type | Description |
|-------|------|------------|
| `features_df` | pd.DataFrame | Indicateurs calculés |
| `ticker` | str | Symbole boursier |

**Side Effects:**
- Crée le répertoire `plots/`
- Sauvegarde `plots/{ticker}_features.png`

**Exemple:**
```python
from main import plot_features
from features import calculate_features

features = calculate_features(all_df, 'SPY')
plot_features(features, 'SPY')
# Sauvegarde: plots/SPY_features.png
```

**Graphiques générés:**
1. Volatilité glissante (20 jours)
2. Exposant de Hurst avec seuil 0.5
3. Exposant de queue avec alerte 2.5

#### Fonction: `main()`

**Signature:**
```python
def main() -> None
```

**Procédure:**
1. Charge les données
2. Calcule les features
3. Génère les graphiques
4. Affiche le résumé

**Utilisation:**
```bash
python main.py
```

---

## 🔄 Flow de données complet

```
main()
  │
  ├─→ get_data(['SPY', 'QQQ', 'GLD'])
  │     └─→ dict[DataFrame OHLCV]
  │
  ├─→ pd.concat() → MultiIndex DataFrame
  │
  ├─→ FOR ticker IN tickers:
  │     │
  │     ├─→ calculate_features(all_df, ticker)
  │     │     ├─→ rolling_volatility()
  │     │     ├─→ shannon_entropy()
  │     │     ├─→ hurst_exponent()
  │     │     ├─→ tail_exponent()
  │     │     ├─→ rolling_skewness()
  │     │     └─→ rolling_kurtosis()
  │     │         └─→ DataFrame[6 features]
  │     │
  │     └─→ plot_features(features, ticker)
  │         └─→ plots/{ticker}_features.png
  │
  └─→ OPTIONNEL (avec hedgefund):
        │
        ├─→ AdaptiveHedgeFund()
        │
        ├─→ fund.generate_signals(features, prices)
        │     ├─→ MarketRegimeDetector().detect_regime()
        │     ├─→ _create_trading_signal()
        │     └─→ _calculate_position_size()
        │         └─→ DataFrame[signals]
        │
        └─→ create_monitoring_dashboard()
            └─→ Figure matplotlib 4×2
```

---

## 📋 Types de données principaux

### DataFrame OHLCV
```python
# Structure: Index = DatetimeIndex, Colonnes = Open/High/Low/Close/Volume
           Open      High       Low     Close      Volume
Date
2023-12-29  461.27   464.88    460.50   461.14   41300000
2023-12-28  459.89   462.50    459.50   460.75   39200000
```

### DataFrame Features
```python
# Structure: Index = DatetimeIndex, Colonnes = 6 indicateurs
           volatility  shannon_entropy  hurst  tail_exponent  skewness  kurtosis
Date
2023-12-29     0.0087            1.15    0.58           2.98       0.05       0.82
2023-12-28     0.0089            1.18    0.57           2.95       0.08       0.78
```

### DataFrame Regimes
```python
# Structure: Index = DatetimeIndex, Colonnes = scores + régime dominant
           crisis_score  trend_score  mean_revert_score dominant_regime
Date
2023-12-29           0            0                  0        NEUTRAL
2023-12-28           0            1                  0        TRENDING
```

### DataFrame Signals
```python
# Structure: Index = DatetimeIndex, Colonnes = signal, size, régime, prix
                 signal   size     regime   price
Date
2023-12-29   LONG_TREND  6.86  TRENDING  461.14
2023-12-28   LONG_TREND  6.95  TRENDING  460.75
```

---

## 🔍 Import syntaxe

```python
# Imports principaux
from data import get_data
from features import calculate_features
from hedgefund import AdaptiveHedgeFund
from utils import MarketRegimeDetector, create_monitoring_dashboard
from main import plot_features, main

# Imports de sous-fonctions
from features import (rolling_volatility, shannon_entropy, hurst_exponent, 
                      tail_exponent, rolling_skewness, rolling_kurtosis)
```

---

## 📚 Conventions

### Noms de variables
- `df`, `data` : DataFrame
- `ticker` : Symbole boursier (str)
- `features` : Indicateurs (DataFrame 6 colonnes)
- `regimes` : Régimes détectés (DataFrame 4 colonnes)
- `signals` : Signaux de trading (DataFrame 4 colonnes)

### Conventions de format
- Capital en **millions EUR** (M EUR)
- Dates: **YYYY-MM-DD**
- Volatilité: **décimal** (0.01 = 1%)
- Rendements: **décimal** (0.05 = 5%)

---

**Fin de la référence d'API**
