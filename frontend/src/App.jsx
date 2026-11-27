import React, { useState, useEffect } from 'react';
import Navbar from './components/Navbar';
import Dashboard from './pages/Dashboard';
import Surveillance from './pages/Surveillance';
import TrustGraphExplorer from './pages/TrustGraphExplorer';
import KpayoTrace from './pages/KpayoTrace';
import Investigations from './pages/Investigations';
import Reports from './pages/Reports';
import Auth from './pages/Auth';
import { api } from './services/api';

export default function App() {
  const [currentUser, setCurrentUser] = useState(() => {
    try {
      const saved = localStorage.getItem('fluxora_user') || localStorage.getItem('trusttrace_user');
      return saved ? JSON.parse(saved) : null;
    } catch {
      return null;
    }
  });

  const [activePage, setActivePage] = useState('dashboard');
  const [investigations, setInvestigations] = useState([]);
  const [activeInvestigation, setActiveInvestigation] = useState(null);
  const [loading, setLoading] = useState(true);

  const handleLogin = (user) => {
    localStorage.setItem('fluxora_user', JSON.stringify(user));
    setCurrentUser(user);
  };

  const handleLogout = () => {
    localStorage.removeItem('fluxora_user');
    localStorage.removeItem('trusttrace_user');
    setCurrentUser(null);
    setActivePage('dashboard');
  };

  // Fetch investigations
  const loadInvestigations = async () => {
    try {
      const data = await api.getInvestigations();
      setInvestigations(data);
      if (data.length > 0 && !activeInvestigation) {
        setActiveInvestigation(data[0]);
      } else if (data.length > 0 && activeInvestigation) {
        // Refresh active investigation metadata
        const updated = data.find(i => i.id === activeInvestigation.id);
        if (updated) setActiveInvestigation(updated);
      }
    } catch (err) {
      console.error("Erreur de chargement des investigations:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadInvestigations();
  }, []);

  // Si l'analyste n'est pas authentifié, afficher la page d'authentification
  if (!currentUser) {
    return <Auth onLogin={handleLogin} />;
  }

  return (
    <div className="min-h-screen bg-[#070D18] text-slate-100 flex flex-col font-sans selection:bg-blue-600 selection:text-white">
      {/* Barre de navigation globale */}
      <Navbar
        activePage={activePage}
        setActivePage={setActivePage}
        activeInvestigation={activeInvestigation}
        investigations={investigations}
        onSelectInvestigation={(inv) => setActiveInvestigation(inv)}
        currentUser={currentUser}
        onLogout={handleLogout}
      />

      {/* Contenu principal selon l'onglet actif (6 onglets demandés) */}
      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-6">
        {activePage === 'dashboard' && (
          <Dashboard
            investigations={investigations}
            activeInvestigation={activeInvestigation}
            onSelectInvestigation={(inv) => setActiveInvestigation(inv)}
            setActivePage={setActivePage}
            onRefresh={loadInvestigations}
          />
        )}

        {activePage === 'surveillance' && (
          <Surveillance
            activeInvestigation={activeInvestigation}
            setActivePage={setActivePage}
          />
        )}

        {activePage === 'networks' && (
          <TrustGraphExplorer
            activeInvestigation={activeInvestigation}
          />
        )}

        {activePage === 'kpayotrace' && (
          <KpayoTrace
            activeInvestigation={activeInvestigation}
            onRefresh={loadInvestigations}
          />
        )}

        {activePage === 'investigations' && (
          <Investigations
            investigations={investigations}
            activeInvestigation={activeInvestigation}
            onSelectInvestigation={(inv) => setActiveInvestigation(inv)}
            onRefresh={loadInvestigations}
            setActivePage={setActivePage}
          />
        )}

        {activePage === 'reports' && (
          <Reports
            activeInvestigation={activeInvestigation}
            investigations={investigations}
            onSelectInvestigation={(inv) => setActiveInvestigation(inv)}
          />
        )}
      </main>

      {/* Footer Institutionnel */}
      <footer className="border-t border-slate-800/80 bg-[#0B1220] py-4 text-center text-xs text-slate-500">
        <p>
          FLUXORA AI — Développé par l'équipe CIPHER'S pour le GPU Challenge 2026 • 
          EPITECH Bénin & Alliance FinTech UEMOA • Plateforme d'Intelligence Financière
        </p>
      </footer>
    </div>
  );
}
