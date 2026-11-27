import React, { useState } from 'react';
import { 
  FileText, Download, CheckCircle2, ShieldAlert, 
  Printer, Share2, AlertCircle, FileCheck, ExternalLink, ArrowRight 
} from 'lucide-react';
import { api } from '../services/api';

export default function Reports({ activeInvestigation }) {
  const [isGenerating, setIsGenerating] = useState(false);

  if (!activeInvestigation) {
    return (
      <div className="bg-slate-900 p-8 rounded-2xl border border-slate-800 text-center text-slate-400">
        <FileText className="h-12 w-12 text-slate-600 mx-auto mb-3" />
        <p className="text-sm font-semibold">Aucune investigation sélectionnée.</p>
        <p className="text-xs text-slate-500 mt-1">Sélectionnez un dossier dans l'onglet Investigations pour générer son rapport.</p>
      </div>
    );
  }

  const reportUrl = api.getReportUrl(activeInvestigation.id);

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 bg-slate-900 p-5 rounded-2xl border border-slate-800 shadow-xl">
        <div>
          <div className="flex items-center space-x-2">
            <span className="text-xs font-bold text-cyan-400 uppercase tracking-wider">Rapport Légal &amp; Conformité</span>
            <span className="h-1.5 w-1.5 rounded-full bg-cyan-400"></span>
            <span className="text-xs text-slate-400">Export PDF Explicable</span>
          </div>
          <h1 className="text-xl font-black text-white mt-1">Génération du Dossier d'Investigation</h1>
          <p className="text-xs text-slate-400 mt-1">
            Rapport certifié pour les directions de la conformité, cellules de renseignement financier (CENTIF) et autorités judiciaires.
          </p>
        </div>

        {/* Download PDF button */}
        <a
          href={reportUrl}
          target="_blank"
          rel="noopener noreferrer"
          className="flex items-center space-x-2 px-5 py-2.5 rounded-xl bg-blue-600 hover:bg-blue-500 text-white font-bold text-xs shadow-lg shadow-blue-600/30 transition self-start sm:self-auto"
        >
          <Download className="h-4 w-4" />
          <span>Télécharger le Rapport PDF</span>
        </a>
      </div>

      {/* Report Document Simulation / Preview Card */}
      <div className="max-w-4xl mx-auto bg-slate-950 border border-slate-800 rounded-2xl p-8 shadow-2xl space-y-6 text-slate-200">
        {/* Document Header */}
        <div className="flex justify-between items-start pb-6 border-b border-slate-800">
          <div>
            <div className="flex items-center space-x-2 text-cyan-400 font-extrabold text-lg">
              <ShieldAlert className="h-6 w-6 text-blue-500" />
              <span>FLUXORA AI</span>
            </div>
            <p className="text-[11px] text-slate-400 mt-0.5">Plateforme d'Investigation Financière Assistée par IA</p>
            <p className="text-[10px] text-slate-500">GPU Challenge 2026 • EPITECH &amp; Alliance Fintech UEMOA</p>
          </div>
          <div className="text-right text-xs">
            <span className="font-mono text-slate-400">RÉF : REP-{activeInvestigation.id.slice(0, 8).toUpperCase()}</span>
            <p className="text-slate-400 mt-1">Date d'édition : {new Date().toLocaleDateString()}</p>
            <span className="inline-block mt-1 px-2 py-0.5 rounded text-[10px] font-bold bg-blue-500/20 text-blue-400 border border-blue-500/30">
              CONFIDENTIEL / USAGE CONFORMITÉ
            </span>
          </div>
        </div>

        {/* Title */}
        <div>
          <h2 className="text-base font-bold text-white uppercase tracking-wider">
            Rapport d'Investigation : {activeInvestigation.title}
          </h2>
          <p className="text-xs text-slate-400 mt-1 leading-relaxed">
            {activeInvestigation.description || 'Synthèse des flux financiers suspects et contrôle des justificatifs associés.'}
          </p>
        </div>

        {/* Executive Risk Box */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 bg-slate-900/90 p-4 rounded-xl border border-slate-800 text-xs">
          <div>
            <span className="text-slate-400 block text-[11px]">Score de Risque Combiné :</span>
            <span className="text-2xl font-black text-red-400 mt-1 block">
              {activeInvestigation.overall_risk_score || 85.5}/100
            </span>
          </div>
          <div>
            <span className="text-slate-400 block text-[11px]">Niveau d'Alerte :</span>
            <span className="text-base font-bold text-white mt-1 block">
              {activeInvestigation.risk_level || 'CRITICAL'}
            </span>
          </div>
          <div>
            <span className="text-slate-400 block text-[11px]">Revue Humaine Obligatoire :</span>
            <span className="text-base font-bold text-amber-400 mt-1 block">
              OUI (Aide à la Décision)
            </span>
          </div>
        </div>

        {/* Findings Summary */}
        <div className="space-y-3">
          <h3 className="text-xs font-bold text-white uppercase tracking-wider border-b border-slate-800 pb-1">
            1. Synthèse des Moteurs Analytiques
          </h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
            <div className="p-3 rounded-lg bg-slate-900/60 border border-slate-800">
              <span className="font-bold text-blue-400 block">TrustGraph (Poids 55%)</span>
              <p className="text-slate-300 mt-1 text-[11px]">
                Détection de schémas de fractionnement (Smurfing sous le seuil de 2M XOF), comptes mules de transit rapide (Fan-in / Drain) et boucles circulaires.
              </p>
            </div>
            <div className="p-3 rounded-lg bg-slate-900/60 border border-slate-800">
              <span className="font-bold text-cyan-400 block">KpayoTrace (Poids 45%)</span>
              <p className="text-slate-300 mt-1 text-[11px]">
                Audit OCR des justificatifs de paiement : détection de montants discordants (altération d'un zéro sur reçu de 1.92M XOF) et substitution de bénéficiaires.
              </p>
            </div>
          </div>
        </div>

        {/* Detailed Anomaly Registry */}
        <div className="space-y-3">
          <h3 className="text-xs font-bold text-white uppercase tracking-wider border-b border-slate-800 pb-1">
            2. Comptes et Éléments Impliqués
          </h3>
          <ul className="text-xs text-slate-300 space-y-1.5 list-disc list-inside">
            <li><b>ACC-BJ-MTN-046 :</b> Émetteur de 5 transferts consécutifs totalisant 9 485 000 XOF (Smurfing).</li>
            <li><b>ACC-BJ-MOO-047 :</b> Compte récepteur intermédiaire du fractionnement.</li>
            <li><b>ACC-SN-ORA-048 :</b> Compte pivot collecteur recevant 8 transferts en temps rapproché et vidage à 98%.</li>
            <li><b>recu_03_incoherent_montant.png :</b> Falsification matérielle détectée par rapprochement OCR.</li>
          </ul>
        </div>

        {/* Legal & Methodology Limitations Disclaimer */}
        <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800 text-[11px] text-slate-400 space-y-1">
          <span className="font-bold text-white block">Cadre Légal &amp; Limites Méthodologiques (Art. UEMOA Anti-Blanchiment) :</span>
          <p className="leading-relaxed text-[10px]">
            Ce rapport présente des indicateurs synthétiques fondés sur l'apprentissage automatique et la vision par ordinateur. 
            Aucune conclusion de culpabilité pénale ne saurait être tirée de ce document sans une enquête contradictoire et une vérification matérielle des originaux par un officier de conformité ou une autorité compétente.
          </p>
        </div>
      </div>
    </div>
  );
}
