import React, { useState, useEffect } from 'react';
import { 
  Activity, ShieldAlert, AlertTriangle, FileCheck, ArrowUpRight, 
  FolderOpen, GitFork, ScanText, FileText, CheckCircle2, 
  Clock, Sparkles, RefreshCw, Layers, UploadCloud, Download, 
  Zap, FileSpreadsheet, Image as ImageIcon, Play, PlusCircle
} from 'lucide-react';
import { api } from '../services/api';

export default function Dashboard({ investigations, activeInvestigation, onSelectInvestigation, setActivePage, onRefresh }) {
  const [overview, setOverview] = useState(null);
  const [loading, setLoading] = useState(true);
  const [loadingScenario, setLoadingScenario] = useState(false);
  const [loadingRealtimeQuick, setLoadingRealtimeQuick] = useState(false);
  const [feedbackMsg, setFeedbackMsg] = useState('');

  // États pour le banc d'essai / test en direct personnalisé
  const [customFile, setCustomFile] = useState(null);
  const [customEvidence, setCustomEvidence] = useState(null);
  const [customTitle, setCustomTitle] = useState('Investigation Live : ' + new Date().toLocaleTimeString('fr-FR'));
  const [isAnalyzingCustom, setIsAnalyzingCustom] = useState(false);
  const [showTestWorkbench, setShowTestWorkbench] = useState(true);

  const fetchOverview = async () => {
    setLoading(true);
    try {
      const data = await api.getOverview();
      setOverview(data);
    } catch (err) {
      console.error("Erreur overview:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchOverview();
  }, [investigations]);

  // Chargement 1-clic du scénario de démonstration officiel
  const handleLoadDemoScenario = async () => {
    setLoadingScenario(true);
    setFeedbackMsg('');
    try {
      // 1. Créer le dossier d'investigation de démonstration
      const inv = await api.createInvestigation(
        "Démonstration Officielle : Circuit Multi-Comptes & Écart Documentaire",
        "Scénario synthétique UEMOA : 3 émetteurs (A, B, C) vers compte relais D (3M XOF), puis redistribution vers E (1.8M) et F (1.2M). Justificatif vers F altéré affichant 1.5M XOF (écart 300 000 XOF)."
      );

      // 2. Importer les transactions du scénario
      const csvRes = await fetch('/sample_data/demo_scenario/scenario_circuit_transactions.csv');
      if (!csvRes.ok) throw new Error("Fichier CSV du scénario introuvable (HTTP " + csvRes.status + ").");
      const csvText = await csvRes.text();
      if (csvText.trim().startsWith('<')) {
        throw new Error("Le serveur a retourné une page HTML au lieu du fichier CSV. Vérifiez l'emplacement du fichier.");
      }
      const csvBlob = new Blob([csvText], { type: "text/csv" });
      const csvFile = new File([csvBlob], "scenario_circuit_transactions.csv", { type: "text/csv" });
      await api.importTransactions(inv.id, csvFile);

      // 3. Téléverser le justificatif avec l'écart de 300 000 FCFA
      const imgRes = await fetch('/sample_data/demo_scenario/evidence/recu_demo_ecart_300k.png');
      if (imgRes.ok) {
        const imgBlob = await imgRes.blob();
        const imgFile = new File([imgBlob], "recu_demo_ecart_300k.png", { type: "image/png" });
        await api.uploadEvidence(inv.id, imgFile);
      }

      // 4. Lancer l'analyse du Correlation Engine
      await api.analyzeInvestigation(inv.id);

      // Mettre à jour l'application
      await onRefresh();
      onSelectInvestigation(inv);
      setFeedbackMsg("Scénario de démonstration officiel chargé et analysé avec succès !");
      setActivePage('surveillance');
    } catch (err) {
      setFeedbackMsg("Erreur lors du chargement : " + err.message);
    } finally {
      setLoadingScenario(false);
    }
  };

  // 1-Clic : Injection et Test direct du jeu de données temps réel (Cas Réel 7.5M XOF)
  const handleQuickRealtimeTest = async () => {
    setLoadingRealtimeQuick(true);
    setFeedbackMsg('');
    try {
      const inv = await api.createInvestigation(
        "Test Temps Réel : Fraude Transfrontalière UEMOA (7.5M XOF)",
        "Cas test live : Collecte multi-pays (CI, TG, SN) de 7 500 000 XOF vers compte relais ACC-BJ-RELAY-99, redistribution vers Agent Cash-Out et bénéficiaire final, avec bordereau falsifié affichant 5.5M XOF au lieu de 4.5M XOF."
      );

      // Charger le CSV de test temps réel
      const csvRes = await fetch('/sample_data/transactions_test_temps_reel.csv');
      if (!csvRes.ok) throw new Error("Fichier CSV de test temps réel introuvable.");
      const csvText = await csvRes.text();
      const csvBlob = new Blob([csvText], { type: "text/csv" });
      const csvFile = new File([csvBlob], "transactions_test_temps_reel.csv", { type: "text/csv" });
      await api.importTransactions(inv.id, csvFile);

      // Charger le justificatif de test
      const imgRes = await fetch('/sample_data/recu_test_temps_reel.png');
      if (imgRes.ok) {
        const imgBlob = await imgRes.blob();
        const imgFile = new File([imgBlob], "recu_test_temps_reel.png", { type: "image/png" });
        await api.uploadEvidence(inv.id, imgFile);
      }

      // Analyser avec le Correlation Engine
      await api.analyzeInvestigation(inv.id);

      await onRefresh();
      onSelectInvestigation(inv);
      setFeedbackMsg("Dataset de test temps réel injecté et analysé avec succès !");
      setActivePage('surveillance');
    } catch (err) {
      setFeedbackMsg("Erreur injection test temps réel : " + err.message);
    } finally {
      setLoadingRealtimeQuick(false);
    }
  };

  // Upload manuel d'un fichier CSV choisi par l'utilisateur + analyse en direct
  const handleUploadCustomAndAnalyze = async (e) => {
    e.preventDefault();
    if (!customFile) {
      alert("Veuillez sélectionner un fichier CSV de transactions à analyser.");
      return;
    }

    setIsAnalyzingCustom(true);
    setFeedbackMsg('');
    try {
      const title = customTitle.trim() || `Investigation Live : ${customFile.name}`;
      const inv = await api.createInvestigation(
        title,
        `Dossier généré en direct à partir du fichier utilisateur [${customFile.name}] (${(customFile.size / 1024).toFixed(1)} Ko). Analyse IA temps réel effectuée.`
      );

      // 1. Upload CSV transactions
      await api.importTransactions(inv.id, customFile);

      // 2. Upload justificatif optionnel si fourni
      if (customEvidence) {
        await api.uploadEvidence(inv.id, customEvidence);
      }

      // 3. Lancer l'analyse Correlation Engine
      await api.analyzeInvestigation(inv.id);

      await onRefresh();
      onSelectInvestigation(inv);
      setFeedbackMsg(`Fichier ${customFile.name} importé et analysé avec succès !`);
      setCustomFile(null);
      setCustomEvidence(null);
      setActivePage('surveillance');
    } catch (err) {
      setFeedbackMsg("Erreur lors de l'import et analyse : " + err.message);
    } finally {
      setIsAnalyzingCustom(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Top Banner / Actions */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 bg-slate-900 p-5 rounded-xl border border-slate-800 shadow-md">
        <div>
          <div className="flex items-center space-x-2 mb-1">
            <span className="text-xs font-bold text-cyan-400 uppercase tracking-wider">Plateforme d'Investigation Financière</span>
            <span className="h-1.5 w-1.5 rounded-full bg-cyan-400"></span>
            <span className="text-xs text-slate-400">Supervision & Conduite d'Audit</span>
          </div>
          <h1 className="text-xl font-black text-white">Tableau de Bord & Vue d'Ensemble</h1>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <button
            onClick={fetchOverview}
            className="flex items-center space-x-1.5 px-3 py-2 bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-semibold rounded-lg transition-colors border border-slate-700 cursor-pointer"
          >
            <RefreshCw className="h-3.5 w-3.5" />
            <span>Actualiser</span>
          </button>
          
          <button
            onClick={handleQuickRealtimeTest}
            disabled={loadingRealtimeQuick}
            className="flex items-center space-x-2 px-3.5 py-2 bg-gradient-to-r from-emerald-600 to-teal-600 hover:from-emerald-500 hover:to-teal-500 text-white text-xs font-bold rounded-lg shadow-lg shadow-emerald-600/25 transition-all cursor-pointer disabled:opacity-50"
            title="Injecte et analyse immédiatement le dataset de test réel transfrontalier de 7.5M XOF"
          >
            <Zap className="h-4 w-4 text-emerald-200" />
            <span>{loadingRealtimeQuick ? 'Injection & Analyse...' : '⚡ Cas Test Live (7.5M XOF)'}</span>
          </button>

          <button
            onClick={handleLoadDemoScenario}
            disabled={loadingScenario}
            className="flex items-center space-x-2 px-3.5 py-2 bg-gradient-to-r from-blue-600 to-cyan-600 hover:from-blue-500 hover:to-cyan-500 text-white text-xs font-bold rounded-lg shadow-lg shadow-blue-600/30 transition-all cursor-pointer disabled:opacity-50"
          >
            <Sparkles className="h-4 w-4" />
            <span>{loadingScenario ? 'Chargement Démo...' : 'Scénario Démo (1-Clic)'}</span>
          </button>
        </div>
      </div>

      {feedbackMsg && (
        <div className={`p-3 rounded-xl text-xs flex items-center space-x-2 border ${
          feedbackMsg.includes('Erreur') 
            ? 'bg-red-500/10 border-red-500/30 text-red-400' 
            : 'bg-emerald-500/10 border-emerald-500/30 text-emerald-400'
        }`}>
          <CheckCircle2 className="h-4 w-4 shrink-0" />
          <span>{feedbackMsg}</span>
        </div>
      )}

      {/* 5 Indicateurs Clés Réels */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
        {/* Transactions analysées */}
        <div className="bg-slate-900/90 border border-slate-800 p-4 rounded-xl">
          <div className="flex items-center justify-between text-slate-400 mb-2">
            <span className="text-xs font-medium">Transactions Analysées</span>
            <Activity className="h-4 w-4 text-blue-400" />
          </div>
          <p className="text-2xl font-black text-white">{overview?.total_transactions || 0}</p>
          <p className="text-[11px] text-slate-400 mt-1">Volume : {(overview?.total_volume || 0).toLocaleString()} XOF</p>
        </div>

        {/* Alertes & Signaux */}
        <div className="bg-slate-900/90 border border-slate-800 p-4 rounded-xl">
          <div className="flex items-center justify-between text-slate-400 mb-2">
            <span className="text-xs font-medium">Alertes Actives</span>
            <AlertTriangle className="h-4 w-4 text-amber-400" />
          </div>
          <p className="text-2xl font-black text-amber-400">{overview?.total_alerts || 0}</p>
          <p className="text-[11px] text-slate-400 mt-1">Signaux nécessitant examen</p>
        </div>

        {/* Circuits à examiner */}
        <div className="bg-slate-900/90 border border-slate-800 p-4 rounded-xl">
          <div className="flex items-center justify-between text-slate-400 mb-2">
            <span className="text-xs font-medium">Circuits à Examiner</span>
            <GitFork className="h-4 w-4 text-cyan-400" />
          </div>
          <p className="text-2xl font-black text-cyan-400">{overview?.circuits_to_examine || 0}</p>
          <p className="text-[11px] text-slate-400 mt-1">Comptes relais & pivots</p>
        </div>

        {/* Incohérences Documentaires */}
        <div className="bg-slate-900/90 border border-slate-800 p-4 rounded-xl">
          <div className="flex items-center justify-between text-slate-400 mb-2">
            <span className="text-xs font-medium">Incohérences Pièces</span>
            <ScanText className="h-4 w-4 text-rose-400" />
          </div>
          <p className="text-2xl font-black text-rose-400">{overview?.document_inconsistencies || 0}</p>
          <p className="text-[11px] text-slate-400 mt-1">Reçus discordants / altérés</p>
        </div>

        {/* Dossiers d'investigation */}
        <div className="bg-slate-900/90 border border-slate-800 p-4 rounded-xl">
          <div className="flex items-center justify-between text-slate-400 mb-2">
            <span className="text-xs font-medium">Dossiers Totaux</span>
            <FolderOpen className="h-4 w-4 text-emerald-400" />
          </div>
          <p className="text-2xl font-black text-white">{investigations?.length || 0}</p>
          <p className="text-[11px] text-slate-400 mt-1">Actif : {activeInvestigation?.title?.substring(0, 16) || 'Aucun'}...</p>
        </div>
      </div>

      {/* Banc d'Essai & Test en Temps Réel */}
      <div className="bg-gradient-to-br from-slate-900 via-slate-900 to-blue-950/40 p-5 rounded-2xl border border-blue-900/40 shadow-xl space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-slate-800 pb-3">
          <div className="flex items-center space-x-2.5">
            <div className="h-8 w-8 rounded-lg bg-emerald-500/20 border border-emerald-500/40 flex items-center justify-center text-emerald-400">
              <Zap className="h-4 w-4" />
            </div>
            <div>
              <div className="flex items-center space-x-2">
                <h2 className="text-sm font-black text-white uppercase tracking-wider">
                  Banc d'Essai & Test en Temps Réel
                </h2>
                <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">
                  Mode Live Prêt
                </span>
              </div>
              <p className="text-xs text-slate-400 mt-0.5">
                Insérez vos propres fichiers de transactions pour vérifier le comportement des moteurs IA en direct.
              </p>
            </div>
          </div>

          <button
            onClick={() => setShowTestWorkbench(!showTestWorkbench)}
            className="text-xs text-slate-400 hover:text-white px-2.5 py-1 rounded bg-slate-800 border border-slate-700 cursor-pointer self-start sm:self-auto"
          >
            {showTestWorkbench ? 'Masquer le Banc' : 'Afficher le Banc'}
          </button>
        </div>

        {showTestWorkbench && (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-5 pt-1">
            {/* Colonne 1 : Fichiers Tests Prêts à Télécharger */}
            <div className="bg-slate-950/60 p-4 rounded-xl border border-slate-800/80 space-y-3">
              <div className="flex items-center space-x-2 text-xs font-bold text-cyan-400 uppercase tracking-wider">
                <Download className="h-4 w-4" />
                <span>1. Fichiers de Test à Télécharger & Réutiliser</span>
              </div>
              <p className="text-xs text-slate-400 leading-relaxed">
                Téléchargez les jeux de données préparés pour le jury. Vous pouvez ensuite les ré-importer dans l'outil ci-contre pour tester l'ingestion en conditions réelles.
              </p>

              <div className="space-y-2 pt-1">
                {/* Bouton CSV Test */}
                <a
                  href="/sample_data/transactions_test_temps_reel.csv"
                  download="transactions_test_temps_reel.csv"
                  className="flex items-center justify-between p-3 rounded-lg bg-slate-900 hover:bg-slate-800/80 border border-slate-700/80 hover:border-cyan-500/50 text-white transition-all group"
                >
                  <div className="flex items-center space-x-3">
                    <div className="h-8 w-8 rounded-lg bg-cyan-500/20 border border-cyan-500/30 flex items-center justify-center text-cyan-400">
                      <FileSpreadsheet className="h-4 w-4" />
                    </div>
                    <div>
                      <p className="text-xs font-bold text-white group-hover:text-cyan-300">
                        transactions_test_temps_reel.csv
                      </p>
                      <p className="text-[10px] text-slate-400">
                        5 transactions • 7.5M XOF • Multi-pays (CI, TG, SN vers BJ)
                      </p>
                    </div>
                  </div>
                  <span className="flex items-center space-x-1 text-xs text-cyan-400 font-semibold">
                    <span>Télécharger</span>
                    <Download className="h-3.5 w-3.5" />
                  </span>
                </a>

                {/* Bouton Reçu Test */}
                <a
                  href="/sample_data/recu_test_temps_reel.png"
                  download="recu_test_temps_reel.png"
                  className="flex items-center justify-between p-3 rounded-lg bg-slate-900 hover:bg-slate-800/80 border border-slate-700/80 hover:border-emerald-500/50 text-white transition-all group"
                >
                  <div className="flex items-center space-x-3">
                    <div className="h-8 w-8 rounded-lg bg-emerald-500/20 border border-emerald-500/30 flex items-center justify-center text-emerald-400">
                      <ImageIcon className="h-4 w-4" />
                    </div>
                    <div>
                      <p className="text-xs font-bold text-white group-hover:text-emerald-300">
                        recu_test_temps_reel.png
                      </p>
                      <p className="text-[10px] text-slate-400">
                        Bordereau altéré • Écart flagrant de 1 000 000 XOF
                      </p>
                    </div>
                  </div>
                  <span className="flex items-center space-x-1 text-xs text-emerald-400 font-semibold">
                    <span>Télécharger</span>
                    <Download className="h-3.5 w-3.5" />
                  </span>
                </a>
              </div>

              <div className="pt-2 border-t border-slate-800/60 flex items-center justify-between">
                <span className="text-[11px] text-slate-400">Ou injectez ce cas directement en 1 clic :</span>
                <button
                  type="button"
                  onClick={handleQuickRealtimeTest}
                  disabled={loadingRealtimeQuick}
                  className="text-xs text-emerald-400 hover:text-emerald-300 font-bold flex items-center space-x-1 cursor-pointer"
                >
                  <Zap className="h-3 w-3" />
                  <span>{loadingRealtimeQuick ? 'Traitement...' : 'Injection Immédiate'}</span>
                </button>
              </div>
            </div>

            {/* Colonne 2 : Formulaire d'Upload & Analyse en Direct */}
            <form onSubmit={handleUploadCustomAndAnalyze} className="bg-slate-950/60 p-4 rounded-xl border border-slate-800/80 space-y-3 flex flex-col justify-between">
              <div>
                <div className="flex items-center space-x-2 text-xs font-bold text-emerald-400 uppercase tracking-wider mb-2">
                  <UploadCloud className="h-4 w-4" />
                  <span>2. Insérer Votre Fichier & Lancer le Test</span>
                </div>

                <div className="space-y-2.5">
                  <div>
                    <label className="text-[11px] font-semibold text-slate-300 block mb-1">
                      Intitulé du Dossier de Test :
                    </label>
                    <input
                      type="text"
                      value={customTitle}
                      onChange={(e) => setCustomTitle(e.target.value)}
                      placeholder="Ex: Test Live - Banque Atlantique / Agent 48"
                      className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-1.5 text-xs text-white placeholder:text-slate-500 focus:outline-none focus:border-cyan-500"
                    />
                  </div>

                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                    {/* Input CSV */}
                    <div>
                      <label className="text-[11px] font-semibold text-slate-300 block mb-1">
                        Fichier Transactions (CSV) * :
                      </label>
                      <label className="flex flex-col items-center justify-center p-3 border-2 border-dashed border-slate-700 hover:border-cyan-500 rounded-lg cursor-pointer bg-slate-900/80 transition-colors">
                        <FileSpreadsheet className="h-5 w-5 text-cyan-400 mb-1" />
                        <span className="text-[11px] font-medium text-slate-300 text-center truncate max-w-[140px]">
                          {customFile ? customFile.name : 'Sélectionner CSV...'}
                        </span>
                        <input
                          type="file"
                          accept=".csv,text/csv"
                          onChange={(e) => setCustomFile(e.target.files[0])}
                          className="hidden"
                        />
                      </label>
                    </div>

                    {/* Input Justificatif (Optionnel) */}
                    <div>
                      <label className="text-[11px] font-semibold text-slate-300 block mb-1">
                        Justificatif Reçu (Image/PDF) :
                      </label>
                      <label className="flex flex-col items-center justify-center p-3 border-2 border-dashed border-slate-700 hover:border-emerald-500 rounded-lg cursor-pointer bg-slate-900/80 transition-colors">
                        <ImageIcon className="h-5 w-5 text-emerald-400 mb-1" />
                        <span className="text-[11px] font-medium text-slate-300 text-center truncate max-w-[140px]">
                          {customEvidence ? customEvidence.name : 'Optionnel (PNG/JPG)...'}
                        </span>
                        <input
                          type="file"
                          accept="image/*,.pdf"
                          onChange={(e) => setCustomEvidence(e.target.files[0])}
                          className="hidden"
                        />
                      </label>
                    </div>
                  </div>
                </div>
              </div>

              <div className="pt-2">
                <button
                  type="submit"
                  disabled={isAnalyzingCustom || !customFile}
                  className="w-full flex items-center justify-center space-x-2 py-2.5 px-4 bg-gradient-to-r from-cyan-600 via-blue-600 to-indigo-600 hover:from-cyan-500 hover:to-indigo-500 text-white text-xs font-bold rounded-lg shadow-lg shadow-cyan-600/30 transition-all cursor-pointer disabled:opacity-40 disabled:cursor-not-allowed"
                >
                  <Play className="h-4 w-4" />
                  <span>
                    {isAnalyzingCustom 
                      ? 'Traitement IA & Ingestion en direct...' 
                      : 'Créer le Dossier & Analyser en Temps Réel'}
                  </span>
                </button>
              </div>
            </form>
          </div>
        )}
      </div>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div 
          onClick={() => setActivePage('surveillance')} 
          className="bg-slate-900/70 border border-slate-800 hover:border-blue-500/50 p-4 rounded-xl cursor-pointer transition-all hover:bg-slate-900 group"
        >
          <div className="flex items-center justify-between mb-2">
            <div className="flex items-center space-x-2 text-blue-400 font-bold text-sm">
              <Clock className="h-4 w-4" />
              <span>Surveillance & Chronologie</span>
            </div>
            <ArrowUpRight className="h-4 w-4 text-slate-400 group-hover:text-blue-400 transition-colors" />
          </div>
          <p className="text-xs text-slate-400 leading-relaxed">
            Consultez l'historique complet ordonné dans le temps, filtrez par compte et identifiez les alertes transactionnelles.
          </p>
        </div>

        <div 
          onClick={() => setActivePage('networks')} 
          className="bg-slate-900/70 border border-slate-800 hover:border-cyan-500/50 p-4 rounded-xl cursor-pointer transition-all hover:bg-slate-900 group"
        >
          <div className="flex items-center justify-between mb-2">
            <div className="flex items-center space-x-2 text-cyan-400 font-bold text-sm">
              <GitFork className="h-4 w-4" />
              <span>Financial Story Engine</span>
            </div>
            <ArrowUpRight className="h-4 w-4 text-slate-400 group-hover:text-cyan-400 transition-colors" />
          </div>
          <p className="text-xs text-slate-400 leading-relaxed">
            Reconstitution interactive des flux : repérez automatiquement les émetteurs, comptes intermédiaires et bénéficiaires finaux.
          </p>
        </div>

        <div 
          onClick={() => setActivePage('kpayotrace')} 
          className="bg-slate-900/70 border border-slate-800 hover:border-rose-500/50 p-4 rounded-xl cursor-pointer transition-all hover:bg-slate-900 group"
        >
          <div className="flex items-center justify-between mb-2">
            <div className="flex items-center space-x-2 text-rose-400 font-bold text-sm">
              <ScanText className="h-4 w-4" />
              <span>Vérification Documentaire</span>
            </div>
            <ArrowUpRight className="h-4 w-4 text-slate-400 group-hover:text-rose-400 transition-colors" />
          </div>
          <p className="text-xs text-slate-400 leading-relaxed">
            Vérifiez l'image des justificatifs, mettez en relief les écarts constatés avec le grand livre et isolez les doublons.
          </p>
        </div>
      </div>

      {/* Derniers Dossiers d'Investigation */}
      <div className="bg-slate-900 p-5 rounded-xl border border-slate-800">
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center space-x-2">
            <FolderOpen className="h-4 w-4 text-blue-400" />
            <h2 className="text-sm font-bold text-white uppercase tracking-wider">Derniers Dossiers d'Investigation</h2>
          </div>
          <button 
            onClick={() => setActivePage('investigations')} 
            className="text-xs text-blue-400 hover:text-blue-300 font-semibold"
          >
            Voir tous les dossiers ({investigations.length})
          </button>
        </div>

        {investigations.length === 0 ? (
          <div className="p-8 text-center text-slate-400 text-xs">
            Aucun dossier d'investigation actif. Cliquez sur "Charger Scénario Démonstration" pour démarrer.
          </div>
        ) : (
          <div className="divide-y divide-slate-800">
            {investigations.slice(0, 5).map((inv) => (
              <div 
                key={inv.id} 
                onClick={() => {
                  onSelectInvestigation(inv);
                  setActivePage('investigations');
                }}
                className={`py-3 px-3 flex items-center justify-between hover:bg-slate-800/40 rounded-lg cursor-pointer transition-colors ${
                  activeInvestigation?.id === inv.id ? 'bg-blue-600/10 border-l-2 border-blue-500' : ''
                }`}
              >
                <div>
                  <div className="flex items-center space-x-2">
                    <span className="text-xs font-bold text-white">{inv.title}</span>
                    <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                      inv.status === 'CLOTURE' 
                        ? 'bg-slate-700 text-slate-300' 
                        : inv.status === 'EN_COURS'
                        ? 'bg-amber-500/20 text-amber-400'
                        : 'bg-blue-500/20 text-blue-400'
                    }`}>
                      {inv.status}
                    </span>
                  </div>
                  <p className="text-[11px] text-slate-400 mt-0.5 truncate max-w-xl">
                    {inv.description || "Aucune description fournie."}
                  </p>
                </div>

                <div className="flex items-center space-x-4 text-right">
                  <div>
                    <span className="text-xs font-black text-rose-400">
                      {inv.overall_risk_score !== null ? `${inv.overall_risk_score}/100` : 'Non calculé'}
                    </span>
                    <p className="text-[10px] text-slate-400">{inv.risk_level || 'Indéterminé'}</p>
                  </div>
                  <ArrowUpRight className="h-4 w-4 text-slate-400" />
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
