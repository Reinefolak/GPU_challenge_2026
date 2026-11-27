# FLUXORA AI — FINANCIAL INVESTIGATION PLATFORM

**GPU Challenge 2026** • EPITECH Bénin & Alliance FinTech UEMOA  
**Équipe CIPHER'S** : PHILIPPE Imane, AZANMASSO Divine, GBAGUIDI Sandy, VIDJANNAGNI Fawziyath

---

## 1. Vue d'Ensemble & Mission

**FLUXORA AI** est une plateforme d'investigation financière assistée par intelligence artificielle conçue spécifiquement pour les analystes antifraude, les officiers de conformité (LBC/FT) et les cellules de gestion des litiges des opérateurs Mobile Money (MTN MoMo, Moov Money) et des banques de la zone UEMOA.

La plateforme rompt l'isolement entre les flux transactionnels bruts et les pièces justificatives en intégrant quatre moteurs complémentaires :
1. **Financial Story Engine & TrustGraph** : Reconstitution dynamique du cheminement des fonds, identification automatique des rôles de comptes (émetteurs, intermédiaires, bénéficiaires) et détection topologique (GNN PyTorch & Isolation Forest).
2. **Surveillance & Chronologie Financière** : Reconstitution séquentielle et temporelle des mouvements de fonds avec filtres par compte et date.
3. **KpayoTrace** : Intelligence documentaire OCR analysant les justificatifs de paiement et effectuant un rapprochement champ par champ avec le grand livre bancaire.
4. **Correlation Engine** : Fusion multi-modale transparente ($55\%$ topologique + $45\%$ documentaire) calculant un score de risque auditable et opposable.

> **Principe Déontologique Clé :** FLUXORA AI n'accuse jamais algorithmiquement une personne de fraude ou de culpabilité. Tout signal constitue un indicateur objectif d'aide à la décision exigeant une vérification humaine (`requires_human_review = True`).

---

## 2. Navigation et Fonctionnalités Développées

L'interface utilisateur a été conçue pour offrir un flux de travail continu en 6 modules :

1. **1. Vue globale (`Dashboard.jsx`)** :
   - Tableau de bord en temps réel alimenté par l'endpoint `/api/overview`.
   - Indicateurs réels : nombre de transactions analysées, volume total (XOF), nombre d'alertes actives, circuits à examiner (comptes pivots/relais), incohérences documentaires et liste des derniers dossiers.
   - Bouton de chargement en 1-clic du **Scénario de Démonstration Officiel**.

2. **2. Surveillance & Chronologie (`Surveillance.jsx`)** :
   - Affichage ordonné dans le temps de toutes les opérations du dossier actif (`/api/investigations/{id}/chronology`).
   - Visualisation séquentielle : séquence numérique, horodatage, compte source $\rightarrow$ compte destination, montant et état de vérification (`ENREGISTRÉE` ou `SIGNAL DÉTECTÉ`).
   - Filtre instantané par compte et par période temporelle.

3. **3. Réseaux financiers — Financial Story Engine (`TrustGraphExplorer.jsx`)** :
   - Cartographie interactive Cytoscape.js des comptes et des transferts.
   - Sélection interactive d'un compte avec panneau latéral d'histoire financière :
     - Rôle déterminé de manière factuelle : *Émetteur Initial*, *Compte Intermédiaire (Relais / Pivot)* ou *Bénéficiaire Final*.
     - Métriques de transit : total reçu, total envoyé, solde net et ratio de redistribution immédiate (*pass-through ratio*).
     - Liste détaillée des flux amont (provenance) et des flux aval (destination).
     - Signaux et anomalies associés au circuit.

4. **4. Vérification documentaire (`KpayoTrace.jsx`)** :
   - Prévisualisation de l'image du justificatif (photo, capture d'écran).
   - Tableau comparatif champ par champ :
     - Référence mentionnée vs enregistrée.
     - Montant mentionné vs montant débité dans le système.
     - Horodatage et comptes émetteur/bénéficiaire.
   - Mise en évidence visuelle des écarts numériques (ex. écart de 300 000 XOF).
   - Détection des justificatifs dupliqués réutilisés frauduleusement.
   - Respect du principe de prudence : une discordance n'est jamais qualifiée de falsification certaine sans examen contradictoire.

5. **5. Investigations & Dossiers (`Investigations.jsx`)** :
   - Gestion du cycle de vie complet de chaque affaire :
     - *À examiner* (`A_EXAMINER`)
     - *En cours d'analyse* (`EN_COURS`)
     - *Clôturé* (`CLOTURE`)
     - *Transmis pour examen complémentaire* (`TRANSMIS_EXAMEN`)
   - Espace de saisie et de sauvegarde des conclusions et commentaires de l'analyste (`analyst_notes`).
   - Liens directs vers le graphe, la chronologie et les pièces justificatives.

6. **6. Rapports d'audit (`Reports.jsx`)** :
   - Téléchargement du rapport officiel d'investigation en PDF généré à la volée avec ReportLab (`/api/investigations/{id}/report`).
   - Intègre les métadonnées, le score de risque global, les conclusions de l'analyste, la synthèse des moteurs, les divergences documentaires et l'avertissement légal.

---

## 3. Scénario de Démonstration Officiel

L'application intègre un scénario synthétique complet reproductible en 1-clic depuis le Dashboard :
* **Compte A (`ACC-SN-A01`)** envoie **1 000 000 FCFA** au Compte D.
* **Compte B (`ACC-SN-B02`)** envoie **1 000 000 FCFA** au Compte D.
* **Compte C (`ACC-SN-C03`)** envoie **1 000 000 FCFA** au Compte D.
* **Compte D (`ACC-BJ-D04`)** reçoit 3 000 000 FCFA et redistribue immédiatement :
  - **1 800 000 FCFA** vers le Compte E (`ACC-BJ-E05`).
  - **1 200 000 FCFA** vers le Compte F (`ACC-BJ-F06`).
* **Justificatif associé au transfert vers F (`recu_demo_ecart_300k.png`)** :
  - Affiche **1 500 000 FCFA** au lieu des **1 200 000 FCFA** réellement enregistrés.
  - L'application calcule et affiche un **écart documentaire de 300 000 FCFA**.

### Étapes de démonstration recommandées devant le jury :
1. Sur **Vue globale**, cliquer sur **« Charger Scénario Démonstration (1-Clic) »**.
2. Sur **Surveillance**, constater l'ordre chronologique des 5 transferts.
3. Sur **Réseaux financiers**, cliquer sur le compte central `ACC-BJ-D04` : constater son rôle de *Compte Intermédiaire (Relais / Pivot)*, son entrée de 3M XOF et sa redistribution de 3M XOF ($100\%$ de transit).
4. Sur **Vérification documentaire**, charger le reçu du scénario : constater la mise en relief de l'écart de 300 000 XOF entre le reçu et l'enregistrement système.
5. Sur **Investigations**, passer le dossier au statut *« En cours d'analyse »*, inscrire une note d'analyste, et télécharger le rapport d'audit PDF.

---

## 4. Architecture Technique & Exécution

### Backend (Python FastAPI)
* **Framework :** FastAPI, SQLAlchemy, SQLite (production PostgreSQL ready).
* **Machine Learning & Graphe :** PyTorch (GNN Autoencoder), Scikit-Learn (Isolation Forest), NetworkX.
* **Traitement Documentaire :** Module KpayoTrace, extracteur d'entités regex/NLP et réconciliateur de grand livre.
* **Génération PDF :** ReportLab.
* **Lancement :**
  ```bash
  source .venv/bin/activate
  uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 --reload
  ```

### Frontend (React 18 + Vite + Tailwind CSS)
* **Framework :** React 18, Vite, Tailwind CSS, Lucide Icons, Cytoscape.js.
* **Lancement :**
  ```bash
  cd frontend
  npm run dev
  ```

### Tests Automatisés
Une suite de 13 tests automatisés couvre l'ensemble des modules (API, GNN, Isolation Forest, Story Engine, KpayoTrace, PDF) :
```bash
PYTHONPATH=. pytest backend/tests/ -v
# Résultat : 13 passed en 3.91s
```

---

## 5. Limites Actuelles & Perspectives

* **Données synthétiques :** Les démonstrations actuelles reposent sur des données 100% synthétiques pour préserver le secret bancaire et se conformer au Code du Numérique du Bénin (APDP). Un déploiement en production nécessite un pilote sur données bancaires réelles autorisées et anonymisées.
* **Matériel de calcul (GPU) :** L'inférence actuelle tourne avec un repli CPU natif transparent (384 ms par dossier). La cible de production prévoit des GPU dédiés (NVIDIA L40 / A100) pour traiter des millions de transactions quotidiennes en flux continu (< 50 ms).
* **Variabilité des formats de reçus :** KpayoTrace prend en charge les formats de reçus électroniques et SMS Mobile Money de l'UEMOA. La prise en charge de tickets manuscrits ou de très faible résolution constitue la prochaine phase de R&D.
