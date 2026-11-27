import React, { useState, useEffect } from 'react';
import { 
  Clock, Search, Filter, AlertTriangle, CheckCircle2, 
  ArrowRight, Calendar, User, RefreshCw, FileText, Download,
  Lock, Unlock, ShieldAlert, XCircle
} from 'lucide-react';
import { api } from '../services/api';

export default function Surveillance({ activeInvestigation, setActivePage }) {
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(false);
  const [accountFilter, setAccountFilter] = useState('');
  const [startDate, setStartDate] = useState('');
  const [endDate, setEndDate] = useState('');

  // Modale de gel / déblocage des fonds
  const [selectedTxForBlock, setSelectedTxForBlock] = useState(null);
  const [blockReason, setBlockReason] = useState('Gel conservatoire préventif pour suspicion de fraude financière');
  const [isBlocking, setIsBlocking] = useState(false);
  const [actionSuccessMsg, setActionSuccessMsg] = useState('');

  const fetchChronology = async () => {
    if (!activeInvestigation) return;
    setLoading(true);
    try {
      const data = await api.getChronology(activeInvestigation.id, accountFilter, startDate, endDate);
      setEvents(Array.isArray(data) ? data : (data?.timeline || []));
    } catch (err) {
      console.error("Erreur chronologie:", err);
      setEvents([]);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchChronology();
  }, [activeInvestigation, accountFilter, startDate, endDate]);

  const handleToggleBlock = async (tx, blockAction) => {
    if (!activeInvestigation) return;
    setIsBlocking(true);
    setActionSuccessMsg('');
    try {
      const res = await api.toggleBlockFunds(
        activeInvestigation.id,
        tx.transaction_ref,
        blockAction,
        blockReason,
        'Analyste Conformité (LBC/FT)'
      );
      setActionSuccessMsg(res.message);
      setSelectedTxForBlock(null);
      await fetchChronology();
      setTimeout(() => setActionSuccessMsg(''), 4000);
    } catch (err) {
      alert("Erreur lors de l'action sur les fonds : " + err.message);
    } finally {
      setIsBlocking(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 bg-slate-900 p-5 rounded-xl border border-slate-800 shadow-md">
        <div>
          <div className="flex items-center space-x-2 mb-1">
            <span className="text-xs font-bold text-blue-400 uppercase tracking-wider">Surveillance & Gel Conservatoire</span>
            <span className="h-1.5 w-1.5 rounded-full bg-blue-400"></span>
            <span className="text-xs text-slate-400">Interception Préventive des Fonds</span>
          </div>
          <h1 className="text-xl font-black text-white">Chronologie Financière & Blocage des Fonds</h1>
          <p className="text-xs text-slate-400 mt-1">
            Dossier : <span className="text-cyan-400 font-bold">{activeInvestigation?.title || 'Aucun dossier sélectionné'}</span>
          </p>
        </div>

        <div className="flex items-center space-x-3">
          <button
            onClick={fetchChronology}
            className="flex items-center space-x-1.5 px-3 py-2 bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-semibold rounded-lg transition-colors border border-slate-700 cursor-pointer"
          >
            <RefreshCw className="h-3.5 w-3.5" />
            <span>Actualiser</span>
          </button>
        </div>
      </div>

      {actionSuccessMsg && (
        <div className="p-3.5 rounded-xl bg-emerald-500/15 border border-emerald-500/30 text-emerald-300 text-xs flex items-center space-x-2">
          <CheckCircle2 className="h-4 w-4 shrink-0" />
          <span className="font-semibold">{actionSuccessMsg}</span>
        </div>
      )}

      {/* Filter Bar */}
      <div className="bg-slate-900 p-4 rounded-xl border border-slate-800 flex flex-wrap gap-4 items-center">
        <div className="flex items-center space-x-2 bg-slate-800/80 px-3 py-2 rounded-lg border border-slate-700 text-xs flex-1 min-w-[200px]">
          <Search className="h-4 w-4 text-slate-400 shrink-0" />
          <input
            type="text"
            placeholder="Filtrer par compte (ex: ACC-BJ-D04)..."
            value={accountFilter}
            onChange={(e) => setAccountFilter(e.target.value)}
            className="bg-transparent focus:outline-none text-white w-full placeholder:text-slate-400"
          />
        </div>

        <div className="flex items-center space-x-2 bg-slate-800/80 px-3 py-2 rounded-lg border border-slate-700 text-xs">
          <Calendar className="h-4 w-4 text-slate-400 shrink-0" />
          <span className="text-slate-400">Du :</span>
          <input
            type="date"
            value={startDate}
            onChange={(e) => setStartDate(e.target.value)}
            className="bg-transparent text-white focus:outline-none cursor-pointer"
          />
        </div>

        <div className="flex items-center space-x-2 bg-slate-800/80 px-3 py-2 rounded-lg border border-slate-700 text-xs">
          <Calendar className="h-4 w-4 text-slate-400 shrink-0" />
          <span className="text-slate-400">Au :</span>
          <input
            type="date"
            value={endDate}
            onChange={(e) => setEndDate(e.target.value)}
            className="bg-transparent text-white focus:outline-none cursor-pointer"
          />
        </div>

        {(accountFilter || startDate || endDate) && (
          <button
            onClick={() => { setAccountFilter(''); setStartDate(''); setEndDate(''); }}
            className="text-xs text-rose-400 hover:text-rose-300 font-semibold px-2 py-1 cursor-pointer"
          >
            Réinitialiser filtres
          </button>
        )}
      </div>

      {/* Timeline List */}
      <div className="bg-slate-900 rounded-xl border border-slate-800 overflow-hidden">
        <div className="px-5 py-3 border-b border-slate-800 flex items-center justify-between">
          <h2 className="text-xs font-bold text-white uppercase tracking-wider">
            Séquence Chronologique ({events.length} opérations)
          </h2>
          <span className="text-[11px] text-slate-400">
            Trié par ordre croissant d'exécution
          </span>
        </div>

        {loading ? (
          <div className="p-8 text-center text-slate-400 text-xs">Chargement de la chronologie...</div>
        ) : events.length === 0 ? (
          <div className="p-8 text-center text-slate-400 text-xs">
            Aucune opération trouvée pour ce dossier ou selon les filtres sélectionnés.
          </div>
        ) : (
          <div className="divide-y divide-slate-800">
            {events.map((ev) => (
              <div 
                key={ev.transaction_ref}
                className={`p-4 flex flex-col lg:flex-row lg:items-center justify-between gap-4 transition-colors ${
                  ev.is_funds_blocked 
                    ? 'bg-rose-950/20 border-l-4 border-rose-500' 
                    : ev.has_anomaly 
                    ? 'bg-amber-500/5 hover:bg-amber-500/10' 
                    : 'hover:bg-slate-800/40'
                }`}
              >
                {/* Left: Sequence & Timestamp */}
                <div className="flex items-center space-x-3 min-w-[210px]">
                  <span className={`h-7 w-7 rounded-full border text-xs font-bold flex items-center justify-center shrink-0 ${
                    ev.is_funds_blocked 
                      ? 'bg-rose-500/20 border-rose-500 text-rose-400' 
                      : 'bg-slate-800 border-slate-700 text-cyan-400'
                  }`}>
                    {ev.sequence_number}
                  </span>
                  <div>
                    <div className="flex items-center space-x-1.5">
                      <p className="text-xs font-bold text-white font-mono">{ev.transaction_ref}</p>
                      {ev.is_funds_blocked && (
                        <span className="px-1.5 py-0.2 rounded text-[9px] font-black bg-rose-500 text-white tracking-wider">
                          FONDS GELÉS
                        </span>
                      )}
                    </div>
                    <p className="text-[11px] text-slate-400 flex items-center space-x-1 mt-0.5">
                      <Clock className="h-3 w-3 text-slate-400" />
                      <span>{ev.timestamp.replace('T', ' ')}</span>
                    </p>
                  </div>
                </div>

                {/* Center: Funds Flow Pathway */}
                <div className="flex-1 flex items-center space-x-3">
                  <div className="bg-slate-800 px-3 py-1.5 rounded-lg border border-slate-700 text-xs text-slate-300 font-mono">
                    {ev.sender_account}
                  </div>
                  <div className="flex flex-col items-center">
                    <span className={`text-[11px] font-bold mb-0.5 ${ev.is_funds_blocked ? 'text-rose-400 line-through' : 'text-cyan-400'}`}>
                      {ev.amount.toLocaleString()} {ev.currency}
                    </span>
                    <ArrowRight className="h-4 w-4 text-slate-400" />
                  </div>
                  <div className="bg-slate-800 px-3 py-1.5 rounded-lg border border-slate-700 text-xs text-slate-300 font-mono">
                    {ev.receiver_account}
                  </div>
                </div>

                {/* Right: Actions & Status */}
                <div className="flex items-center space-x-3 min-w-[280px] justify-end">
                  {/* Status Indicator */}
                  {ev.is_funds_blocked ? (
                    <div className="text-right">
                      <span className="inline-flex items-center space-x-1 px-2.5 py-1 rounded text-[11px] font-bold bg-rose-500/20 text-rose-400 border border-rose-500/30">
                        <Lock className="h-3.5 w-3.5" />
                        <span>GELÉ PAR AUDITEUR</span>
                      </span>
                      {ev.block_reason && (
                        <p className="text-[10px] text-rose-300/80 mt-1 truncate max-w-[170px]" title={ev.block_reason}>
                          {ev.block_reason}
                        </p>
                      )}
                    </div>
                  ) : ev.has_anomaly ? (
                    <div className="text-right">
                      <span className="inline-flex items-center space-x-1 px-2.5 py-1 rounded text-[11px] font-bold bg-amber-500/20 text-amber-400 border border-amber-500/30">
                        <AlertTriangle className="h-3.5 w-3.5" />
                        <span>SIGNAL DÉTECTÉ</span>
                      </span>
                      {ev.anomaly_type && (
                        <p className="text-[10px] text-amber-300/80 mt-1 truncate max-w-[170px]">
                          {ev.anomaly_type}
                        </p>
                      )}
                    </div>
                  ) : (
                    <span className="inline-flex items-center space-x-1 px-2.5 py-1 rounded text-[11px] font-semibold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                      <CheckCircle2 className="h-3.5 w-3.5" />
                      <span>ENREGISTRÉE</span>
                    </span>
                  )}

                  {/* Bouton d'action Gel / Déblocage */}
                  {ev.is_funds_blocked ? (
                    <button
                      onClick={() => handleToggleBlock(ev, false)}
                      disabled={isBlocking}
                      className="flex items-center space-x-1 px-2.5 py-1 bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-semibold rounded-lg border border-slate-700 transition-colors cursor-pointer"
                      title="Débloquer les fonds de cette transaction"
                    >
                      <Unlock className="h-3.5 w-3.5 text-emerald-400" />
                      <span>Débloquer</span>
                    </button>
                  ) : (
                    <button
                      onClick={() => setSelectedTxForBlock(ev)}
                      disabled={isBlocking}
                      className="flex items-center space-x-1 px-2.5 py-1 bg-rose-600/20 hover:bg-rose-600/30 text-rose-300 hover:text-white text-xs font-bold rounded-lg border border-rose-500/40 transition-colors cursor-pointer"
                      title="Geler les fonds de cette transaction"
                    >
                      <Lock className="h-3.5 w-3.5 text-rose-400" />
                      <span>Bloquer Fonds</span>
                    </button>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Modale de Confirmation de Gel des Fonds */}
      {selectedTxForBlock && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/75 backdrop-blur-sm p-4">
          <div className="bg-slate-900 border border-slate-800 rounded-xl p-6 max-w-md w-full shadow-2xl space-y-4">
            <div className="flex items-center space-x-2 text-rose-400">
              <ShieldAlert className="h-6 w-6" />
              <h3 className="text-base font-bold text-white">Gel Conservatoire des Fonds</h3>
            </div>

            <p className="text-xs text-slate-300 leading-relaxed">
              Vous êtes sur le point de bloquer les fonds associés à la transaction <b className="text-white font-mono">{selectedTxForBlock.transaction_ref}</b> pour un montant de <b className="text-rose-400">{selectedTxForBlock.amount.toLocaleString()} XOF</b>.
            </p>

            <div>
              <label className="text-xs font-semibold text-slate-300 block mb-1">Motif réglementaire du gel *</label>
              <textarea
                rows="3"
                value={blockReason}
                onChange={(e) => setBlockReason(e.target.value)}
                placeholder="Préciser le motif : discordance de reçu, compte intermédiaire suspect, alerte CENTIF..."
                className="w-full bg-slate-800 border border-slate-700 rounded-lg p-2.5 text-xs text-white focus:outline-none focus:border-rose-500"
              />
            </div>

            <div className="p-3 bg-amber-500/10 border border-amber-500/30 rounded-lg text-[11px] text-amber-300">
              <b>Garantie Déontologique :</b> Cette mesure conservatoire empêche la fuite des capitaux vers d'autres comptes pendant la durée des vérifications contradictoires.
            </div>

            <div className="flex justify-end space-x-2 pt-2">
              <button
                type="button"
                onClick={() => setSelectedTxForBlock(null)}
                className="px-3 py-1.5 bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-semibold rounded-lg cursor-pointer"
              >
                Annuler
              </button>
              <button
                type="button"
                disabled={isBlocking || !blockReason.trim()}
                onClick={() => handleToggleBlock(selectedTxForBlock, true)}
                className="px-4 py-1.5 bg-rose-600 hover:bg-rose-500 text-white text-xs font-bold rounded-lg disabled:opacity-50 cursor-pointer flex items-center space-x-1.5"
              >
                <Lock className="h-3.5 w-3.5" />
                <span>{isBlocking ? 'Blocage en cours...' : 'Confirmer le Gel des Fonds'}</span>
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
