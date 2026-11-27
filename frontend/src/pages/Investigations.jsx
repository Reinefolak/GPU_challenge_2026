import React, { useState } from 'react';
import { 
  FolderOpen, Plus, FileText, CheckCircle2, Clock, 
  AlertTriangle, UploadCloud, ArrowRight, Download, 
  MessageSquare, Save, UserCheck, ShieldCheck, HelpCircle
} from 'lucide-react';
import { api } from '../services/api';

export default function Investigations({ investigations, activeInvestigation, onSelectInvestigation, onRefresh, setActivePage }) {
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [newTitle, setNewTitle] = useState('');
  const [newDesc, setNewDesc] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);

  // Analyst commentary and status update state
  const [currentStatus, setCurrentStatus] = useState(activeInvestigation?.status || 'A_EXAMINER');
  const [analystNotes, setAnalystNotes] = useState(activeInvestigation?.analyst_notes || '');
  const [isSavingNotes, setIsSavingNotes] = useState(false);
  const [saveSuccess, setSaveSuccess] = useState(false);

  // Sync state when activeInvestigation changes
  React.useEffect(() => {
    if (activeInvestigation) {
      setCurrentStatus(activeInvestigation.status || 'A_EXAMINER');
      setAnalystNotes(activeInvestigation.analyst_notes || '');
      setSaveSuccess(false);
    }
  }, [activeInvestigation]);

  const handleCreate = async (e) => {
    e.preventDefault();
    if (!newTitle.trim()) return;
    setIsSubmitting(true);
    try {
      const created = await api.createInvestigation(newTitle, newDesc);
      await onRefresh();
      onSelectInvestigation(created);
      setShowCreateModal(false);
      setNewTitle('');
      setNewDesc('');
    } catch (err) {
      alert("Erreur création dossier: " + err.message);
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleSaveInvestigationData = async () => {
    if (!activeInvestigation) return;
    setIsSavingNotes(true);
    setSaveSuccess(false);
    try {
      const updated = await api.updateInvestigation(activeInvestigation.id, {
        status: currentStatus,
        analyst_notes: analystNotes
      });
      await onRefresh();
      onSelectInvestigation(updated);
      setSaveSuccess(true);
      setTimeout(() => setSaveSuccess(false), 3000);
    } catch (err) {
      alert("Erreur sauvegarde: " + err.message);
    } finally {
      setIsSavingNotes(false);
    }
  };

  const statusOptions = [
    { value: 'A_EXAMINER', label: 'À examiner (Priorité Initiale)', color: 'text-blue-400 bg-blue-500/20' },
    { value: 'EN_COURS', label: 'En cours d\'analyse', color: 'text-amber-400 bg-amber-500/20' },
    { value: 'CLOTURE', label: 'Clôturé (Sans suite / Régularisé)', color: 'text-slate-400 bg-slate-700' },
    { value: 'TRANSMIS_EXAMEN', label: 'Transmis pour examen complémentaire (CENTIF)', color: 'text-rose-400 bg-rose-500/20' }
  ];

  return (
    <div className="space-y-6">
      {/* Top Banner */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 bg-slate-900 p-5 rounded-xl border border-slate-800 shadow-md">
        <div>
          <div className="flex items-center space-x-2 mb-1">
            <span className="text-xs font-bold text-emerald-400 uppercase tracking-wider">Module Dossier d'Investigation</span>
            <span className="h-1.5 w-1.5 rounded-full bg-emerald-400"></span>
            <span className="text-xs text-slate-400">Conduite d'Audit & Décision</span>
          </div>
          <h1 className="text-xl font-black text-white">Gestion & Synthèse du Dossier</h1>
        </div>

        <button
          onClick={() => setShowCreateModal(true)}
          className="flex items-center space-x-2 px-3.5 py-2 bg-blue-600 hover:bg-blue-500 text-white text-xs font-bold rounded-lg transition-colors cursor-pointer"
        >
          <Plus className="h-4 w-4" />
          <span>Nouveau Dossier</span>
        </button>
      </div>

      {/* Main Grid: Details on Left, Dossier Summary & Workflow on Right */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left: Active Dossier Review & Actions */}
        <div className="lg:col-span-2 space-y-6">
          {activeInvestigation ? (
            <div className="bg-slate-900 p-6 rounded-xl border border-slate-800 space-y-6">
              {/* Header Info */}
              <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-3 border-b border-slate-800 pb-4">
                <div>
                  <span className="text-[10px] font-mono text-cyan-400 uppercase tracking-wider">ID Dossier : {activeInvestigation.id}</span>
                  <h2 className="text-lg font-bold text-white mt-0.5">{activeInvestigation.title}</h2>
                  <p className="text-xs text-slate-400 mt-1 leading-relaxed">
                    {activeInvestigation.description || 'Aucune description saisie pour ce dossier.'}
                  </p>
                </div>

                <div className="text-right shrink-0">
                  <span className="text-xs text-slate-400">Score de Risque Estimé</span>
                  <p className="text-2xl font-black text-rose-400">
                    {activeInvestigation.overall_risk_score !== null ? `${activeInvestigation.overall_risk_score}/100` : 'N/A'}
                  </p>
                  <span className="text-[10px] text-slate-400 font-semibold">{activeInvestigation.risk_level}</span>
                </div>
              </div>

              {/* Status Selector & Workflow */}
              <div className="bg-slate-950/60 p-4 rounded-xl border border-slate-800 space-y-3">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-bold text-white uppercase tracking-wider flex items-center space-x-1.5">
                    <UserCheck className="h-4 w-4 text-blue-400" />
                    <span>Statut de l'Investigation</span>
                  </span>
                  <select
                    value={currentStatus}
                    onChange={(e) => setCurrentStatus(e.target.value)}
                    className="bg-slate-800 border border-slate-700 text-xs text-white px-3 py-1.5 rounded-lg focus:outline-none cursor-pointer"
                  >
                    {statusOptions.map(opt => (
                      <option key={opt.value} value={opt.value}>{opt.label}</option>
                    ))}
                  </select>
                </div>
              </div>

              {/* Analyst Commentary Box */}
              <div className="space-y-2">
                <label className="text-xs font-bold text-slate-300 uppercase tracking-wider flex items-center space-x-1.5">
                  <MessageSquare className="h-4 w-4 text-cyan-400" />
                  <span>Conclusions & Commentaires de l'Analyste (Audit)</span>
                </label>
                <textarea
                  rows="4"
                  value={analystNotes}
                  onChange={(e) => setAnalystNotes(e.target.value)}
                  placeholder="Inscrivez ici les constats d'enquête, les échanges avec l'émetteur du justificatif, ou la justification de transmission à la direction..."
                  className="w-full bg-slate-950/80 border border-slate-700 rounded-xl p-3 text-xs text-white placeholder:text-slate-500 focus:outline-none focus:border-blue-500"
                />
                <div className="flex items-center justify-between pt-1">
                  <span className="text-[11px] text-slate-500">Ces notes seront automatiquement incluses dans le rapport officiel PDF.</span>
                  <button
                    onClick={handleSaveInvestigationData}
                    disabled={isSavingNotes}
                    className="flex items-center space-x-1.5 px-3 py-1.5 bg-blue-600 hover:bg-blue-500 text-white text-xs font-bold rounded-lg transition-colors cursor-pointer disabled:opacity-50"
                  >
                    <Save className="h-3.5 w-3.5" />
                    <span>{isSavingNotes ? 'Sauvegarde...' : 'Enregistrer les Modifications'}</span>
                  </button>
                </div>
                {saveSuccess && (
                  <p className="text-xs text-emerald-400 flex items-center space-x-1 pt-1">
                    <CheckCircle2 className="h-3.5 w-3.5" />
                    <span>Dossier et statut mis à jour avec succès.</span>
                  </p>
                )}
              </div>

              {/* Direct Navigation to Modules */}
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 pt-2">
                <button
                  onClick={() => setActivePage('networks')}
                  className="p-3 bg-slate-800/80 hover:bg-slate-700 rounded-lg text-left border border-slate-700 transition-colors"
                >
                  <span className="text-xs font-bold text-cyan-400 block">Explorer le Circuit</span>
                  <span className="text-[10px] text-slate-400">Visualiser le graphe financier</span>
                </button>
                <button
                  onClick={() => setActivePage('surveillance')}
                  className="p-3 bg-slate-800/80 hover:bg-slate-700 rounded-lg text-left border border-slate-700 transition-colors"
                >
                  <span className="text-xs font-bold text-blue-400 block">Chronologie des Flux</span>
                  <span className="text-[10px] text-slate-400">Revoir l'ordre des transactions</span>
                </button>
                <button
                  onClick={() => setActivePage('kpayotrace')}
                  className="p-3 bg-slate-800/80 hover:bg-slate-700 rounded-lg text-left border border-slate-700 transition-colors"
                >
                  <span className="text-xs font-bold text-rose-400 block">Pièces Justificatives</span>
                  <span className="text-[10px] text-slate-400">Examiner les discordances</span>
                </button>
              </div>

              {/* PDF Export Banner */}
              <div className="p-4 bg-blue-950/30 border border-blue-800/40 rounded-xl flex items-center justify-between">
                <div>
                  <h3 className="text-xs font-bold text-white">Rapport Officiel d'Investigation (PDF)</h3>
                  <p className="text-[11px] text-slate-400 mt-0.5">Synthèse certifiée avec preuves documentaires, scores et notes d'audit.</p>
                </div>
                <a
                  href={api.getReportUrl(activeInvestigation.id)}
                  target="_blank"
                  rel="noreferrer"
                  className="flex items-center space-x-1.5 px-3 py-2 bg-blue-600 hover:bg-blue-500 text-white text-xs font-bold rounded-lg transition-colors"
                >
                  <Download className="h-3.5 w-3.5" />
                  <span>Télécharger PDF</span>
                </a>
              </div>
            </div>
          ) : (
            <div className="bg-slate-900 p-8 rounded-xl border border-slate-800 text-center text-slate-400 text-xs">
              Veuillez sélectionner un dossier dans la liste de droite.
            </div>
          )}
        </div>

        {/* Right: List of Investigations */}
        <div className="bg-slate-900 p-5 rounded-xl border border-slate-800 flex flex-col h-[650px]">
          <div className="flex items-center justify-between pb-3 border-b border-slate-800 mb-4">
            <h2 className="text-xs font-bold text-white uppercase tracking-wider">
              Dossiers ({investigations.length})
            </h2>
          </div>

          <div className="flex-1 overflow-y-auto space-y-2 pr-1">
            {investigations.map((inv) => (
              <div
                key={inv.id}
                onClick={() => onSelectInvestigation(inv)}
                className={`p-3 rounded-lg border cursor-pointer transition-all ${
                  activeInvestigation?.id === inv.id
                    ? 'bg-blue-600/15 border-blue-500/60 shadow-sm'
                    : 'bg-slate-800/40 border-slate-800 hover:bg-slate-800 hover:border-slate-700'
                }`}
              >
                <div className="flex items-center justify-between mb-1">
                  <span className="text-xs font-bold text-white truncate max-w-[160px]">{inv.title}</span>
                  <span className={`px-1.5 py-0.5 rounded text-[9px] font-bold ${
                    inv.status === 'CLOTURE' ? 'bg-slate-700 text-slate-300' : 'bg-blue-500/20 text-blue-400'
                  }`}>
                    {inv.status}
                  </span>
                </div>
                <p className="text-[10px] text-slate-400 truncate">{inv.description || 'Pas de description'}</p>
                <div className="mt-2 flex items-center justify-between text-[10px] text-slate-500">
                  <span>Mis à jour : {new Date(inv.updated_at).toLocaleDateString()}</span>
                  <span className="text-rose-400 font-bold">{inv.overall_risk_score !== null ? `${inv.overall_risk_score}/100` : ''}</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Modal Création Dossier */}
      {showCreateModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 backdrop-blur-sm p-4">
          <div className="bg-slate-900 border border-slate-800 rounded-xl p-6 max-w-md w-full shadow-2xl">
            <h2 className="text-base font-bold text-white mb-4">Ouvrir un Nouveau Dossier d'Investigation</h2>
            <form onSubmit={handleCreate} className="space-y-4">
              <div>
                <label className="text-xs font-semibold text-slate-300 block mb-1">Titre de l'affaire / dossier *</label>
                <input
                  type="text"
                  required
                  value={newTitle}
                  onChange={(e) => setNewTitle(e.target.value)}
                  placeholder="Ex: Signalement Fraude Mobile Money - Réseau Mule Cotonou"
                  className="w-full bg-slate-800 border border-slate-700 rounded-lg p-2.5 text-xs text-white focus:outline-none focus:border-blue-500"
                />
              </div>

              <div>
                <label className="text-xs font-semibold text-slate-300 block mb-1">Contexte initial (Optionnel)</label>
                <textarea
                  rows="3"
                  value={newDesc}
                  onChange={(e) => setNewDesc(e.target.value)}
                  placeholder="Préciser les éléments déclencheurs : signalement client, réclamation agence..."
                  className="w-full bg-slate-800 border border-slate-700 rounded-lg p-2.5 text-xs text-white focus:outline-none focus:border-blue-500"
                />
              </div>

              <div className="flex justify-end space-x-2 pt-2">
                <button
                  type="button"
                  onClick={() => setShowCreateModal(false)}
                  className="px-3 py-1.5 bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-semibold rounded-lg"
                >
                  Annuler
                </button>
                <button
                  type="submit"
                  disabled={isSubmitting}
                  className="px-4 py-1.5 bg-blue-600 hover:bg-blue-500 text-white text-xs font-bold rounded-lg disabled:opacity-50"
                >
                  {isSubmitting ? 'Création...' : 'Créer le Dossier'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
