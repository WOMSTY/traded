# 📖 Index de Documentation - Projet Hedge Fund Adaptatif

## 🗂️ Structure de la documentation

Ce projet est fourni avec une documentation exhaustive en français. Voici comment la naviguer selon vos besoins.

---

## 🚀 Je veux juste commencer rapidement

**→ Lire:** [`QUICKSTART.md`](QUICKSTART.md)

Contient:
- Installation en 2 minutes ⚡
- Première exécution pas à pas
- Interprétation des résultats
- Personnalisation simple

**Temps de lecture:** 5 minutes

---

## 📚 Je veux comprendre le projet

**→ Lire:** [`README.md`](README.md)

Contient:
- Vue d'ensemble complète
- Architecture du projet
- Concepts clés (régimes, indicateurs)
- Installation détaillée
- Résolution de problèmes

**Temps de lecture:** 15 minutes

---

## 🔧 Je veux développer et modifier

**→ Lire:** [`DOCUMENTATION.md`](DOCUMENTATION.md)

Contient:
- Guide complet de chaque module
- Formules mathématiques détaillées
- Algorithmes complets avec pseudo-code
- Flow de données interne
- Exemples de trading

**Temps de lecture:** 45 minutes

---

## 💻 Je veux utiliser l'API

**→ Lire:** [`API.md`](API.md)

Contient:
- Signature de chaque fonction
- Paramètres et types
- Exemples de code
- Structures de données
- Convention de nommage

**Temps de lecture:** 30 minutes

---

## 📋 Tableau de sélection rapide

| Besoin | Fichier | Section |
|--------|---------|---------|
| Installer | QUICKSTART.md | Étape 1 |
| Premiers graphiques | QUICKSTART.md | Étape 2-3 |
| Modifier les actifs | QUICKSTART.md | Personnaliser |
| Comprendre volatilité | README.md | Concepts clés |
| Comprendre Hurst | DOCUMENTATION.md | Hurst Exponent |
| Modifier seuils | DOCUMENTATION.md | Algorithmes |
| Utiliser AdaptiveHedgeFund | API.md | `hedgefund.py` |
| Backtester la stratégie | DOCUMENTATION.md | Exemple d'exécution |
| Déboguer un problème | README.md | Dépannage |

---

## 📁 Fichiers du projet

### Documentation
```
├── README.md           ← VUE D'ENSEMBLE (20 min)
├── QUICKSTART.md       ← DÉMARRAGE RAPIDE (5 min)
├── DOCUMENTATION.md    ← GUIDE COMPLET (45 min)
├── API.md              ← RÉFÉRENCE API (30 min)
├── INDEX.md            ← CE FICHIER
└── INSTALL.py          ← Assistant d'installation
```

### Code principal
```
├── main.py             ← Point d'entrée principal
├── data.py             ← Gestion des données
├── features.py         ← Calcul indicateurs
├── hedgefund.py        ← Moteur de trading
└── utils/
    ├── detect_market.py ← Détection régimes
    ├── dashboard.py     ← Visualisation
    └── __init__.py
```

### Données (généré)
```
├── data/               ← Cache CSV (créé)
│   ├── SPY.csv
│   ├── QQQ.csv
│   └── GLD.csv
└── plots/              ← Graphiques (créé)
    ├── SPY_features.png
    ├── QQQ_features.png
    └── GLD_features.png
```

---

## 🎯 Parcours recommandé

### Pour un débutant (1 heure)
1. **QUICKSTART.md** (5 min) - Installation et résultats
2. **Ouvrir les graphiques PNG** (5 min) - Visualiser les données
3. **README.md - Concepts clés** (20 min) - Comprendre régimes/indicateurs
4. **README.md - Modules** (20 min) - Voir comment ça marche
5. **Tester avec vos propres actifs** (10 min)

### Pour un développeur (3 heures)
1. **README.md** (20 min) - Vue d'ensemble
2. **DOCUMENTATION.md - Architecture** (30 min) - Flow de données
3. **DOCUMENTATION.md - Indicateurs** (45 min) - Formules et méthodes
4. **API.md** (30 min) - Signatures complètes
5. **DOCUMENTATION.md - Algorithmes** (30 min) - Logique de trading
6. **Modifier le code** (30 min) - Ajouter vos propres fonctions

### Pour un trader (2 heures)
1. **QUICKSTART.md** (5 min) - Installation
2. **QUICKSTART.md - Graphiques** (10 min) - Interprétation
3. **README.md - Régimes** (15 min) - Signaux de trading
4. **API.md - HedgeFund** (30 min) - Utiliser la classe
5. **DOCUMENTATION.md - Exemple** (20 min) - Simulation d'une semaine
6. **Backtester** (40 min) - Valider sur vos données

---

## 🔍 Glossaire des termes clés

| Terme | Explication | Voir |
|-------|------------|------|
| **CRISE** | Régime volatile avec queues épaisses | README.md, Régimes |
| **TENDANCE** | Régime persistant (momentum) | README.md, Régimes |
| **MEAN-REVERT** | Régime anti-persistant (cycles) | README.md, Régimes |
| **Hurst** | Indicateur de persistance (0-1) | DOCUMENTATION.md, Hurst |
| **Volatilité** | Variabilité des rendements (%) | DOCUMENTATION.md, Volatilité |
| **Entropie** | Mesure du désordre (0-∞) | DOCUMENTATION.md, Entropy |
| **Tail Exponent** | Épaisseur des queues (1-4) | DOCUMENTATION.md, Tail |
| **Skewness** | Asymétrie de distribution (-2 à +2) | DOCUMENTATION.md, Skew |
| **Kurtosis** | Présence d'extrêmes (0 à ∞) | DOCUMENTATION.md, Kurt |
| **Signal** | Recommandation d'action (LONG, SHORT, etc.) | API.md, Signaux |
| **Position Size** | Taille du placement en millions EUR | API.md, Position |

---

## 🎓 Parcours d'apprentissage par profil

### 🧑‍💼 Gestionnaire de portefeuille
1. Lire: QUICKSTART + README résumé
2. Consulter: Dashboard et graphiques générés
3. Décider: Basé sur les régimes détectés
**Durée:** 30 minutes

### 👨‍💻 Développeur Python
1. Lire: README + DOCUMENTATION
2. Étudier: Code source (fortement commenté)
3. Modifier: features.py et hedgefund.py
4. Étendre: Ajouter vos indicateurs
**Durée:** 3 heures

### 📊 Data Scientist / Quant
1. Lire: DOCUMENTATION complet
2. Étudier: Formules mathématiques
3. Analyser: Backtest avec vos données
4. Optimiser: Paramètres via walk-forward
**Durée:** 4+ heures

### 💰 Trader
1. Lire: QUICKSTART + README régimes
2. Interpréter: Graphiques et signaux
3. Valider: Sur historique complet
4. Implémenter: Sur données temps réel
**Durée:** 2 heures

---

## ❓ Questions par catégorie

### Installation
- "Comment installer?" → QUICKSTART.md, Étape 1
- "Quel Python?" → README.md, Prérequis
- "Quelles dépendances?" → README.md, Dépendances
- "Erreur lors de l'install?" → README.md, Dépannage

### Utilisation
- "Comment utiliser main.py?" → QUICKSTART.md, Étape 2
- "Comment lire les graphiques?" → QUICKSTART.md, Graphiques
- "Comment personnaliser?" → QUICKSTART.md, Personnaliser
- "Comment utiliser AdaptiveHedgeFund?" → API.md, HedgeFund

### Concepts
- "Qu'est-ce qu'un régime?" → README.md, Régimes
- "Comment fonctionne Hurst?" → DOCUMENTATION.md, Hurst
- "Pourquoi 6 indicateurs?" → DOCUMENTATION.md, Indicateurs
- "Comment les signaux sont générés?" → DOCUMENTATION.md, Algorithmes

### Développement
- "Comment ajouter un indicateur?" → DOCUMENTATION.md, Modules
- "Modifier les seuils?" → API.md, MarketRegimeDetector
- "Créer une nouvelle stratégie?" → DOCUMENTATION.md, Algorithmes
- "Backtester?" → DOCUMENTATION.md, Exemple complet

### Dépannage
- "Pas de données?" → README.md, Dépannage
- "Fichiers corrompus?" → QUICKSTART.md, FAQ
- "Erreur Python?" → README.md, Dépannage
- "Graphiques vides?" → QUICKSTART.md, Dépannage

---

## 🔗 Liens internes (dans les fichiers)

**README.md** contient des liens vers:
- Guide d'installation
- Concepts clés
- Module descriptions
- Ressources externes

**DOCUMENTATION.md** contient:
- Flow diagrammes
- Formules mathématiques
- Pseudo-code détaillé
- Exemples de simulation

**API.md** est organisée par:
- Module (data, features, etc.)
- Fonction/Classe
- Signature et paramètres
- Exemples d'usage

---

## 📝 Convention de lecture

### Symbols utilisés dans la doc

| Symbol | Signification |
|--------|--------------|
| ✓ | Vérification à faire |
| → | Voir ce fichier |
| ⚠️ | Attention, point important |
| 📊 | Données/visualisation |
| 💡 | Conseil ou astuce |
| ❌ | Erreur possible |
| ✅ | Complété/Succès |

### Niveaux de difficulté

- ⭐ Basique (usage simple)
- ⭐⭐ Intermédiaire (modifications)
- ⭐⭐⭐ Avancé (développement)
- ⭐⭐⭐⭐ Expert (recherche)

---

## 🆘 Je suis bloqué!

1. **Vérifier le dépannage** → README.md, Dépannage
2. **Chercher le terme** → Glossaire (ci-dessus)
3. **Consulter l'API** → API.md, Index
4. **Lire les commentaires du code** → Tous les fichiers .py

---

## 📚 Ressources complémentaires

Dans le projet:
- Code fortement commenté en français
- Docstrings detaillées (format Google)
- Exemples d'utilisation en Docstring

Externes:
- Wikipedia: Hurst Exponent
- Wikipedia: Pareto Distribution
- Papers: Mantegna & Stanley "Econophysics"

---

## 🎯 Quick links par fichier

```
README.md
  └─ TABLE DES MATIÈRES au début

QUICKSTART.md  
  └─ Cas d'usage | Questions FAQ | Ressources

DOCUMENTATION.md
  └─ TABLE DES MATIÈRES | Index des modules

API.md
  └─ Flux de données complet | Types de données

Chaque fichier .py
  └─ Docstring au début du module
  └─ Docstring détaillée par fonction
```

---

## ✅ Checklist de première utilisation

- [ ] Consulter QUICKSTART.md
- [ ] Exécuter `python main.py`
- [ ] Ouvrir les 3 graphiques PNG
- [ ] Lire README.md - Régimes
- [ ] Consulter API.md pour utiliser les classes
- [ ] Tester avec un nouvel actif
- [ ] Marquer cette page comme favori 👍

---

**Bonne exploration! 🚀**

*Dernière mise à jour: November 2025*
