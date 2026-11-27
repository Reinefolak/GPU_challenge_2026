# Parcours Utilisateur (User Journey) — FLUXORA AI

## Plateforme d'Intelligence Financière Assistée par IA
**Événement :** GPU Challenge 2026 — EPITECH Bénin, UDU Technologies & Alliance FinTech UEMOA  
**Équipe CIPHER'S** : PHILIPPE Imane, AZANMASSO Divine, GBAGUIDI Sandy, VIDJANNAGNI Fawziyath  
**Cible :** Analystes de conformité LBC/FT, auditeurs financiers, équipes antifraude Mobile Money & banques, régulateurs (CENTIF / BCEAO) et jury du concours.

---

## 1. Vue d'Ensemble du Flux d'Investigation

Le parcours utilisateur est structuré en **6 modules métier continus** reflétant la démarche d'un officier de conformité bancaire :

```mermaid
flowchart TD
    A["🔐 Étape 0 : Connexion & Profil Analyste"] --> B["📊 Module 1 : Vue Globale & Tableau de Bord"]
    B --> C["⏱️ Module 2 : Surveillance & Chronologie des Flux"]
    C --> D["🕸️ Module 3 : Réseaux Financiers (Financial Story Engine)"]
    D --> E["📄 Module 4 : Vérification Documentaire (KpayoTrace OCR)"]
    E --> F["📁 Module 5 : Dossiers d'Investigation & Conclusions"]
    F --> G["📑 Module 6 : Rapports d'Audit Officiels PDF"]
```

---

## 2. Personas Utilisateurs

| Persona | Rôle Principal | Objectif dans FLUXORA AI |
| :--- | :--- | :--- |
| **Analyste Antifraude / LBC-FT** | Détection d'escroqueries et blanchiment Mobile Money | Reconstituer les circuits de fonds, identifier les comptes relais/collecteurs et rapprocher les reçus douteux. |
| **Officier de Conformité / Superviseur** | Validation et transmission réglementaire | Analyser la synthèse multi-modale, acter les conclusions d'enquête et décider de la transmission CENTIF. |
| **Évaluateur / Membre du Jury** | Démonstration et évaluation technique | Tester le scénario 1-clic, observer l'explicabilité de l'IA (Story Engine + KpayoTrace) et vérifier la neutralité éthique. |

---

## 3. Déroulement Pas à Pas du Parcours Utilisateur

### 🔐 Étape 0 : Authentification Sécurisée & Profil Analyste
* **Point d'entrée :** Page d'accès de la plateforme (`Auth.jsx`).
* **Actions de l'analyste :**
  1. Inscription avec Nom, Prénom, Email professionnel, Organisation (ex: *MTN MoMo, Moov, Banque Atlantique, CENTIF*) et Rôle.
  2. Ou connexion instantanée via le bouton **« Démo 1-Clic Jury »** connectant le compte `reine.analyst@fluxora.ai`.
* **Résultat :** Badge d'analyste affiché dans la barre de navigation, session sécurisée et accès complet au tableau de bord.

---

### 📊 Module 1 : Vue Globale & Tableau de Bord (`Dashboard.jsx`)
* **Objectif :** Obtenir une vision panoramique instantanée de la santé des flux et lancer les investigations.
* **Ce que voit l'analyste :**
  - **5 Indicateurs Réels en Direct :**
    - *Transactions Analysées* et volume financier total en XOF.
    - *Alertes Actives* (signaux statistiques et relationnels).
    - *Circuits à Examiner* (comptes identifiés comme intermédiaires ou pivots de transit).
    - *Incohérences Pièces* (justificatifs discordants ou dupliqués).
    - *Dossiers Totaux* et état d'avancement.
  - **Bouton d'Action Clé :** **« Charger Scénario Démonstration (1-Clic) »** qui injecte immédiatement le circuit de test synthétique (3 émetteurs vers un relais D, redistribution vers E et F, et reçu avec écart de 300 000 FCFA).
  - **Registre des Derniers Dossiers :** Accès direct aux affaires en cours avec leur statut et niveau de criticité.

---

### ⏱️ Module 2 : Surveillance, Chronologie & Gel Conservatoire des Fonds (`Surveillance.jsx`)
* **Objectif :** Reconstituer l'ordre séquentiel et temporel précis des mouvements de fonds et **intercepter les capitaux suspects en temps réel**.
* **Ce que fait l'analyste :**
  - Consultation de la frise temporelle numérotée dans l'ordre d'exécution réel.
  - Lecture immédiate du cheminement : `Émetteur` $\rightarrow$ `Montant XOF` $\rightarrow$ `Bénéficiaire`.
  - Visualisation de l'état de vérification :
    - 🟢 **`ENREGISTRÉE`** : Transaction standard conforme.
    - 🟡 **`SIGNAL DÉTECTÉ`** : Transaction impliquée dans un fractionnement (*smurfing*) ou une anomalie statistique.
    - 🔴 **`FONDS GELÉS / BLOCKED`** : Transaction dont les capitaux sont retenus à titre conservatoire.
  - **Filtres interactifs en direct :** Recherche par numéro de compte (ex: `ACC-BJ-D04`) et sélection d'un intervalle de dates (*Du ... Au ...*).
  - **Action Opérationnelle Immédiate (Gel Conservatoire des Fonds) :**
    - En face de chaque transaction suspecte, l'analyste dispose d'un bouton d'action 🔒 **« Bloquer Fonds »**.
    - Une modale s'ouvre pour inviter l'analyste à renseigner le motif réglementaire obligatoire (ex: *« Discordance documentaire de 300 000 FCFA constatée »*).
    - Dès confirmation, les fonds sont gelés dans le système : le montant s'affiche barré en rouge, le statut bascule à `BLOCKED` et une entrée cryptographique inaltérable est enregistrée dans le journal d'audit (`audit_logs`).
    - L'analyste peut également lever le gel (🔓 **« Débloquer »**) à l'issue des vérifications contradictoires.

---

### 🕸️ Module 3 : Réseaux Financiers — Financial Story Engine (`TrustGraphExplorer.jsx`)
* **Objectif :** Raconter l'histoire financière des fonds et isoler les comptes pivots.
* **Ce que fait l'analyste :**
  - Navigation sur la cartographie interactive Cytoscape.js (zoom, glisser, recentrage, choix de disposition : *Force-Directed, Circulaire, Hiérarchique*).
  - Clic sur n'importe quel nœud (compte) ou recherche directe par identifiant.
* **Révélations du Financial Story Engine (Panneau Latéral Droit) :**
  - **Rôle Factuel Assigné :**
    - *Émetteur Initial* (source des flux, aucun versement amont).
    - *Compte Intermédiaire (Relais / Pivot)* (reçoit puis redistribue les fonds).
    - *Bénéficiaire Final* (destination finale des retraits).
  - **Métriques de Transit :** Total reçu (In-flow), Total envoyé (Out-flow), solde net et ratio de redistribution immédiate (*pass-through ratio*).
  - **Traçabilité Amont & Aval :** Liste détaillée des transferts entrants (d'où vient l'argent) et des transferts sortants (vers qui l'argent est parti).
  - **Signaux Associés :** Rappel des alertes topologiques (GNN / Isolation Forest) sans jamais prétendre à une preuve de culpabilité.

---

### 📄 Module 4 : Vérification Documentaire (`KpayoTrace.jsx`)
* **Objectif :** Rapprocher les pièces justificatives fournies par les clients avec la réalité comptable du système.
* **Ce que fait l'analyste :**
  - Visualisation de l'image du reçu de paiement (PNG, JPEG, capture d'écran Mobile Money).
  - Sélection en 1-clic d'un spécimen de test ou téléversement d'une pièce personnalisée.
* **Analyse de Réconciliation Champ par Champ :**
  - **Tableau Comparatif :**
    - *Référence de Transaction* : mentionnée sur reçu vs enregistrée dans le grand livre.
    - *Montant* : montant affiché vs montant réellement débité.
    - *Horodatage & Comptes émetteur/récepteur*.
  - **Mise en Relief des Discordances :**
    - Dans le scénario de démonstration, l'IA isole l'écart de **300 000 FCFA** (Reçu: 1 500 000 FCFA vs Débit réel: 1 200 000 FCFA).
    - Détection des tentatives de réutilisation frauduleuse d'un même reçu pour plusieurs réclamations (**`JUSTIFICATIF DUPLIQUÉ`**).
  - **Clause Déontologique :** Rappel explicite qu'un écart ne constitue pas en soi une falsification avérée sans échange contradictoire avec l'émetteur.

---

### 📁 Module 5 : Dossiers d'Investigation & Décision d'Audit (`Investigations.jsx`)
* **Objectif :** Conduire l'enquête, formaliser les conclusions et gérer le cycle de vie de l'affaire.
* **Ce que fait l'analyste :**
  - Consultation de la fiche d'investigation : identifiant unique, description du litige, score de risque multi-modal (fusion 55% Graphe + 45% Pièces).
  - **Gestion du Statut Réglementaire :**
    - 🟦 **À examiner** (`A_EXAMINER`) : Dossier nouvellement créé ou alerté.
    - 🟧 **En cours d'analyse** (`EN_COURS`) : Enquête et vérifications contradictoires en cours.
    - ⬛ **Clôturé** (`CLOTURE`) : Litige régularisé ou classé sans suite.
    - 🟥 **Transmis pour examen complémentaire** (`TRANSMIS_EXAMEN`) : Transmission légale aux autorités (direction conformité, CENTIF).
  - **Conclusions & Commentaires d'Audit (`analyst_notes`) :** Espace où l'analyste rédige ses observations factuelles et justifie sa décision. Les notes sont persistées en base SQLite.

---

### 📑 Module 6 : Rapports d'Audit Officiels PDF (`Reports.jsx` & `/api/investigations/{id}/report`)
* **Objectif :** Produire une pièce probante officielle et auditable prête pour la direction ou le régulateur.
* **Ce qu'obtient l'analyste en 1-clic :**
  - Téléchargement instantané d'un rapport PDF au format normé A4 généré par ReportLab.
  - **Contenu du document officiel :**
    - En-tête réglementaire FLUXORA AI aux normes UEMOA.
    - ID du dossier, date d'édition et statut réglementaire actualisé.
    - Score global de risque et niveau d'alerte avec encart de synthèse.
    - **Note d'audit de l'analyste** intégralement reprise.
    - Synthèse chiffrée des moteurs TrustGraph (réseau) et KpayoTrace (reçus).
    - Registre des anomalies constatées avec sévérité et explications techniques.
    - **Avertissement légal et déontologique obligatoire** rappelant la primauté de la décision humaine sur l'outil algorithmique.

---

## 4. Synthèse de la Démarche pour le Jury

```
┌────────────────────────────────────────────────────────────────────────┐
│                   LES 5 PILIERS DE FLUXORA AI                          │
├────────────────────────────────┬───────────────────────────────────────┤
│ 1. Multi-Modalité Conjointe    │ Fusionne l'analyse topologique des    │
│                                │ réseaux (GNN) et l'audit OCR des      │
│                                │ reçus (KpayoTrace).                   │
├────────────────────────────────┼───────────────────────────────────────┤
│ 2. Financial Story Engine      │ Reconstitue le circuit des fonds :    │
│                                │ émetteurs, intermédiaires,            │
│                                │ bénéficiaires finaux.                 │
├────────────────────────────────┼───────────────────────────────────────┤
│ 3. Interception Préventive     │ Gel conservatoire des fonds en direct │
│                                │ pour bloquer la fuite des capitaux    │
│                                │ dès la détection de la fraude.        │
├────────────────────────────────┼───────────────────────────────────────┤
│ 4. Éthique & Explicabilité     │ Aide à la décision sans jamais        │
│                                │ déclarer de culpabilité automatique.  │
├────────────────────────────────┼───────────────────────────────────────┤
│ 5. Souveraineté Régionale      │ Calibré pour les règles de l'UEMOA,   │
│                                │ le Mobile Money et le seuil CENTIF.   │
└────────────────────────────────┴───────────────────────────────────────┘
```
