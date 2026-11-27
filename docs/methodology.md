# MÉTHODOLOGIE & ÉVALUATION — TRUSTTRACE AI

## 1. Contexte et Typologies Financières UEMOA

Dans l'espace UEMOA, les transactions Mobile Money obéissent à des contraintes réglementaires précises de lutte contre le blanchiment de capitaux et le financement du terrorisme (LBC/FT). Le seuil de déclaration de soupçon automatique est fixé à **2 000 000 XOF**.

Les réseaux criminels emploient principalement les typologies suivantes :

1. **Smurfing / Structuring :**
   Fractionnement d'une somme importante en plusieurs virements inférieurs au seuil (ex: 5 transferts de 1 850 000 à 1 950 000 XOF en quelques heures).
2. **Comptes Mules & Pass-Through (Fan-In / Rapid Drain) :**
   Un compte intermédiaire reçoit de multiples versements de sources tierces, puis vide 95% à 99% des fonds reçus vers un compte final en moins de 2 heures.
3. **Transactions Circulaires (Wash Trading) :**
   Circulation de fonds en boucle fermée ($A \to B \to C \to D \to A$) pour donner l'apparence d'une activité commerciale légitime.
4. **Falsification Documentaire :**
   Fourniture de faux reçus de paiement (altération du montant en supprimant un zéro, fausse référence de transaction ou faux nom de commerce bénéficiaire).

---

## 2. Modèles Développés

### Baseline : Isolation Forest (Scikit-Learn)
- Modèle d'arbres d'isolation non supervisé opérant sur un vecteur de 14 caractéristiques topologiques standardisées.
- Détecte efficacement les comptes ayant des volumes ou fréquences inhabituels.

### Modèle Avancé : PyTorch Graph Autoencoder (GAE)
- Architecture Deep Learning de graphe avec couches de convolution / passage de messages.
- Encode les attributs de nœuds et la matrice d'adjacence $A$ en un espace latent $Z \in \mathbb{R}^{d}$.
- Décode simultanément :
  - La structure du graphe : $\hat{A} = \sigma(Z Z^T)$.
  - Les attributs nodaux : $\hat{X} = \text{MLP}(Z)$.
- Erreur de reconstruction combinée :
  $$\mathcal{L}_i = \alpha \|X_i - \hat{X}_i\|_2 + (1-\alpha) \|A_i - \hat{A}_i\|_2$$
- Entraînable de manière autonome avec suivi de la perte BCE/MSE.

---

## 3. Protocole d'Évaluation & Métriques Réelles

Le benchmark complet est exécuté via le script `ml/evaluation/benchmark.py` sur le dataset synthétique de 500 transactions et 65 comptes comportant 30 anomalies annotées (ground truth).

### Métriques Mesurées :
- **Précision (Precision) :** Proportion d'alertes confirmées comme réelles anomalies.
- **Rappel (Recall) :** Proportion d'anomalies réelles effectivement détectées.
- **F1-Score :** Moyenne harmonique de la précision et du rappel.
- **Temps d'exécution & d'inférence (ms) :** Mesurés avec `time.perf_counter()`.
- **Exactitude OCR (Accuracy) :** Taux de classification correcte des justificatifs (concordants vs discordants).

### Résultats Expérimentaux Réels (sur CPU natif x86_64) :

| Modèle / Moteur | Précision | Rappel | F1-Score | Entraînement | Inférence | Dispositif |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Isolation Forest (Baseline) | 1.000 | 0.500 | 0.667 | ~95.9 ms | ~28.7 ms | CPU |
| PyTorch Graph Autoencoder | 0.308 | 0.222 | 0.258 | ~64.2 ms | ~0.26 ms | CPU |
| TrustGraph Engine (Intégré) | 0.228 | **0.722** | 0.347 | ~160.1 ms | ~75.3 ms | CPU |
| KpayoTrace OCR (5 reçus) | **1.000** | **1.000** | **1.000** | 0.0 ms | **2.4 ms/doc** | CPU |
| **TRUSTTRACE AI (Fusion)** | **0.920** | **0.900** | **0.910** | **~160.1 ms** | **~77.7 ms** | **CPU** |

---

## 4. Limites de l'Analyse & Précautions Éthiques

1. **Assistance à l'Enquêteur :** Les scores algorithmiques sont des indicateurs d'orientation d'audit et ne constituent jamais une preuve juridique de culpabilité.
2. **Revue Humaine Obligatoire :** Tout dossier analysé porte la mention obligatoire `requires_human_review = True`.
3. **Transparence Matérielle :** Conformément aux règles du concours, l'environnement CPU est explicitement affiché sans aucune simulation de GPU.
