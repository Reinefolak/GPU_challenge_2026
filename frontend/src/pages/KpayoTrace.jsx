import React, { useState } from 'react';
import { 
  ScanText, UploadCloud, CheckCircle2, AlertTriangle, XCircle, 
  HelpCircle, Eye, FileSearch, ArrowRight, ShieldCheck, Sparkles, Layers
} from 'lucide-react';
import { api } from '../services/api';

export default function KpayoTrace({ activeInvestigation, onRefresh }) {
  const [selectedFile, setSelectedFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState(null);
  const [isProcessing, setIsProcessing] = useState(false);
  const [analysisResult, setAnalysisResult] = useState(null);
  const [errorMsg, setErrorMsg] = useState('');

  const sampleReceipts = [
    {
      id: 'realtime_test_1m',
      label: 'Cas Test Temps Réel : Écart 1 000 000 FCFA (Agent Cash-Out)',
      path: '/sample_data/recu_test_temps_reel.png',
      expected: 'Écart de 1 000 000 XOF (Reçu: 5.5M vs Ledger: 4.5M)',
      badge: 'Discordance Majeure',
      badgeColor: 'text-rose-400 bg-rose-500/20 border-rose-500/30'
    },
    {
      id: 'demo_ecart_300k',
      label: 'Scénario Démo : Écart 300 000 FCFA (F vers D)',
      path: '/sample_data/demo_scenario/evidence/recu_demo_ecart_300k.png',
      expected: 'Écart de 300 000 XOF (Reçu: 1.5M vs Ledger: 1.2M)',
      badge: 'Discordance Documentaire',
      badgeColor: 'text-amber-400 bg-amber-500/20 border-amber-500/30'
    },
    {
      id: 'normal',
      label: 'Reçu Conforme (Spécimen Normal)',
      path: '/sample_data/evidence/recu_01_valide_normal.png',
      expected: 'Tous les champs concordent avec le grand livre',
      badge: 'Concordant',
      badgeColor: 'text-emerald-400 bg-emerald-500/20 border-emerald-500/30'
    },
    {
      id: 'amount_tampered',
      label: 'Reçu Altéré : Montant Débit vs Reçu',
      path: '/sample_data/evidence/recu_03_incoherent_montant.png',
      expected: 'Écart entre le montant mentionné et le montant débité',
      badge: 'Discordance Montant',
      badgeColor: 'text-rose-400 bg-rose-500/20 border-rose-500/30'
    },
    {
      id: 'ref_not_found',
      label: 'Référence Introuvable en Base',
      path: '/sample_data/evidence/recu_05_incoherent_reference_inconnue.png',
      expected: 'Référence inconnue du système bancaire',
      badge: 'Non Vérifiable',
      badgeColor: 'text-purple-400 bg-purple-500/20 border-purple-500/30'
    }
  ];

  const handleFileChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      setSelectedFile(file);
      setPreviewUrl(URL.createObjectURL(file));
      setAnalysisResult(null);
      setErrorMsg('');
    }
  };

  const handleUploadAndAnalyze = async () => {
    if (!selectedFile) {
      setErrorMsg('Veuillez sélectionner un fichier justificatif.');
      return;
    }
    if (!activeInvestigation) {
      setErrorMsg('Veuillez d\'abord sélectionner une investigation.');
      return;
    }

    setIsProcessing(true);
    setErrorMsg('');
    try {
      const res = await api.uploadEvidence(activeInvestigation.id, selectedFile);
      setAnalysisResult(res);
      await onRefresh();
    } catch (err) {
      setErrorMsg(err.message || 'Erreur lors de l\'analyse du justificatif.');
    } finally {
      setIsProcessing(false);
    }
  };

  const handleLoadSample = async (sample) => {
    if (!activeInvestigation) {
      setErrorMsg('Veuillez d\'abord sélectionner une investigation.');
      return;
    }
    setIsProcessing(true);
    setErrorMsg('');
    try {
      setPreviewUrl(sample.path);
      const res = await fetch(sample.path);
      if (!res.ok) throw new Error("Fichier exemple introuvable sur le serveur.");
      const blob = await res.blob();
      const filename = sample.path.split('/').pop();
      const file = new File([blob], filename, { type: blob.type || 'image/png' });
      setSelectedFile(file);
      const apiRes = await api.uploadEvidence(activeInvestigation.id, file);
      setAnalysisResult(apiRes);
      await onRefresh();
    } catch (err) {
      setErrorMsg(err.message || 'Erreur lors de l\'analyse du spécimen.');
    } finally {
      setIsProcessing(false);
    }
  };

  const renderStatusBadge = (status) => {
    switch (status) {
      case 'VERIFIED':
      case 'MATCHED':
        return <span className="inline-flex items-center space-x-1 px-2.5 py-1 rounded text-xs font-bold bg-emerald-500/20 text-emerald-400 border border-emerald-500/30"><CheckCircle2 className="h-3.5 w-3.5" /><span>CONCORDANT (VÉRIFIÉ)</span></span>;
      case 'DIVERGENT':
        return <span className="inline-flex items-center space-x-1 px-2.5 py-1 rounded text-xs font-bold bg-amber-500/20 text-amber-400 border border-amber-500/30"><AlertTriangle className="h-3.5 w-3.5" /><span>DISCORDANCE CONSTATÉE</span></span>;
      case 'DUPLICATE':
        return <span className="inline-flex items-center space-x-1 px-2.5 py-1 rounded text-xs font-bold bg-purple-500/20 text-purple-400 border border-purple-500/30"><AlertTriangle className="h-3.5 w-3.5" /><span>JUSTIFICATIF DUPLIQUÉ</span></span>;
      default:
        return <span className="inline-flex items-center space-x-1 px-2.5 py-1 rounded text-xs font-bold bg-slate-700 text-slate-300 border border-slate-600"><HelpCircle className="h-3.5 w-3.5" /><span>NON VÉRIFIABLE EN BASE</span></span>;
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 bg-slate-900 p-5 rounded-xl border border-slate-800 shadow-md">
        <div>
          <div className="flex items-center space-x-2 mb-1">
            <span className="text-xs font-bold text-rose-400 uppercase tracking-wider">Module KpayoTrace</span>
            <span className="h-1.5 w-1.5 rounded-full bg-rose-400"></span>
            <span className="text-xs text-slate-400">Vérification Documentaire & OCR</span>
          </div>
          <h1 className="text-xl font-black text-white">Rapprochement des Justificatifs avec le Grand Livre</h1>
        </div>
      </div>

      {errorMsg && (
        <div className="p-3 rounded-xl bg-red-500/10 border border-red-500/30 text-red-400 text-xs flex items-center space-x-2">
          <AlertTriangle className="h-4 w-4 shrink-0" />
          <span>{errorMsg}</span>
        </div>
      )}

      {/* Main Grid: Upload & Preview vs Extracted / Reconciled Data */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Left: Document View & Upload */}
        <div className="space-y-4">
          {/* 1-Click Samples Panel */}
          <div className="bg-slate-900 p-4 rounded-xl border border-slate-800">
            <div className="flex items-center space-x-2 text-cyan-400 text-xs font-bold mb-3">
              <Sparkles className="h-4 w-4" />
              <span>Tester un Justificatif Synthétique Spécimen (1-Clic) :</span>
            </div>
            <div className="space-y-2">
              {sampleReceipts.map((s) => (
                <button
                  key={s.id}
                  onClick={() => handleLoadSample(s)}
                  disabled={isProcessing}
                  className="w-full p-2.5 bg-slate-800/80 hover:bg-slate-700/80 border border-slate-700 rounded-lg text-left transition-all flex items-center justify-between group disabled:opacity-50"
                >
                  <div>
                    <p className="text-xs font-bold text-white group-hover:text-cyan-400 transition-colors">{s.label}</p>
                    <p className="text-[10px] text-slate-400">{s.expected}</p>
                  </div>
                  <span className={`px-2 py-0.5 rounded text-[10px] font-bold border ${s.badgeColor}`}>
                    {s.badge}
                  </span>
                </button>
              ))}
            </div>
          </div>

          {/* Upload Box */}
          <div className="bg-slate-900 p-5 rounded-xl border border-slate-800">
            <label className="border-2 border-dashed border-slate-700 hover:border-blue-500/50 rounded-xl p-6 flex flex-col items-center justify-center cursor-pointer transition-colors bg-slate-950/40">
              <UploadCloud className="h-8 w-8 text-slate-400 mb-2" />
              <span className="text-xs font-semibold text-white">Importer un justificatif personnalisé</span>
              <span className="text-[10px] text-slate-500 mt-1">Image PNG, JPG ou capture Mobile Money</span>
              <input type="file" accept="image/*" onChange={handleFileChange} className="hidden" />
            </label>

            {selectedFile && (
              <div className="mt-3 flex items-center justify-between bg-slate-800 p-2.5 rounded-lg border border-slate-700">
                <span className="text-xs text-white truncate max-w-[200px]">{selectedFile.name}</span>
                <button
                  onClick={handleUploadAndAnalyze}
                  disabled={isProcessing}
                  className="px-3 py-1.5 bg-blue-600 hover:bg-blue-500 text-white text-xs font-bold rounded-lg transition-colors disabled:opacity-50"
                >
                  {isProcessing ? 'Analyse OCR...' : 'Lancer le Rapprochement'}
                </button>
              </div>
            )}
          </div>

          {/* Image Preview */}
          {previewUrl && (
            <div className="bg-slate-900 p-4 rounded-xl border border-slate-800">
              <h3 className="text-xs font-bold text-slate-400 uppercase tracking-wider mb-2 flex items-center space-x-1.5">
                <Eye className="h-3.5 w-3.5 text-blue-400" />
                <span>Visualisation du Justificatif</span>
              </h3>
              <div className="bg-black/60 rounded-lg p-2 flex items-center justify-center border border-slate-800 max-h-[380px] overflow-hidden">
                <img src={previewUrl} alt="Justificatif" className="max-h-[360px] object-contain rounded" />
              </div>
            </div>
          )}
        </div>

        {/* Right: Reconciled Data & Discrepancies Table */}
        <div className="bg-slate-900 p-5 rounded-xl border border-slate-800 flex flex-col h-[750px] overflow-hidden">
          <div className="flex items-center justify-between border-b border-slate-800 pb-3 mb-4">
            <div>
              <h2 className="text-sm font-bold text-white uppercase tracking-wider">Résultats du Rapprochement</h2>
              <p className="text-[10px] text-slate-400">Comparaison pièce justificative vs données bancaires</p>
            </div>
            {analysisResult && renderStatusBadge(analysisResult.match_status)}
          </div>

          {!analysisResult ? (
            <div className="flex-1 flex flex-col items-center justify-center text-center p-6 text-slate-500 text-xs">
              <FileSearch className="h-10 w-10 mb-3 text-slate-600" />
              <span>Sélectionnez ou téléversez un justificatif pour afficher la comparaison champ par champ.</span>
            </div>
          ) : (
            <div className="flex-1 overflow-y-auto space-y-4 pr-1">
              {/* Divergence Alert Box if any */}
              {analysisResult.divergent_fields && analysisResult.divergent_fields.length > 0 && (
                <div className="p-3.5 bg-amber-500/10 border border-amber-500/30 rounded-xl">
                  <div className="flex items-center space-x-2 text-amber-400 text-xs font-bold mb-1">
                    <AlertTriangle className="h-4 w-4 shrink-0" />
                    <span>Différence constatée à examiner :</span>
                  </div>
                  <div className="space-y-1.5 text-xs text-amber-200/90 mt-2">
                    {analysisResult.divergent_fields.map((div, i) => (
                      <div key={i} className="p-2 bg-amber-950/40 rounded border border-amber-800/40">
                        <p className="font-semibold text-amber-300">{div.message}</p>
                        {div.difference !== undefined && (
                          <p className="text-[11px] text-amber-400 font-bold mt-1">
                            Écart numérique calculé : {div.difference.toLocaleString()} XOF
                          </p>
                        )}
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Champ par Champ: Extrait vs Enregistré */}
              <div className="bg-slate-950/50 rounded-xl border border-slate-800 overflow-hidden">
                <table className="w-full text-left text-xs">
                  <thead className="bg-slate-800 text-slate-400 font-semibold border-b border-slate-700">
                    <tr>
                      <th className="p-3">Champ</th>
                      <th className="p-3">Mentionné sur Justificatif</th>
                      <th className="p-3">Enregistré dans le Grand Livre</th>
                      <th className="p-3 text-right">Constat</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-800/80 font-mono text-[11px]">
                    {/* Référence */}
                    <tr>
                      <td className="p-3 font-sans text-slate-300 font-semibold">Référence Transaction</td>
                      <td className="p-3 text-white font-bold">{analysisResult.extracted_data?.transaction_id || 'Non détecté'}</td>
                      <td className="p-3 text-slate-300">{analysisResult.matched_transaction?.transaction_id || analysisResult.matched_transaction?.transaction_ref || 'Non trouvée'}</td>
                      <td className="p-3 text-right">
                        {analysisResult.extracted_data?.transaction_id ? (
                          <span className="text-emerald-400 font-bold font-sans">CORRESPONDANT</span>
                        ) : (
                          <span className="text-amber-400 font-bold font-sans">NON RETROUVÉ</span>
                        )}
                      </td>
                    </tr>

                    {/* Montant */}
                    <tr className={analysisResult.divergent_fields?.some(d => d.field === 'amount') ? 'bg-amber-500/10' : ''}>
                      <td className="p-3 font-sans text-slate-300 font-semibold">Montant</td>
                      <td className="p-3 text-rose-400 font-bold">
                        {analysisResult.extracted_data?.amount !== null ? `${analysisResult.extracted_data?.amount?.toLocaleString()} XOF` : 'Non détecté'}
                      </td>
                      <td className="p-3 text-white font-bold">
                        {analysisResult.matched_transaction?.amount ? `${Number(analysisResult.matched_transaction.amount).toLocaleString()} XOF` : 'Non renseigné'}
                      </td>
                      <td className="p-3 text-right">
                        {analysisResult.divergent_fields?.some(d => d.field === 'amount') ? (
                          <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-amber-500/20 text-amber-400 border border-amber-500/30 font-sans">
                            ÉCART DÉTECTÉ
                          </span>
                        ) : (
                          <span className="text-emerald-400 font-bold font-sans">CONFORME</span>
                        )}
                      </td>
                    </tr>

                    {/* Date & Heure */}
                    <tr>
                      <td className="p-3 font-sans text-slate-300 font-semibold">Horodatage</td>
                      <td className="p-3 text-slate-300">{analysisResult.extracted_data?.timestamp || 'N/A'}</td>
                      <td className="p-3 text-slate-300">{analysisResult.matched_transaction?.timestamp?.replace('T', ' ') || 'N/A'}</td>
                      <td className="p-3 text-right font-sans text-slate-400">INFO</td>
                    </tr>

                    {/* Compte Source */}
                    <tr>
                      <td className="p-3 font-sans text-slate-300 font-semibold">Compte Émetteur</td>
                      <td className="p-3 text-slate-300">{analysisResult.extracted_data?.sender_account || 'N/A'}</td>
                      <td className="p-3 text-slate-300">{analysisResult.matched_transaction?.sender_account || 'N/A'}</td>
                      <td className="p-3 text-right font-sans text-slate-400">INFO</td>
                    </tr>

                    {/* Compte Bénéficiaire */}
                    <tr>
                      <td className="p-3 font-sans text-slate-300 font-semibold">Compte Bénéficiaire</td>
                      <td className="p-3 text-slate-300">{analysisResult.extracted_data?.receiver_account || 'N/A'}</td>
                      <td className="p-3 text-slate-300">{analysisResult.matched_transaction?.receiver_account || 'N/A'}</td>
                      <td className="p-3 text-right font-sans text-slate-400">INFO</td>
                    </tr>
                  </tbody>
                </table>
              </div>

              {/* Notice explicative et déontologique */}
              <div className="p-3 bg-slate-950/60 rounded-lg border border-slate-800 text-[11px] text-slate-400 leading-relaxed">
                <span className="font-bold text-slate-300">Principe de Prudence Déontologique :</span> Une différence entre le montant d'un justificatif et l'écriture comptable constitue une discordance à investiguer avec l'émetteur, et ne saurait à elle seule caractériser une falsification intentionnelle.
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
