import React, { useEffect, useState } from 'react';
import { 
  ShieldAlert, Activity, FileText, Network, ScanText, 
  Cpu, Server, CheckCircle2, ChevronRight, FolderOpen, AlertCircle,
  LogOut, User, GitFork, Clock
} from 'lucide-react';
import { api } from '../services/api';

export default function Navbar({ activePage, setActivePage, activeInvestigation, investigations, onSelectInvestigation, currentUser, onLogout }) {
  const [gpuInfo, setGpuInfo] = useState(null);

  useEffect(() => {
    api.getGpuInfo()
      .then(info => setGpuInfo(info))
      .catch(() => setGpuInfo({ cuda_available: false, device_name: "CPU Native" }));
  }, []);

  const navItems = [
    { id: 'dashboard', label: '1. Vue globale', icon: Activity },
    { id: 'surveillance', label: '2. Surveillance & Chronologie', icon: Clock },
    { id: 'networks', label: '3. Réseaux financiers (Story Engine)', icon: GitFork },
    { id: 'kpayotrace', label: '4. Vérification documentaire', icon: ScanText },
    { id: 'investigations', label: '5. Investigations & Dossiers', icon: FolderOpen },
    { id: 'reports', label: '6. Rapports d\'audit', icon: FileText },
  ];

  return (
    <header className="border-b border-slate-800 bg-[#0B1220]/95 backdrop-blur sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Logo & Platform Name */}
          <div className="flex items-center space-x-3 cursor-pointer" onClick={() => setActivePage('dashboard')}>
            <div className="h-10 w-10 rounded-xl bg-gradient-to-tr from-blue-600 to-cyan-500 flex items-center justify-center shadow-lg shadow-blue-500/20">
              <ShieldAlert className="h-6 w-6 text-white" />
            </div>
            <div>
              <div className="flex items-center space-x-2">
                <span className="font-extrabold text-xl tracking-wider text-white">FLUXORA</span>
                <span className="text-xs px-2 py-0.5 rounded-full bg-cyan-500/20 text-cyan-400 font-bold border border-cyan-500/30">AI</span>
              </div>
              <p className="text-[10px] text-slate-400 font-medium">Financial Investigation Platform • GPU Challenge 2026</p>
            </div>
          </div>

          {/* Active Investigation Selector */}
          <div className="hidden md:flex items-center space-x-2 bg-slate-900/80 px-3 py-1.5 rounded-lg border border-slate-800">
            <span className="text-xs text-slate-400">Dossier actif :</span>
            <select 
              value={activeInvestigation?.id || ''} 
              onChange={(e) => {
                const found = investigations.find(inv => inv.id === e.target.value);
                if (found) onSelectInvestigation(found);
              }}
              className="bg-transparent text-xs font-semibold text-blue-400 focus:outline-none cursor-pointer max-w-[220px] truncate"
            >
              {investigations.length === 0 ? (
                <option value="">Aucun dossier créé</option>
              ) : (
                investigations.map(inv => (
                  <option key={inv.id} value={inv.id} className="bg-slate-900 text-white">
                    {inv.title} ({inv.status})
                  </option>
                ))
              )}
            </select>
          </div>

          {/* Right section: Hardware status & User Profile */}
          <div className="flex items-center space-x-3">
            {/* Hardware & GPU status pill */}
            <div className={`hidden sm:flex items-center space-x-1.5 px-3 py-1 rounded-full text-xs font-medium border ${
              gpuInfo?.cuda_available 
                ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/30'
                : 'bg-blue-500/10 text-blue-300 border-blue-500/20'
            }`}>
              <Cpu className="h-3.5 w-3.5" />
              <span>{gpuInfo?.cuda_available ? `CUDA: ${gpuInfo.device_name}` : `Mode: CPU Natif (${gpuInfo?.processor || 'x86_64'})`}</span>
            </div>

            {/* Logged in User Profile */}
            {currentUser && (
              <div className="flex items-center space-x-2 pl-2 border-l border-slate-800">
                <div className="h-8 w-8 rounded-full bg-gradient-to-tr from-cyan-500 to-blue-600 flex items-center justify-center font-bold text-white text-xs shadow-inner">
                  {currentUser.firstName?.[0] || currentUser.name?.[0] || 'U'}
                  {currentUser.lastName?.[0] || ''}
                </div>
                <div className="hidden lg:block text-left">
                  <p className="text-xs font-bold text-white leading-tight">
                    {currentUser.firstName} {currentUser.lastName}
                  </p>
                  <p className="text-[10px] text-cyan-400 leading-tight truncate max-w-[140px]">
                    {currentUser.role || 'Analyste Financier'}
                  </p>
                </div>
                {onLogout && (
                  <button
                    onClick={onLogout}
                    title="Se déconnecter"
                    className="p-1.5 text-slate-400 hover:text-red-400 hover:bg-slate-800/80 rounded-lg transition-colors ml-1"
                  >
                    <LogOut className="h-4 w-4" />
                  </button>
                )}
              </div>
            )}
          </div>
        </div>

        {/* Navigation Tabs (Conformes aux 6 points demandés) */}
        <nav className="flex space-x-1 border-t border-slate-800/80 py-1 overflow-x-auto">
          {navItems.map((item) => {
            const Icon = item.icon;
            const isActive = activePage === item.id;
            return (
              <button
                key={item.id}
                onClick={() => setActivePage(item.id)}
                className={`flex items-center space-x-2 px-3 py-2 rounded-lg text-xs font-semibold transition-all whitespace-nowrap ${
                  isActive
                    ? 'bg-blue-600 text-white shadow-md shadow-blue-600/30'
                    : 'text-slate-400 hover:text-white hover:bg-slate-800/60'
                }`}
              >
                <Icon className={`h-4 w-4 ${isActive ? 'text-white' : 'text-slate-400'}`} />
                <span>{item.label}</span>
              </button>
            );
          })}
        </nav>
      </div>
    </header>
  );
}
