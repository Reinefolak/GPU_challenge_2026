import React, { useEffect, useRef, useState } from 'react';
import cytoscape from 'cytoscape';
import { 
  Network, Search, Filter, ShieldAlert, ArrowRight, 
  RefreshCw, GitFork, AlertTriangle, CheckCircle2, User, 
  CornerDownRight, CornerUpLeft, Activity, Info
} from 'lucide-react';
import { api } from '../services/api';

export default function TrustGraphExplorer({ activeInvestigation }) {
  const containerRef = useRef(null);
  const cyRef = useRef(null);

  const [graphData, setGraphData] = useState(null);
  const [selectedNodeId, setSelectedNodeId] = useState(null);
  const [accountStory, setAccountStory] = useState(null);
  const [loading, setLoading] = useState(false);
  const [loadingStory, setLoadingStory] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [layoutName, setLayoutName] = useState('cose');

  // Load Graph Data
  const loadGraph = async () => {
    if (!activeInvestigation) return;
    setLoading(true);
    try {
      const data = await api.getGraphData(activeInvestigation.id);
      setGraphData(data);
    } catch (err) {
      console.error("Erreur chargement graphe:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadGraph();
  }, [activeInvestigation]);

  // Load Financial Story for a specific account
  const loadStory = async (accId) => {
    if (!activeInvestigation || !accId) return;
    setLoadingStory(true);
    try {
      const story = await api.getAccountStory(activeInvestigation.id, accId);
      setAccountStory(story);
    } catch (err) {
      console.error("Erreur story engine:", err);
      setAccountStory(null);
    } finally {
      setLoadingStory(false);
    }
  };

  // Initialize and update Cytoscape
  useEffect(() => {
    if (!containerRef.current || !graphData) return;

    const elements = [
      ...graphData.nodes.map(n => ({
        data: {
          id: n.id,
          label: n.id,
          isSuspicious: n.is_suspicious,
          score: n.anomaly_score
        }
      })),
      ...graphData.edges.map(e => ({
        data: {
          id: e.id,
          source: e.source,
          target: e.target,
          amount: e.amount,
          isAnomaly: e.is_anomaly
        }
      }))
    ];

    if (cyRef.current) {
      cyRef.current.destroy();
    }

    cyRef.current = cytoscape({
      container: containerRef.current,
      elements: elements,
      style: [
        {
          selector: 'node',
          style: {
            'label': 'data(label)',
            'color': '#94A3B8',
            'font-size': '10px',
            'background-color': '#1E293B',
            'border-width': 2,
            'border-color': '#334155',
            'width': 28,
            'height': 28,
            'text-valign': 'bottom',
            'text-margin-y': 4
          }
        },
        {
          selector: 'node[?isSuspicious]',
          style: {
            'background-color': '#EF4444',
            'border-color': '#F87171',
            'border-width': 3,
            'color': '#FCA5A5',
            'width': 34,
            'height': 34
          }
        },
        {
          selector: 'node:selected',
          style: {
            'border-color': '#38BDF8',
            'border-width': 4,
            'background-color': '#0284C7',
            'color': '#FFFFFF'
          }
        },
        {
          selector: 'edge',
          style: {
            'width': 1.5,
            'line-color': '#334155',
            'target-arrow-color': '#334155',
            'target-arrow-shape': 'triangle',
            'curve-style': 'bezier',
            'opacity': 0.7
          }
        },
        {
          selector: 'edge[?isAnomaly]',
          style: {
            'line-color': '#F59E0B',
            'target-arrow-color': '#F59E0B',
            'width': 2.5,
            'opacity': 0.9
          }
        }
      ],
      layout: {
        name: layoutName,
        animate: false,
        padding: 20
      }
    });

    cyRef.current.on('tap', 'node', (evt) => {
      const node = evt.target;
      const accId = node.id();
      setSelectedNodeId(accId);
      loadStory(accId);
    });

    // Auto-select first suspicious node or first node
    if (graphData.nodes.length > 0 && !selectedNodeId) {
      const target = graphData.nodes.find(n => n.is_suspicious) || graphData.nodes[0];
      setSelectedNodeId(target.id);
      loadStory(target.id);
    }

  }, [graphData, layoutName]);

  const handleSearch = (e) => {
    e.preventDefault();
    if (!cyRef.current || !searchQuery) return;
    const found = cyRef.current.$(`node[id = "${searchQuery.trim()}"]`);
    if (found.length > 0) {
      cyRef.current.nodes().unselect();
      found.select();
      cyRef.current.animate({ center: { eles: found }, zoom: 1.5 }, { duration: 400 });
      setSelectedNodeId(found.id());
      loadStory(found.id());
    }
  };

  return (
    <div className="space-y-6">
      {/* Top Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 bg-slate-900 p-5 rounded-xl border border-slate-800 shadow-md">
        <div>
          <div className="flex items-center space-x-2 mb-1">
            <span className="text-xs font-bold text-cyan-400 uppercase tracking-wider">Financial Story Engine</span>
            <span className="h-1.5 w-1.5 rounded-full bg-cyan-400"></span>
            <span className="text-xs text-slate-400">Reconstitution Dynamique des Circuits Financiers</span>
          </div>
          <h1 className="text-xl font-black text-white">Traçabilité & Cartographie des Fonds</h1>
        </div>

        <div className="flex items-center space-x-3">
          <form onSubmit={handleSearch} className="flex items-center space-x-2 bg-slate-800 px-3 py-1.5 rounded-lg border border-slate-700 text-xs">
            <Search className="h-3.5 w-3.5 text-slate-400" />
            <input
              type="text"
              placeholder="Rechercher un compte..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="bg-transparent text-white focus:outline-none placeholder:text-slate-500 w-36"
            />
          </form>

          <button
            onClick={loadGraph}
            className="p-2 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-lg transition-colors border border-slate-700"
            title="Actualiser le graphe"
          >
            <RefreshCw className="h-4 w-4" />
          </button>
        </div>
      </div>

      {/* Main Grid: Cytoscape Visualizer on Left, Financial Story Panel on Right */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left: Graph Canvas */}
        <div className="lg:col-span-2 bg-slate-900 rounded-xl border border-slate-800 p-4 flex flex-col h-[650px] relative">
          <div className="flex items-center justify-between mb-3 z-10">
            <div className="flex items-center space-x-3 text-xs">
              <span className="text-slate-400">Comptes : <b className="text-white">{graphData?.nodes.length || 0}</b></span>
              <span className="text-slate-400">Transferts : <b className="text-white">{graphData?.edges.length || 0}</b></span>
            </div>

            <div className="flex items-center space-x-2">
              <span className="text-xs text-slate-400">Disposition :</span>
              <select
                value={layoutName}
                onChange={(e) => setLayoutName(e.target.value)}
                className="bg-slate-800 text-xs text-white px-2 py-1 rounded border border-slate-700 focus:outline-none"
              >
                <option value="cose">Force-Directed (Cose)</option>
                <option value="concentric">Concentrique</option>
                <option value="breadthfirst">Hiérarchique</option>
                <option value="circle">Circulaire</option>
              </select>
            </div>
          </div>

          <div ref={containerRef} className="flex-1 w-full bg-[#070D18] rounded-lg border border-slate-800/80" />

          {/* Graph Legend */}
          <div className="mt-3 flex flex-wrap items-center gap-4 text-[11px] text-slate-400 bg-slate-950/60 p-2.5 rounded-lg border border-slate-800/60">
            <span className="font-semibold text-slate-300">Légende :</span>
            <span className="flex items-center space-x-1.5">
              <span className="h-3 w-3 rounded-full bg-slate-700 border border-slate-500"></span>
              <span>Compte sain</span>
            </span>
            <span className="flex items-center space-x-1.5">
              <span className="h-3 w-3 rounded-full bg-red-500 border border-red-300"></span>
              <span>Compte signalé (Signal Anormal)</span>
            </span>
            <span className="flex items-center space-x-1.5">
              <span className="h-3 w-3 rounded-full bg-sky-500 border border-sky-300"></span>
              <span>Compte sélectionné</span>
            </span>
            <span className="flex items-center space-x-1.5">
              <span className="h-0.5 w-4 bg-amber-400"></span>
              <span>Transfert inhabituel</span>
            </span>
          </div>
        </div>

        {/* Right: Story Engine Narrative for Selected Account */}
        <div className="bg-slate-900 rounded-xl border border-slate-800 p-5 flex flex-col h-[650px] overflow-hidden">
          <div className="flex items-center space-x-2 border-b border-slate-800 pb-3 mb-4">
            <GitFork className="h-5 w-5 text-cyan-400" />
            <div>
              <h2 className="text-sm font-bold text-white uppercase tracking-wider">Parcours du Compte</h2>
              <p className="text-[10px] text-slate-400">Rôle identifié dans le circuit</p>
            </div>
          </div>

          {loadingStory ? (
            <div className="flex-1 flex items-center justify-center text-xs text-slate-400">
              Analyse du parcours financier...
            </div>
          ) : !accountStory ? (
            <div className="flex-1 flex items-center justify-center text-xs text-slate-400 text-center p-4">
              Sélectionnez un compte sur le graphe pour reconstituer l'origine et la destination de ses fonds.
            </div>
          ) : (
            <div className="flex-1 overflow-y-auto space-y-4 pr-1">
              {/* Account Role Badge */}
              <div className="bg-slate-800/70 p-3.5 rounded-xl border border-slate-700">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-xs font-mono font-bold text-white">{accountStory.account_id}</span>
                  <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                    accountStory.role === 'INTERMEDIARY' 
                      ? 'bg-amber-500/20 text-amber-400 border border-amber-500/30'
                      : accountStory.role === 'EMITTER'
                      ? 'bg-blue-500/20 text-blue-400 border border-blue-500/30'
                      : 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/30'
                  }`}>
                    {accountStory.role_description}
                  </span>
                </div>

                {/* Flow Metrics */}
                <div className="grid grid-cols-2 gap-2 text-[11px] pt-2 border-t border-slate-700/60">
                  <div>
                    <span className="text-slate-400">Total Reçu (In) :</span>
                    <p className="text-emerald-400 font-bold">{accountStory.metrics.total_in.toLocaleString()} XOF</p>
                  </div>
                  <div>
                    <span className="text-slate-400">Total Envoyé (Out) :</span>
                    <p className="text-rose-400 font-bold">{accountStory.metrics.total_out.toLocaleString()} XOF</p>
                  </div>
                </div>

                {accountStory.role === 'INTERMEDIARY' && (
                  <div className="mt-2 pt-2 border-t border-slate-700/60 text-[11px] flex justify-between items-center">
                    <span className="text-slate-400">Taux de redistribution :</span>
                    <span className="font-bold text-amber-400">{accountStory.metrics.pass_through_ratio}%</span>
                  </div>
                )}
              </div>

              {/* Inbound Transfers (Origine des fonds) */}
              <div>
                <h3 className="text-xs font-bold text-slate-300 uppercase tracking-wider flex items-center space-x-1.5 mb-2">
                  <CornerDownRight className="h-3.5 w-3.5 text-emerald-400" />
                  <span>Provenance des fonds ({accountStory.inbound_transfers.length})</span>
                </h3>

                {accountStory.inbound_transfers.length === 0 ? (
                  <p className="text-[11px] text-slate-500 italic p-2 bg-slate-950/40 rounded">Aucun versement amont (Compte émetteur source).</p>
                ) : (
                  <div className="space-y-1.5">
                    {accountStory.inbound_transfers.map((tx) => (
                      <div key={tx.transaction_ref} className="p-2 bg-slate-950/60 rounded border border-slate-800 text-[11px]">
                        <div className="flex justify-between items-center">
                          <span className="font-mono text-slate-300">{tx.sender}</span>
                          <span className="font-bold text-emerald-400">+{tx.amount.toLocaleString()} XOF</span>
                        </div>
                        <p className="text-[10px] text-slate-500 mt-0.5">{tx.timestamp.replace('T', ' ')} • {tx.transaction_ref}</p>
                      </div>
                    ))}
                  </div>
                )}
              </div>

              {/* Outbound Transfers (Destination des fonds) */}
              <div>
                <h3 className="text-xs font-bold text-slate-300 uppercase tracking-wider flex items-center space-x-1.5 mb-2">
                  <CornerUpLeft className="h-3.5 w-3.5 text-rose-400" />
                  <span>Destination des fonds ({accountStory.outbound_transfers.length})</span>
                </h3>

                {accountStory.outbound_transfers.length === 0 ? (
                  <p className="text-[11px] text-slate-500 italic p-2 bg-slate-950/40 rounded">Aucun transfert aval (Compte bénéficiaire final).</p>
                ) : (
                  <div className="space-y-1.5">
                    {accountStory.outbound_transfers.map((tx) => (
                      <div key={tx.transaction_ref} className="p-2 bg-slate-950/60 rounded border border-slate-800 text-[11px]">
                        <div className="flex justify-between items-center">
                          <span className="font-mono text-slate-300">{tx.receiver}</span>
                          <span className="font-bold text-rose-400">-{tx.amount.toLocaleString()} XOF</span>
                        </div>
                        <p className="text-[10px] text-slate-500 mt-0.5">{tx.timestamp.replace('T', ' ')} • {tx.transaction_ref}</p>
                      </div>
                    ))}
                  </div>
                )}
              </div>

              {/* Anomalies associées au circuit */}
              {accountStory.anomalies && accountStory.anomalies.length > 0 && (
                <div className="pt-2">
                  <h3 className="text-xs font-bold text-amber-400 uppercase tracking-wider flex items-center space-x-1.5 mb-2">
                    <AlertTriangle className="h-3.5 w-3.5" />
                    <span>Signaux Associés à ce Compte</span>
                  </h3>
                  <div className="space-y-1.5">
                    {accountStory.anomalies.map((ano, idx) => (
                      <div key={idx} className="p-2 bg-amber-500/10 border border-amber-500/30 rounded text-[11px] text-amber-300">
                        <p className="font-bold">{ano.anomaly_type}</p>
                        <p className="text-[10px] text-amber-200/80 mt-0.5">{ano.explanation}</p>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
