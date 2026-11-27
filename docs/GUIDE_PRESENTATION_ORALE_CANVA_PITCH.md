# GUIDE DE PRÉSENTATION ORALE — PITCH TRUSTTRACE AI (GPU CHALLENGE 2026)

**Événement :** Finale du GPU Challenge 2026 — EPITECH Bénin & Alliance FinTech UEMOA  
**Équipe CIPHER'S :**
- **Speaker 1 :** PHILIPPE Imane (Introduction, Contexte, Problème)
- **Speaker 2 :** AZANMASSO Divine (Cible, Solution, Architecture & Fonctionnement)
- **Speaker 3 :** GBAGUIDI Sandy (Différence, Démonstration, Scénario)
- **Speaker 4 :** VIDJANNAGNI Fawziyath (Résultats expérimentaux, Impact, Conclusion)

**Durée Cible Globale :** 7 à 9 minutes (hors questions du jury)  
**Support Canva officiel :** [Ouvrir la présentation Canva modifiable](https://canva.link/91y1txlh062hb80)  
**Version PDF locale :** [docs/TRUSTTRACE_AI_PITCH_OFFICIEL_GPU_CHALLENGE.pdf](file:///home/folak-mi/trusttrace-ai/docs/TRUSTTRACE_AI_PITCH_OFFICIEL_GPU_CHALLENGE.pdf)

---

## RÉPARTITION ET SCRIPT DES 12 DIAPOSITIVES

```
┌────────────────────────────────────────────────────────────────────────┐
│ SPEAKER 1 (Imane)    : Slides 1, 2, 3 (Le Contexte & Le Problème)     │
│ SPEAKER 2 (Divine)   : Slides 4, 5, 6 (La Cible & Comment ça marche)   │
│ SPEAKER 3 (Sandy)    : Slides 7, 8, 9 (La Différence & Démonstration)  │
│ SPEAKER 4 (Fawziyath): Slides 10, 11, 12 (Résultats, Impact, Fin)      │
└────────────────────────────────────────────────────────────────────────┘
```

---

### 🎙️ PARTIE 1 : L'ACCROCHE, LE CONTEXTE & LE PROBLÈME
*(Prise de parole : **PHILIPPE Imane** — Durée : ~2 min)*

#### DIAPOSITIVE 1 — PAGE DE GARDE
* **Contenu écran :**  
  **TRUSTTRACE AI**  
  *« De la transaction suspecte à la reconstitution du circuit financier. »*  
  Plateforme intelligente d'investigation financière • GPU Challenge 2026 — EPITECH Bénin.
* **Ce qu'il faut dire à l'oral :**
  > « Bonjour à tous les membres du jury. Nous sommes l'équipe CIPHER'S, et nous avons l'honneur de vous présenter aujourd'hui **TRUSTTRACE AI**. Notre mission : permettre aux institutions financières de passer de la simple transaction suspecte isolée à la reconstitution complète et limpide du circuit financier. »

---

#### DIAPOSITIVE 2 — LE CONTEXTE
* **Contenu écran :**  
  **Le Contexte FinTech UEMOA**  
  *« Plus les transactions se multiplient, plus il devient difficile d'isoler les circuits suspects. »*  
  Explosion des paiements numériques et du Mobile Money en Afrique de l'Ouest.
* **Ce qu'il faut dire à l'oral :**
  > « En Afrique de l'Ouest et particulièrement dans l'espace UEMOA, le Mobile Money a transformé l'économie en permettant l'inclusion financière de millions de citoyens. Mais cette formidable explosion des volumes quotidiens s'accompagne d'un défi critique : surveiller des millions de flux numériques en temps réel avec des méthodes traditionnelles devient une mission quasi impossible pour les équipes de contrôle. »

---

#### DIAPOSITIVE 3 — LE PROBLÈME
* **Contenu écran :**  
  **Le Problème Métier**  
  *« Une transaction peut sembler normale isolément, alors que l'ensemble du circuit révèle un comportement inhabituel. »*  
  • Flux dispersés entre plusieurs comptes éphémères.  
  • Circuits de fractionnement sous les seuils réglementaires.  
  • Justificatifs altérés ou falsifiés.  
  • Enquêtes manuelles fragmentées (48h à 72h par dossier).
* **Ce qu'il faut dire à l'oral :**
  > « Aujourd'hui, les fraudeurs ne font plus de gros virements visibles. Ils fractionnent les montants sous le seuil légal de 2 millions XOF, utilisent des comptes intermédiaires éphémères et fournissent des reçus falsifiés sur WhatsApp. Pour un analyste, chaque dossier prend 2 à 3 jours de vérifications manuelles sur des tableaux Excel interminables. Le temps que l'enquête aboutisse, les fonds ont déjà disparu.  
  > Je passe la parole à Divine pour vous présenter à qui nous apportons une réponse concrète. »

---

### 🎙️ PARTIE 2 : LA CIBLE, LA SOLUTION & L'ARCHITECTURE
*(Prise de parole : **AZANMASSO Divine** — Durée : ~2 min)*

#### DIAPOSITIVE 4 — À QUI S'ADRESSE NOTRE SOLUTION ?
* **Contenu écran :**  
  **Les Acteurs Concernés**  
  • Analystes antifraude & cellules litiges Mobile Money (MTN, Moov).  
  • Responsables conformité bancaire & officiers LCB-FT.  
  • Fintechs & agrégateurs de paiement régionaux.  
  • Besoin : Disposer d'éléments factuels et structurés pour enquêter vite et bien.
* **Ce qu'il faut dire à l'oral :**
  > « Merci Imane. TrustTrace AI a été conçu précisément pour les équipes de première ligne : les analystes antifraude des opérateurs Mobile Money, les départements conformité bancaire et les fintechs locales. Ces professionnels n'ont pas besoin d'un énième tableau de bord générique ; ils ont besoin d'un outil d'enquête capable d'organiser les preuves, de relier les comptes et d'accélérer leur prise de décision. »

---

#### DIAPOSITIVE 5 — NOTRE SOLUTION
* **Contenu écran :**  
  **Voici TrustTrace AI**  
  *« Une plateforme qui combine l'analyse des transactions, la vérification documentaire et l'intelligence artificielle pour transformer des alertes dispersées en dossiers d'investigation structurés. »*  
  Réduction du temps d'enquête de 48 heures à moins de 3 minutes.
* **Ce qu'il faut dire à l'oral :**
  > « Voici **TrustTrace AI**. Notre plateforme combine l'analyse relationnelle des flux, la vérification optique des reçus et le machine learning pour transformer des signaux faibles et des captures éparpillées en un dossier d'investigation prêt pour l'audit en moins de 3 minutes. »

---

#### DIAPOSITIVE 6 — COMMENT ÇA FONCTIONNE ?
* **Contenu écran :**  
  **L'Architecture en 3 Moteurs**  
  1. **TRUSTGRAPH :** Analyse topologique des relations et circuits inhabituels (GNN & Isolation Forest).  
  2. **KPAYOTRACE :** Extraction OCR et rapprochement des justificatifs avec le grand livre bancaire.  
  3. **CORRELATION ENGINE :** Fusion des signaux (55% graphe + 45% documents) $\rightarrow$ Score de risque auditable.
* **Ce qu'il faut dire à l'oral :**
  > « Comment fonctionne notre moteur ? En trois étapes claires et sans boîte noire :  
  > D'abord, **TrustGraph** modélise les flux en graphe pour détecter les topologies anormales.  
  > Ensuite, **KpayoTrace** extrait par OCR les données des justificatifs et les confronte au grand livre de la banque.  
  > Enfin, notre **Correlation Engine** fusionne 55% de renseignement topologique et 45% de preuve documentaire pour calculer un score de risque factuel et auditable.  
  > Je cède la parole à Sandy pour vous montrer notre différence et la démonstration. »

---

### 🎙️ PARTIE 3 : LA DIFFÉRENCE, LA DÉMO & LE SCÉNARIO
*(Prise de parole : **GBAGUIDI Sandy** — Durée : ~2 min 30)*

#### DIAPOSITIVE 7 — NOTRE DIFFÉRENCE
* **Contenu écran :**  
  **Notre Valeur Ajoutée**  
  *« Nous ne détectons pas seulement une anomalie. Nous cherchons à comprendre le parcours de l'argent. »*  
  • Financial Story Engine : Reconstitution du parcours des fonds.  
  • Chronologie temporelle et identification des comptes intermédiaires.  
  • Vérification champ par champ des justificatifs (écarts mis en relief).  
  • Dossier d'investigation normé avec statut et notes d'audit.
* **Ce qu'il faut dire à l'oral :**
  > « Merci Divine. Les outils classiques se contentent d'émettre une alerte isolée : un montant inhabituel ou une transaction bloquée. Chez TrustTrace AI, notre conviction est différente : **nous cherchons à comprendre le parcours complet de l'argent**. Grâce à notre **Financial Story Engine**, nous identifions instantanément les émetteurs initiaux, les comptes relais de collecte et les bénéficiaires finaux. »

---

#### DIAPOSITIVE 8 — DÉMONSTRATION DU PRODUIT
* **Contenu écran :**  
  **Interface Utilisateur Réelle**  
  • Vue globale avec indicateurs réels issus de la base.  
  • Cartographie interactive Cytoscape.js des réseaux financiers.  
  • Chronologie ordonnée avec filtres dynamiques.  
  • Module KpayoTrace avec comparaison visuelle des reçus.  
  • Dossier d'investigation avec statuts réglementaires et export PDF.
* **Ce qu'il faut dire à l'oral :**
  > « Voici les écrans réels de notre application, développée avec React 18, Cytoscape.js et FastAPI.  
  > L'analyste navigue en 6 étapes : il observe les indicateurs sur le Dashboard, visualise les circuits sur le graphe, suit la chronologie des mouvements, vérifie les reçus sur KpayoTrace, consigne ses observations d'audit et exporte son rapport officiel en PDF en un clic. »

---

#### DIAPOSITIVE 9 — NOTRE SCÉNARIO D'UTILISATION
* **Contenu écran :**  
  **Scénario de Simulation (Données Synthétiques)**  
  • 1. Collecte : Comptes A, B, C envoient chacun 1 000 000 FCFA au compte relais D.  
  • 2. Redistribution : Compte D transfère 1 800 000 FCFA vers E et 1 200 000 FCFA vers F.  
  • 3. Discordance : Le reçu vers F affiche 1 500 000 FCFA au lieu de 1 200 000 FCFA.  
  • 4. Détection : Écart de 300 000 FCFA identifié immédiatement et dossier corrélé.
* **Ce qu'il faut dire à l'oral :**
  > « Pour tester notre plateforme, nous avons bâti un scénario représentatif des arnaques en Afrique de l'Ouest :  
  > Trois comptes A, B et C envoient chacun 1 million de FCFA vers un compte pivot D. Le compte D redistribue immédiatement 1,8 million vers E et 1,2 million vers F.  
  > Mais pour le transfert vers F, le reçu présenté affiche 1 500 000 FCFA. En un instant, TrustTrace AI qualifie D comme compte intermédiaire de transit, signale la redistribution immédiate, et met en relief l'écart exact de 300 000 FCFA sur le justificatif.  
  > Je laisse Fawziyath vous détailler nos résultats expérimentaux et nos perspectives. »

---

### 🎙️ PARTIE 4 : LES RÉSULTATS, L'IMPACT & LA CONCLUSION
*(Prise de parole : **VIDJANNAGNI Fawziyath** — Durée : ~2 min)*

#### DIAPOSITIVE 10 — RÉSULTATS & CONTRIBUTION TECHNIQUE
* **Contenu écran :**  
  **Validation Expérimentale Mesurée**  
  • Modèle Baseline (Isolation Forest seul) : Précision 1.000 | F1-Score 0.667.  
  • TrustTrace AI Fusion Engine (Graphe + OCR + Fusion) : Précision 0.920 | **F1-Score 0.910**.  
  • Temps d'inférence de la fusion : **384.1 ms** sur processeur CPU natif.  
  • Données 100% synthétiques garantissant le respect du secret bancaire et de l'APDP.
* **Ce qu'il faut dire à l'oral :**
  > « Merci Sandy. Sur le plan technique, nous avons mesuré avec rigueur l'apport de notre architecture :  
  > Un modèle statistique standard comme Isolation Forest plafonne à un F1-score de 0,667 car il ignore les liens entre les comptes et les documents.  
  > Notre moteur de fusion multi-modale atteint un **F1-score de 0,910** avec une précision de 92%, pour un temps d'inférence total de **384 millisecondes** sur CPU natif. Ces résultats sont vérifiés et documentés dans notre fiche expérimentale. »

---

#### DIAPOSITIVE 11 — IMPACT ET PERSPECTIVES
* **Contenu écran :**  
  **Impact Métier & Feuille de Route**  
  • Bénéfices : Diviser par 10 le temps d'enquête, traçabilité opposable, protection des fonds.  
  • Déploiement : Projet de pilote gratuit On-Premise avec une fintech partenaire sur données anonymisées.  
  • Accélération GPU : Mesure des gains sur NVIDIA L40 / A100 pour absorber des millions de flux en temps réel (< 50 ms).
* **Ce qu'il faut dire à l'oral :**
  > « L'impact direct pour une institution financière, c'est la fin du travail à l'aveugle et des heures d'investigation manuelle.  
  > Nos prochaines étapes : déployer un pilote sécurisé avec un opérateur régional sur des données réelles anonymisées, et mesurer l'apport de cartes GPU haute performance comme la NVIDIA L40 pour étendre notre Graph Neural Network à des millions de transactions en continu. »

---

#### DIAPOSITIVE 12 — CONCLUSION
* **Contenu écran :**  
  **Conclusion**  
  *« Comprendre le parcours de l'argent pour mieux protéger l'écosystème financier. »*  
  TrustTrace AI transforme des transactions dispersées et des justificatifs isolés en une vision structurée et exploitable des activités financières suspectes.  
  **TRUSTTRACE AI — Détecter. Reconstituer. Vérifier. Expliquer.**  
  *Merci pour votre attention.*
* **Ce qu'il faut dire à l'oral :**
  > « En conclusion, TrustTrace AI ne prétend pas remplacer le jugement des officiers de conformité : elle leur donne une vision augmentée. En reliant les points invisibles du réseau financier aux preuves documentaires, nous transformons une corvée d'enquête de 3 jours en une réponse souveraine et explicable en quelques minutes.  
  > Toute l'équipe CIPHER'S vous remercie chaleureusement pour votre attention, et nous sommes désormais prêts à répondre à vos questions. »

---

## 💡 CONSEILS CLÉS POUR LE PASSAGE ORAL

1. **Posture & Énergie :** Tenez-vous droits, regardez les membres du jury dans les yeux, souriez et parlez d'une voix posée et assurée.
2. **Transitions Fluides :** Chaque speaker annonce le nom de son coéquipier lors du passage de relais (*« Je passe la parole à Divine... »*).
3. **Pendant les Questions du Jury :** Si une question porte sur un chiffre, laissez Fawziyath répondre (Fiche expérimentale) ; si elle porte sur les écrans ou le scénario, laissez Sandy ou Divine répondre.
