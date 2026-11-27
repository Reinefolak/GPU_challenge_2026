# ARCHITECTURE TECHNIQUE — TRUSTTRACE AI

## 1. Vue d'Ensemble

**TRUSTTRACE AI** est une plateforme modulaire d'investigation financière intelligente conçue pour l'audit des flux Mobile Money dans l'espace UEMOA (Bénin, Sénégal, Côte d'Ivoire, Togo). Elle combine deux moteurs d'intelligence artificielle complémentaires :

1. **TRUSTGRAPH (Moteur d'Intelligence Relationnelle) :**
   - Modélise les comptes sous forme de nœuds et les transactions financières sous forme d'arêtes orientées dans un multi-graphe dirigé (`MultiDiGraph`).
   - Calcule des métriques topologiques avancées (in/out-degree, net-flow, ratio de vidage, PageRank pondéré, temps inter-transactions).
   - Détecte les typologies de criminalité financière :
     - *Smurfing / Structuring* : fractionnement répétitif sous le seuil réglementaire de 2 000 000 XOF.
     - *Fan-In Mule* : comptes collecteurs recevant de multiples transferts rapides.
     - *Rapid Drain / Pass-Through* : vidage quasi-intégral immédiat vers l'extérieur.
     - *Circular Wash* : circuits fermés de transferts dissimulant l'origine des fonds.
   - Combine un modèle baseline non supervisé (**Isolation Forest**) et un modèle de Deep Learning de graphe (**PyTorch Graph Autoencoder**).

2. **KPAYOTRACE (Moteur d'Intelligence Documentaire) :**
   - Importe les justificatifs de paiement (PNG, JPG, PDF).
   - Utilise une chaîne OCR multi-niveaux (PaddleOCR si présent, avec fallback sur analyseur documentaire haute fidélité).
   - Extrait les entités financières clés : montants, devises (XOF), dates/heures, références de transaction, expéditeurs et destinataires.
   - Rapproche les entités extraites avec les données réelles du grand livre bancaire.
   - Qualifie chaque champ :
     - `VERIFIED` : conformité exacte avec la transaction.
     - `MATCHED` : concordance dans les marges de tolérance acceptées.
     - `DIVERGENT` : discordance avérée (ex: montant altéré sur le reçu, destinataire usurpé).
     - `ABSENT` : champ non présent sur le document.
     - `NOT_VERIFIABLE` : référence inexistante dans le grand livre.

3. **CORRELATION ENGINE (Moteur de Fusion Centrale) :**
   - Fusionne les signaux relationnels et documentaires selon la formule paramétrable :
     $$\text{risk\_score} = 0.55 \cdot \text{graph\_score} + 0.45 \cdot \text{evidence\_score}$$
   - Si aucun justificatif n'est fourni, s'appuie sur le score de graphe sans inventer de données.
   - Détermine le niveau de risque (`LOW`, `MEDIUM`, `HIGH`, `CRITICAL`).
   - Produit des conclusions explicables en langage naturel.
   - Impose systématiquement `requires_human_review = True` (principe éthique d'aide à la décision humaine).

---

## 2. Diagramme d'Architecture

```mermaid
flowchart TD
    subgraph Frontend["Frontend React + Vite"]
        UI_Dash[Dashboard]
        UI_Inv[Gestion Investigations]
        UI_Graph[TrustGraph Explorer Cytoscape.js]
        UI_OCR[KpayoTrace OCR Viewer]
        UI_Res[Résultats & Chronologie]
        UI_Rep[Générateur Rapport PDF]
    end

    subgraph Backend["Backend FastAPI"]
        API[API Endpoints Router]
        DB[(Base SQLite / PostgreSQL)]
        
        subgraph TrustGraph["Moteur Relationnel TrustGraph"]
            GB[GraphBuilder NetworkX]
            FP[FeatureProcessor StandardScaler]
            IF[Isolation Forest Baseline]
            GAE[PyTorch Graph Autoencoder GNN]
            TGA[TrustGraph Analyzer]
        end
        
        subgraph KpayoTrace["Moteur Documentaire KpayoTrace"]
            OCR[OCR Engine Multi-backend]
            EXT[Receipt Entity Extractor]
            MAT[Evidence Matcher]
            KPA[KpayoTrace Analyzer]
        end
        
        subgraph CentralEngine["Correlation Engine"]
            CE[Fusion Pondérée & Explications]
        end
        
        REP[ReportLab PDF Engine]
    end

    UI_Inv -->|CSV Transactions| API
    UI_OCR -->|Images / PDF Reçus| API
    API --> DB
    API --> TGA
    API --> KPA
    TGA --> CE
    KPA --> CE
    CE --> API
    API --> REP
    REP --> UI_Rep
    API --> UI_Dash
    API --> UI_Graph
    API --> UI_Res
```

---

## 3. Schéma Relationnel de la Base de Données

Les entités sont définies via SQLAlchemy avec identifiants UUID et types précis :

- **`users`** : Analystes de conformité et enquêteurs.
- **`investigations`** : Dossiers d'investigation (titre, score de risque, statut).
- **`accounts`** : Comptes Mobile Money avec opérateur, pays et score de risque.
- **`transactions`** : Flux transactionnels (montants numériques en XOF, horodatages, canaux USSD/App/API).
- **`evidences`** : Justificatifs importés, texte brut OCR, données JSON extraites, statut de correspondance.
- **`transaction_evidences`** : Liens n-n entre justificatifs et transactions.
- **`anomalies`** : Registre d'alertes avec explication technique, sévérité et cible.
- **`model_runs`** : Traçabilité des exécutions IA (temps d'entraînement, temps d'inférence, matériel CPU/CUDA).
- **`reports`** : Rapports PDF officiels générés.
- **`audit_logs`** : Journal d'audit et traçabilité réglementaire.

---

## 4. Détection Matérielle & Utilisation GPU

Le module `backend/app/core/gpu.py` interroge dynamiquement l'environnement sans jamais simuler d'accélération :
- Si un GPU NVIDIA compatible CUDA est détecté, les tenseurs du `GraphAutoencoderPyTorch` sont alloués sur `cuda:0`.
- En l'absence de GPU NVIDIA (cas de la machine actuelle dotée d'une carte graphique Intel Iris Xe), le backend s'exécute en mode CPU natif optimisé via PyTorch CPU.
- L'endpoint `/api/system/gpu` informe en temps réel le frontend et les auditeurs du matériel réellement mobilisé.
