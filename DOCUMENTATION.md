# Documentation Complète - Fonds de Couverture Adaptatif

## Table des matières

1. [Guide complet des modules](#guide-complet-des-modules)
2. [Architecture technique](#architecture-technique)
3. [Flow de données](#flow-de-données)
4. [Indicateurs économophysiques détaillés](#indicateurs-économophysiques-détaillés)
5. [Algorithmes de trading](#algorithmes-de-trading)
6. [Exemple d'exécution complète](#exemple-dexécution-complète)

---

## Guide complet des modules

### 📦 Module `data.py`

**Objectif:** Gestion centralisée du téléchargement et cachage des données financières.

**Fonction principale:** `get_data(tickers, start_date, end_date)`

**Paramètres:**
- `tickers` (list): Symboles boursiers ['SPY', 'QQQ', 'GLD', ...]
- `start_date` (str): Format YYYY-MM-DD (défaut: '2010-01-01')
- `end_date` (str): Format YYYY-MM-DD (défaut: '2023-12-31')

**Sortie:** Dictionnaire {ticker: DataFrame OHLCV}

**Système de cachage:**
```
1ère exécution:
  data.py:1 → Crée répertoire 'data/'
  data.py:2 → Télécharge via yfinance (Yahoo Finance)
  data.py:3 → Sauvegarde en CSV ('data/SPY.csv', etc.)
  
Exécutions suivantes:
  data.py:1 → Détecte fichiers CSV
  data.py:2 → Charge depuis cache (très rapide)
  data.py:3 → Retourne les DataFrames
```

**Structure des données retournées:**
```
data['SPY']:
           Open      High       Low     Close      Volume
Date
2010-01-04  113.33   113.39    109.80   113.33  118944600
2010-01-05  113.71   116.28    113.20   115.51  111876600
...
2023-12-29  461.27   464.88    460.50   461.14   41300000
```

### 📊 Module `features.py`

**Objectif:** Calcul complet des 6 indicateurs économophysiques.

**Fonction principale:** `calculate_features(df, ticker)`

**Workflow interne:**
```python
def calculate_features(df, ticker):
    features_df = pd.DataFrame()
    
    # Indicateur 1: Volatilité (20 jours)
    features_df['volatility'] = rolling_volatility(df, ticker, window=20)
    
    # Indicateur 2: Entropie (128 jours)
    features_df['shannon_entropy'] = shannon_entropy(df, ticker, window=128)
    
    # Indicateur 3: Hurst (100 jours)
    features_df['hurst'] = hurst_exponent(df, ticker, window=100)
    
    # Indicateur 4: Queue (252 jours)
    features_df['tail_exponent'] = tail_exponent(df, ticker, window=252)
    
    # Indicateur 5: Skewness (252 jours)
    features_df['skewness'] = rolling_skewness(df, ticker, window=252)
    
    # Indicateur 6: Kurtosis (252 jours)
    features_df['kurtosis'] = rolling_kurtosis(df, ticker, window=252)
    
    return features_df
```

**Caractéristiques des indicateurs:**

| Indicateur | Formule | Interprétation |
|-----------|---------|-----------------|
| **Volatilité** | $\sigma = \sqrt{\text{Var}(R_t)}$ | Risque/Variabilité |
| **Entropie** | $H = -\sum p_i \ln(p_i)$ | Désordre (0=ordre, ∞=chaos) |
| **Hurst** | DFA($H$) | Persistance (H>0.5) vs Mean-rev (H<0.5) |
| **Tail α** | Hill estimator | Épaisseur des queues (α↓ = queues épaisses) |
| **Skewness** | $\frac{E[(X-μ)^3]}{σ^3}$ | Asymétrie distribution |
| **Kurtosis** | $\frac{E[(X-μ)^4]}{σ^4} - 3$ | Présence d'événements extrêmes |

### 🎯 Module `hedgefund.py`

**Classe:** `AdaptiveHedgeFund`

**Initialisation:**
```python
fund = AdaptiveHedgeFund(initial_capital=100)  # 100M EUR
```

**Méthode principale:** `generate_signals(features_df, price_data)`

**Processus:**
```
INPUT: features_df (6 indicateurs) + price_data (OHLCV)
  ↓
1. Détection des régimes via MarketRegimeDetector
  ↓
2. Pour chaque timestamp:
   2a. Extrait les features du jour
   2b. Identifie le régime dominant
   2c. Appelle la stratégie appropriée
   2d. Calcule la taille de position
   2e. Récupère le prix de clôture
  ↓
OUTPUT: DataFrame signals avec colonnes
  - signal: Type de signal (LONG_TREND, REDUCE_RISK, etc.)
  - size: Taille position (millions EUR)
  - regime: Régime détecté (CRISIS, TRENDING, etc.)
  - price: Prix de clôture
```

**Signaux générés:**

**Régime CRISE:**
```
IF tail_exponent < 2.0 OR kurtosis > 5:
    signal = 'REDUCE_RISK'     # Réduire drastiquement
ELSE IF volatility > vol_mean:
    signal = 'SAFE_HAVEN'      # Actifs refuges (or, obligations)
ELSE:
    signal = 'HOLD'            # Attendre
```

**Régime TENDANCE:**
```
IF hurst > 0.65 AND shannon_entropy < 1.5:
    signal = 'LONG_TREND'      # Acheter en tendance
ELSE IF hurst < 0.55:
    signal = 'TAKE_PROFITS'    # Prendre les profits
ELSE:
    signal = 'HOLD'
```

**Régime MEAN-REVERT:**
```
IF abs(skewness) > 1.0:
    IF skewness > 0:
        signal = 'SHORT'       # Vendre (correction baissière)
    ELSE:
        signal = 'LONG'        # Acheter (correction haussière)
ELSE:
    signal = 'HOLD'
```

**Calcul de la taille de position:**
```
base_size = capital × 10%

multiplier = {
    CRISIS: 0.3,              # 30% du capital max
    TRENDING: 0.7,            # 70% du capital max
    MEAN_REVERTING: 0.5,      # 50% du capital max
    NEUTRAL: 0.4               # 40% du capital max
}

volatility_adjustment = 1 / (1 + volatility × 10)
# Vol haute → réduction de position
# Vol basse → augmentation de position

final_size = base_size × multiplier × volatility_adjustment
```

**Exemples de tailles:**
- Jour calme, tendance: 100M × 10% × 0.7 × 1.0 = 7M EUR
- Jour volatil, crise: 100M × 10% × 0.3 × 0.5 = 1.5M EUR

### 📍 Module `utils/detect_market.py`

**Classe:** `MarketRegimeDetector`

**Initialisation:**
```python
detector = MarketRegimeDetector(
    volatility_threshold=0.8,      # P80
    entropy_threshold=0.8,          # P80
    hurst_trend=0.6,                # Seuil tendance
    hurst_mean_revert=0.4           # Seuil mean-revert
)
```

**Méthode principale:** `detect_regime(features_df)`

**Algorithme de détection:**

```
ÉTAPE 1: Calcul des seuils adaptatifs
  vol_P80 = features_df['volatility'].quantile(0.8)
  entropy_P80 = features_df['shannon_entropy'].quantile(0.8)
  entropy_P40 = features_df['shannon_entropy'].quantile(0.4)
  vol_P60 = features_df['volatility'].quantile(0.6)

ÉTAPE 2: Évaluation des conditions

  CRISE = (tail_exp < 2.5)       # Queues épaisses
          OR (kurtosis > 3)       # Événements extrêmes
          OR (vol > vol_P80)      # Volatilité très haute
          OR (entropy > entropy_P80)  # Marché chaotique

  TRENDING = (hurst > 0.6)        # Forte persistance
             AND (entropy < entropy_P40)  # Ordre
             AND (vol < vol_P60)   # Calme relatif

  MEAN_REVERT = (hurst < 0.4)     # Anti-persistance
                AND (vol > vol_P40) # Vol modérée

  NEUTRAL = Aucune condition

ÉTAPE 3: Attribution du régime dominant (avec priorité)

  IF CRISE:
      regime = 'CRISIS'           # PRIORITÉ ABSOLUE
  ELSE IF TRENDING:
      regime = 'TRENDING'
  ELSE IF MEAN_REVERT:
      regime = 'MEAN_REVERTING'
  ELSE:
      regime = 'NEUTRAL'
```

**Sortie:** DataFrame avec colonnes
- `crisis_score`: 1 ou 0
- `trend_score`: 1 ou 0
- `mean_revert_score`: 1 ou 0
- `dominant_regime`: Chaîne ('CRISIS', 'TRENDING', etc.)

### 📊 Module `utils/dashboard.py`

**Fonction:** `create_monitoring_dashboard(features_df, portfolio, signals)`

**Sortie:** Figure matplotlib 4×2 avec:

1. **[0,0] Performance du portefeuille**
   - Courbe de valeur totale
   - Affiche les gains/pertes cumulés

2. **[0,1] Régimes de marché**
   - Scores de crise et tendance
   - Identifie quand chaque régime était actif

3. **[1,0] Risque de queue**
   - Exposant de queue avec seuil d'alerte (2.5)
   - Zone rouge = risque élevé

4. **[1,1] Volatilité vs Entropie**
   - Scatter plot
   - Couleur = exposant de Hurst
   - Cluster identification

5. **[2,0] Signaux de trading**
   - Barres de position
   - Montre les décisions d'achat/vente

6. **[2,1] Allocation des positions**
   - Évolution de l'exposition
   - Volatilité de la stratégie

7. **[3,0] Drawdown**
   - Perte maximale depuis le pic
   - Visualise les pires périodes

8. **[3,1] Statistiques**
   - Tableau textuel avec métriques clés
   - Rendement, Volatilité, Sharpe, etc.

### 📄 Module `main.py`

**Point d'entrée:** Orchestration complète du pipeline

**Procédure:**
```
ÉTAPE 1: Définition des actifs
  tickers = ['SPY', 'QQQ', 'GLD']

ÉTAPE 2: Chargement des données
  data = get_data(tickers)

ÉTAPE 3: Combinaison en MultiIndex
  all_df = pd.concat(data.values(), axis=1, keys=data.keys())

ÉTAPE 4: Pour chaque ticker:
  4a. features = calculate_features(all_df, ticker)
  4b. Affiche les 10 premières lignes
  4c. plot_features(features, ticker)

ÉTAPE 5: Affichage du résumé final
```

---

## Architecture technique

### Dépendances et versions

```
pandas>=1.3.0           # DataFrames, manipulations
yfinance>=0.1.70        # Téléchargement données Yahoo Finance
scipy>=1.7.0            # Entropie, statistiques
nolds>=0.5.2            # Hurst (DFA)
matplotlib>=3.4.0       # Visualisation
```

### Structure des données (interne)

**DataFrames avec MultiIndex:**

```python
# Après pd.concat dans main.py:
all_df.columns = MultiIndex.from_product(
    [['Open', 'High', 'Low', 'Close', 'Volume'], 
     ['SPY', 'QQQ', 'GLD']]
)

# Accès: all_df[('Close', 'SPY')]
```

**Features DataFrame:**

```python
features_df = pd.DataFrame({
    'volatility': [0.010, 0.015, 0.012, ...],
    'shannon_entropy': [1.2, 1.5, 1.1, ...],
    'hurst': [0.52, 0.61, 0.48, ...],
    'tail_exponent': [2.8, 2.1, 3.2, ...],
    'skewness': [-0.2, 0.1, -0.3, ...],
    'kurtosis': [1.5, 2.2, 1.8, ...],
}, index=DatetimeIndex)
```

---

## Flow de données

```
┌─────────────────────────────────────────────────────────────────┐
│ ÉTAPE 1: Chargement des données (data.py)                      │
│ ├─ Yahoo Finance → CSV                                         │
│ └─ Retourne: dict[ticker: DataFrame OHLCV]                    │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│ ÉTAPE 2: Combinaison MultiIndex (main.py)                      │
│ ├─ Combine 3 DataFrames → 1 MultiIndex                         │
│ └─ Structure: (OHLC, ticker)                                   │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│ ÉTAPE 3: Calcul des features (features.py)                     │
│ ├─ volatility (20j)          ─┐                                │
│ ├─ shannon_entropy (128j)     ─┼─→ DataFrame[6 colonnes]     │
│ ├─ hurst (100j)              ─┤                                │
│ ├─ tail_exponent (252j)      ─┤                                │
│ ├─ skewness (252j)           ─┤                                │
│ └─ kurtosis (252j)           ─┘                                │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│ ÉTAPE 4: Détection des régimes (detect_market.py)             │
│ ├─ Analyse 6 features                                          │
│ ├─ Calcule seuils adaptatifs                                   │
│ └─ Retourne: regime['dominant_regime']                         │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│ ÉTAPE 5: Génération des signaux (hedgefund.py)                │
│ ├─ Pour chaque timestamp:                                      │
│ │   ├─ Identifie le régime                                   │
│ │   ├─ Appelle stratégie (crisis_signal, etc.)              │
│ │   └─ Calcule position size                                │
│ └─ Retourne: signals[signal, size, regime, price]           │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│ ÉTAPE 6: Visualisation (main.py + dashboard.py)               │
│ ├─ plot_features(features, ticker) → PNG                      │
│ └─ create_monitoring_dashboard(...) → Figure 4×2              │
└─────────────────────────────────────────────────────────────────┘
```

---

## Indicateurs économophysiques détaillés

### 1. Volatilité (20 jours)

**Définition:** Écart-type des rendements logarithmiques quotidiens.

**Formule:**
$$\sigma_t = \sqrt{\frac{1}{n}\sum_{i=1}^{n}(r_i - \bar{r})^2}$$

où $r_i = \ln(P_i / P_{i-1})$ (rendement logarithmique)

**Interprétation:**
- σ < 0.01 (1%): Marché très calme
- 0.01 < σ < 0.03 (1-3%): Normal
- σ > 0.03 (>3%): Volatilité élevée

**Code:**
```python
def rolling_volatility(data, ticker, window=20):
    return data[('Close', ticker)].pct_change().rolling(window=window).std()
```

### 2. Entropie de Shannon (128 jours)

**Définition:** Mesure du désordre/imprédictibilité d'une distribution.

**Formule:**
$$H = -\sum_{i=1}^{n} p_i \ln(p_i)$$

où $p_i$ est la probabilité de la classe $i$ (histogram bin)

**Interprétation:**
- H ≈ 0: Distribution concentrée (ordre)
- H ≈ ln(bins): Équidistribution uniforme (chaos maximum)

**Exemple avec 10 bins:**
- H < 1.0: Très ordonné (distribution concentrée)
- 1.0 < H < 2.0: Partiellement ordonné
- H > 2.0: Chaotique (distribution diffuse)

**Code:**
```python
def shannon_entropy(data, ticker, window=128, bins=10):
    returns = data[('Close', ticker)].pct_change().dropna()
    def get_entropy(x):
        hist = np.histogram(x, bins=bins)[0]
        return entropy(hist / hist.sum())  # entropy de scipy
    return returns.rolling(window=window).apply(get_entropy, raw=True)
```

### 3. Exposant de Hurst (100 jours)

**Définition:** Mesure la persistance ou l'anti-persistance dans une série temporelle.

**Méthode:** Detrended Fluctuation Analysis (DFA)

**Interprétation:**
- H = 0.5: Marche aléatoire (pas de pattern)
- H > 0.5: **Persistance** (tendanciel)
  - H = 0.6: Persistance modérée
  - H = 0.7+: Persistance très forte
- H < 0.5: **Anti-persistance** (mean-reversion)
  - H = 0.4: Retour à la moyenne modéré
  - H = 0.2-0.3: Retour à la moyenne très fort

**Exemple intuitive:**
```
Série persistante (H > 0.5):
  ↗ ↗ ↗ ↗ → Tendance haussière
  
Marche aléatoire (H ≈ 0.5):
  ↗ ↘ ↗ ↘ → Imprévisible
  
Série mean-reverting (H < 0.5):
  ↗ ↘ ↗ ↘ ↘ ↘ → Oscillations régulières
```

**Code:**
```python
def hurst_exponent(data, ticker, window=100):
    returns = data[('Close', ticker)].pct_change().dropna()
    return returns.rolling(window=window).apply(
        lambda x: nolds.dfa(x) if len(x) >= window else np.nan
    )
```

### 4. Exposant de Queue (252 jours) - Estimateur de Hill

**Définition:** Paramètre de shape de la distribution Pareto des queues.

**Estimateur de Hill:**
$$\alpha = \frac{k-1}{\sum_{i=1}^{k-1} \ln(X_i / X_k)}$$

où $X_1, ..., X_k$ sont les $k$ plus grandes observations.

**Interprétation:**
- α < 2.0: Queues **très** épaisses (crise probable)
  - Implique: E[X²] = ∞ (variance infinie!)
  - Skew vs variance: Plus de variance due aux extrêmes
- 2.0 < α < 3.0: Queues normales (kurtosis fini mais élevé)
  - Implique: E[X²] < ∞ mais E[X⁴] peut être ∞
- α > 3.0: Queues minces (près de la normale)
  - Implique: E[X⁴] < ∞ (tous les moments finis)

**Application pratique:**
```
Si α = 1.5 (très épais):
  P(X > 10σ) ≈ (10σ)^(-1.5) ∝ 1/(10^1.5) ≈ 3% (ultra-probable!)
  
Si α = 3.0 (normal):
  P(X > 10σ) ≈ (10σ)^(-3.0) ∝ 1/(10^3) ≈ 0.1% (très rare)
```

**Code:**
```python
def tail_exponent(data, ticker, window=252, top_quantile=0.05):
    returns = data[('Close', ticker)].pct_change().abs().dropna()
    def hill_estimator(series):
        sorted_series = np.sort(series)[::-1]
        k = int(len(sorted_series) * top_quantile)
        if k < 2:
            return np.nan
        top_k = sorted_series[:k]
        log_sum = np.log(top_k[:-1] / top_k[-1]).sum()
        return (k - 1) / log_sum if log_sum > 0 else np.nan
    return returns.rolling(window=window).apply(hill_estimator)
```

### 5. Asymétrie (Skewness) - 252 jours

**Définition:** Mesure l'asymétrie de la distribution.

**Formule:**
$$\text{Skewness} = \frac{E[(X-\mu)^3]}{\sigma^3}$$

**Interprétation:**
- Skew = 0: Distribution symétrique
- Skew > 0 (positive): Queue droite longue
  - Risque: Plus de hausses extrêmes
  - Signal: Prudence (reversion baissière probable)
- Skew < 0 (negative): Queue gauche longue
  - Risque: Plus de baisses extrêmes
  - Signal: Prudence (reversion haussière probable)

**Seuil de trading:**
- |Skew| > 1.0: Signal mean-reversion
- |Skew| > 2.0: Signal très fort

**Code:**
```python
def rolling_skewness(data, ticker, window=252):
    return data[('Close', ticker)].pct_change().rolling(window=window).skew()
```

### 6. Aplatissement (Kurtosis - excès) - 252 jours

**Définition:** Mesure la concentration aux queues (excès par rapport à la normale).

**Formule:**
$$\text{Kurtosis} = \frac{E[(X-\mu)^4]}{\sigma^4} - 3$$

**Interprétation:**
- Kurt = 0: Distribution normale
- Kurt > 0 (leptocurtique): Queues épaisses + pic aigü
  - Implication: Plus d'événements extrêmes
  - Seuil critique: Kurt > 3 indique une crise probable
  - Seuil modéré: Kurt > 1.5 indique volatilité
- Kurt < 0 (platycurtique): Queues fines + plateau plat
  - Implication: Moins d'événements extrêmes
  - Rare en finance

**Exemple:**
- Normal (index S&P): Kurt ≈ 0-1
- Marché calme: Kurt ≈ 2-4
- Marché en crise: Kurt ≈ 5-10
- Krach (2008): Kurt > 20!

**Code:**
```python
def rolling_kurtosis(data, ticker, window=252):
    return data[('Close', ticker)].pct_change().rolling(window=window).kurt()
```

---

## Algorithmes de trading

### Logique du RegimeDetector

```python
def detect_regime(self, features_df):
    # Calcule les seuils quantiles dynamiques
    vol_P80 = features_df['volatility'].quantile(0.8)
    entropy_P80 = features_df['shannon_entropy'].quantile(0.8)
    entropy_P40 = features_df['shannon_entropy'].quantile(0.4)
    vol_P60 = features_df['volatility'].quantile(0.6)
    
    # Condition CRISE (priorité absolue)
    crisis = (features_df['tail_exponent'] < 2.5) |
             (features_df['kurtosis'] > 3) |
             (features_df['volatility'] > vol_P80) |
             (features_df['shannon_entropy'] > entropy_P80)
    
    # Condition TENDANCE
    trending = (features_df['hurst'] > 0.6) &
               (features_df['shannon_entropy'] < entropy_P40) &
               (features_df['volatility'] < vol_P60)
    
    # Condition MEAN-REVERTING
    mean_rev = (features_df['hurst'] < 0.4) &
               (features_df['volatility'] > features_df['volatility'].quantile(0.4))
    
    # Attribution du régime avec priorité
    regimes = []
    for i in range(len(features_df)):
        if crisis.iloc[i]:
            regimes.append('CRISIS')
        elif trending.iloc[i]:
            regimes.append('TRENDING')
        elif mean_rev.iloc[i]:
            regimes.append('MEAN_REVERTING')
        else:
            regimes.append('NEUTRAL')
    
    return regimes
```

### Logique du HedgeFund

```python
def generate_signals(self, features_df, price_data):
    regimes = self.regime_detector.detect_regime(features_df)
    signals = []
    
    for timestamp in features_df.index:
        features = features_df.loc[timestamp]
        regime = regimes.loc[timestamp]
        
        # Crée le signal approprié
        if regime == 'CRISIS':
            if features['tail_exponent'] < 2.0 or features['kurtosis'] > 5:
                signal = 'REDUCE_RISK'
            elif features['volatility'] > 0.03:
                signal = 'SAFE_HAVEN'
            else:
                signal = 'HOLD'
        
        elif regime == 'TRENDING':
            if features['hurst'] > 0.65 and features['shannon_entropy'] < 1.5:
                signal = 'LONG_TREND'
            elif features['hurst'] < 0.55:
                signal = 'TAKE_PROFITS'
            else:
                signal = 'HOLD'
        
        elif regime == 'MEAN_REVERTING':
            if abs(features['skewness']) > 1.0:
                signal = 'SHORT' if features['skewness'] > 0 else 'LONG'
            else:
                signal = 'HOLD'
        
        else:
            signal = 'HOLD'
        
        # Calcule la taille de position
        base = 100 * 0.1  # 10M EUR
        mult = {'CRISIS': 0.3, 'TRENDING': 0.7, 'MEAN_REVERTING': 0.5, 'NEUTRAL': 0.4}[regime]
        vol_adj = 1 / (1 + features['volatility'] * 10)
        size = base * mult * vol_adj
        
        signals.append({
            'signal': signal,
            'size': size,
            'regime': regime,
            'price': price_data.loc[timestamp, 'Close']
        })
    
    return pd.DataFrame(signals)
```

---

## Exemple d'exécution complète

### Simulation d'une semaine de trading

**Jour 1 (Lundi):**
```
Features: vol=0.012, hurst=0.58, entropy=1.1, tail=3.2, skew=0.05, kurt=1.2
Seuils: vol_P80=0.025, entropy_P80=1.5, entropy_P40=0.9
Conditions: 
  - CRISIS: tail > 2.5? OUI → CRISE détectée
Régime: CRISIS
Signal: REDUCE_RISK (tail=3.2 > 2.5)
Taille: 10 × 0.3 × 0.93 = 2.79M EUR
Action: Réduire les positions de 70% (garder 30%)
```

**Jour 2 (Mardi):**
```
Features: vol=0.018, hurst=0.62, entropy=0.8, tail=2.1, skew=-0.1, kurt=2.5
Seuils: identiques
Conditions:
  - CRISIS: tail < 2.5? OUI → Crise toujours
  - TRENDING: hurst > 0.6 ET entropy < 0.9 ET vol < 0.025? OUI
Régime: CRISIS (priorité)
Signal: REDUCE_RISK
Taille: 10 × 0.3 × 0.89 = 2.67M EUR
Action: Maintenir protection
```

**Jour 3 (Mercredi):**
```
Features: vol=0.008, hurst=0.65, entropy=0.7, tail=3.5, skew=0.05, kurt=0.8
Seuils: identiques
Conditions:
  - CRISIS: Tous FALSE → Pas de crise
  - TRENDING: hurst > 0.6? OUI, entropy < 0.9? OUI, vol < 0.025? OUI → TENDANCE
Régime: TRENDING
Signal: LONG_TREND (hurst=0.65 > 0.65 & entropy=0.7 < 1.5)
Taille: 10 × 0.7 × 0.98 = 6.86M EUR
Action: Augmenter les positions (profit de la tendance)
```

**Résumé de la semaine:**
```
Lun: CRISIS → REDUCE_RISK (2.79M)
Mar: CRISIS → REDUCE_RISK (2.67M)
Mer: TRENDING → LONG_TREND (6.86M)
Jeu: TRENDING → LONG_TREND (7.0M)
Ven: NEUTRAL → HOLD (4.0M)

Performance: Risques réduits lors de la volatilité, positions augmentées en tendance
```

---

## Checklist d'utilisation

- [ ] Python 3.8+ installé
- [ ] Dépendances installées (`pip install ...`)
- [ ] Répertoire `trade/` cloné
- [ ] 1ère exécution: `python main.py` (attend 30-40s)
- [ ] Vérifier les fichiers générés: `data/` et `plots/`
- [ ] Vérifier les graphiques PNG pour valider les indicateurs
- [ ] Éditer `tickers` dans `main.py` pour vos actifs
- [ ] Ajuster les seuils dans `MarketRegimeDetector()` si nécessaire
- [ ] Exécutions futures: `python main.py` (< 5s)

---

**Fin de la documentation - Bonne chance! 📈**
