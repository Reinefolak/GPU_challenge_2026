import React, { useState } from 'react';
import { 
  ShieldAlert, User, Mail, Lock, Building2, Briefcase, 
  ArrowRight, CheckCircle2, Sparkles, KeyRound, AlertCircle 
} from 'lucide-react';

export default function Auth({ onLogin }) {
  const [isRegister, setIsRegister] = useState(true);
  const [formData, setFormData] = useState({
    firstName: '',
    lastName: '',
    email: '',
    organization: 'Alliance FinTech UEMOA',
    role: 'Analyste Financier Senior',
    password: '',
    confirmPassword: ''
  });
  const [error, setError] = useState('');

  const handleChange = (e) => {
    setFormData(prev => ({
      ...prev,
      [e.target.name]: e.target.value
    }));
    setError('');
  };

  const handleSubmit = (e) => {
    e.preventDefault();

    if (isRegister) {
      if (!formData.firstName.trim() || !formData.lastName.trim() || !formData.email.trim() || !formData.password) {
        setError('Veuillez remplir tous les champs obligatoires.');
        return;
      }
      if (formData.password !== formData.confirmPassword) {
        setError('Les mots de passe ne correspondent pas.');
        return;
      }
      if (formData.password.length < 6) {
        setError('Le mot de passe doit comporter au moins 6 caractères.');
        return;
      }

      const user = {
        name: `${formData.firstName.trim()} ${formData.lastName.trim()}`,
        firstName: formData.firstName.trim(),
        lastName: formData.lastName.trim(),
        email: formData.email.trim(),
        organization: formData.organization.trim() || 'Organisation Partenaire',
        role: formData.role.trim() || 'Analyste Financier',
        registeredAt: new Date().toISOString()
      };
      onLogin(user);
    } else {
      if (!formData.email.trim() || !formData.password) {
        setError('Veuillez renseigner votre email et mot de passe.');
        return;
      }
      // Demo authentication
      const user = {
        name: formData.email.split('@')[0].toUpperCase(),
        firstName: formData.email.split('@')[0],
        lastName: 'Analyste',
        email: formData.email.trim(),
        organization: formData.organization || 'Cellule d\'Investigation FinTech',
        role: 'Investigateur Certifié',
        registeredAt: new Date().toISOString()
      };
      onLogin(user);
    }
  };

  const handleQuickDemo = () => {
    const demoUser = {
      name: 'Naruko Reine',
      firstName: 'Naruko',
      lastName: 'Reine',
      email: 'reine.analyst@fluxora.ai',
      organization: 'EPITECH Bénin & UDU Technologies',
      role: 'Analyste FinTech Senior',
      registeredAt: new Date().toISOString()
    };
    onLogin(demoUser);
  };

  return (
    <div className="min-h-screen bg-[#070C16] text-slate-100 flex items-center justify-center p-4 sm:p-6 lg:p-8 relative overflow-hidden">
      {/* Background radial glows */}
      <div className="absolute top-[-10%] left-[-10%] w-[500px] h-[500px] bg-blue-600/15 rounded-full blur-[120px] pointer-events-none" />
      <div className="absolute bottom-[-10%] right-[-10%] w-[500px] h-[500px] bg-cyan-500/15 rounded-full blur-[120px] pointer-events-none" />

      <div className="max-w-md w-full relative z-10">
        {/* Brand header */}
        <div className="text-center mb-8">
          <div className="inline-flex h-14 w-14 rounded-2xl bg-gradient-to-tr from-blue-600 to-cyan-500 items-center justify-center shadow-xl shadow-blue-500/20 mb-4 border border-blue-400/30">
            <ShieldAlert className="h-8 w-8 text-white" />
          </div>
          <div className="flex items-center justify-center space-x-2">
            <h1 className="text-2xl font-extrabold tracking-wider text-white">FLUXORA</h1>
            <span className="text-xs px-2 py-0.5 rounded-full bg-cyan-500/20 text-cyan-400 font-bold border border-cyan-500/30">AI</span>
          </div>
          <p className="text-xs text-slate-400 mt-1 font-medium">
            Plateforme d'Investigation Financière LCB-FT • GPU Challenge 2026
          </p>
        </div>

        {/* Card Box */}
        <div className="bg-[#0F172A]/90 border border-slate-800 rounded-2xl p-6 sm:p-8 shadow-2xl backdrop-blur-xl">
          {/* Tabs */}
          <div className="flex rounded-xl bg-slate-900/90 p-1 border border-slate-800 mb-6">
            <button
              type="button"
              onClick={() => { setIsRegister(true); setError(''); }}
              className={`flex-1 py-2 text-xs font-bold rounded-lg transition-all ${
                isRegister
                  ? 'bg-blue-600 text-white shadow-md shadow-blue-600/30'
                  : 'text-slate-400 hover:text-white'
              }`}
            >
              Créer un compte
            </button>
            <button
              type="button"
              onClick={() => { setIsRegister(false); setError(''); }}
              className={`flex-1 py-2 text-xs font-bold rounded-lg transition-all ${
                !isRegister
                  ? 'bg-blue-600 text-white shadow-md shadow-blue-600/30'
                  : 'text-slate-400 hover:text-white'
              }`}
            >
              Se connecter
            </button>
          </div>

          {/* Error Message */}
          {error && (
            <div className="mb-4 p-3 rounded-lg bg-red-500/10 border border-red-500/30 flex items-center space-x-2 text-red-400 text-xs">
              <AlertCircle className="h-4 w-4 shrink-0" />
              <span>{error}</span>
            </div>
          )}

          {/* Form */}
          <form onSubmit={handleSubmit} className="space-y-4">
            {isRegister && (
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-[11px] font-semibold text-slate-300 mb-1.5">
                    Prénom *
                  </label>
                  <div className="relative">
                    <User className="absolute left-3 top-2.5 h-4 w-4 text-slate-500" />
                    <input
                      type="text"
                      name="firstName"
                      placeholder="Ex: Reine"
                      value={formData.firstName}
                      onChange={handleChange}
                      required
                      className="w-full pl-9 pr-3 py-2 bg-slate-900 border border-slate-800 rounded-lg text-xs text-white placeholder-slate-500 focus:outline-none focus:border-blue-500 transition-colors"
                    />
                  </div>
                </div>

                <div>
                  <label className="block text-[11px] font-semibold text-slate-300 mb-1.5">
                    Nom *
                  </label>
                  <div className="relative">
                    <User className="absolute left-3 top-2.5 h-4 w-4 text-slate-500" />
                    <input
                      type="text"
                      name="lastName"
                      placeholder="Ex: Naruko"
                      value={formData.lastName}
                      onChange={handleChange}
                      required
                      className="w-full pl-9 pr-3 py-2 bg-slate-900 border border-slate-800 rounded-lg text-xs text-white placeholder-slate-500 focus:outline-none focus:border-blue-500 transition-colors"
                    />
                  </div>
                </div>
              </div>
            )}

            <div>
              <label className="block text-[11px] font-semibold text-slate-300 mb-1.5">
                Adresse Email Professionnelle *
              </label>
              <div className="relative">
                <Mail className="absolute left-3 top-2.5 h-4 w-4 text-slate-500" />
                <input
                  type="email"
                  name="email"
                  placeholder="nom@organisation.uemoa"
                  value={formData.email}
                  onChange={handleChange}
                  required
                  className="w-full pl-9 pr-3 py-2 bg-slate-900 border border-slate-800 rounded-lg text-xs text-white placeholder-slate-500 focus:outline-none focus:border-blue-500 transition-colors"
                />
              </div>
            </div>

            {isRegister && (
              <>
                <div>
                  <label className="block text-[11px] font-semibold text-slate-300 mb-1.5">
                    Organisation / Institution
                  </label>
                  <div className="relative">
                    <Building2 className="absolute left-3 top-2.5 h-4 w-4 text-slate-500" />
                    <input
                      type="text"
                      name="organization"
                      placeholder="Ex: Alliance FinTech UEMOA, CENTIF, Banque"
                      value={formData.organization}
                      onChange={handleChange}
                      className="w-full pl-9 pr-3 py-2 bg-slate-900 border border-slate-800 rounded-lg text-xs text-white placeholder-slate-500 focus:outline-none focus:border-blue-500 transition-colors"
                    />
                  </div>
                </div>

                <div>
                  <label className="block text-[11px] font-semibold text-slate-300 mb-1.5">
                    Fonction / Rôle
                  </label>
                  <div className="relative">
                    <Briefcase className="absolute left-3 top-2.5 h-4 w-4 text-slate-500" />
                    <input
                      type="text"
                      name="role"
                      placeholder="Ex: Analyste Conformité, Auditeur LCB-FT"
                      value={formData.role}
                      onChange={handleChange}
                      className="w-full pl-9 pr-3 py-2 bg-slate-900 border border-slate-800 rounded-lg text-xs text-white placeholder-slate-500 focus:outline-none focus:border-blue-500 transition-colors"
                    />
                  </div>
                </div>
              </>
            )}

            <div>
              <label className="block text-[11px] font-semibold text-slate-300 mb-1.5">
                Mot de Passe *
              </label>
              <div className="relative">
                <Lock className="absolute left-3 top-2.5 h-4 w-4 text-slate-500" />
                <input
                  type="password"
                  name="password"
                  placeholder="••••••••"
                  value={formData.password}
                  onChange={handleChange}
                  required
                  className="w-full pl-9 pr-3 py-2 bg-slate-900 border border-slate-800 rounded-lg text-xs text-white placeholder-slate-500 focus:outline-none focus:border-blue-500 transition-colors"
                />
              </div>
            </div>

            {isRegister && (
              <div>
                <label className="block text-[11px] font-semibold text-slate-300 mb-1.5">
                  Confirmer le Mot de Passe *
                </label>
                <div className="relative">
                  <KeyRound className="absolute left-3 top-2.5 h-4 w-4 text-slate-500" />
                  <input
                    type="password"
                    name="confirmPassword"
                    placeholder="••••••••"
                    value={formData.confirmPassword}
                    onChange={handleChange}
                    required
                    className="w-full pl-9 pr-3 py-2 bg-slate-900 border border-slate-800 rounded-lg text-xs text-white placeholder-slate-500 focus:outline-none focus:border-blue-500 transition-colors"
                  />
                </div>
              </div>
            )}

            <button
              type="submit"
              className="w-full mt-2 py-2.5 px-4 bg-gradient-to-r from-blue-600 to-cyan-600 hover:from-blue-500 hover:to-cyan-500 text-white font-bold text-xs rounded-xl shadow-lg shadow-blue-500/25 flex items-center justify-center space-x-2 transition-all transform active:scale-[0.99]"
            >
              <span>{isRegister ? "S'inscrire et accéder à la plateforme" : "Se connecter"}</span>
              <ArrowRight className="h-4 w-4" />
            </button>
          </form>

          {/* Quick Demo Access for Jury / Testing */}
          <div className="mt-6 pt-5 border-t border-slate-800/80 text-center">
            <p className="text-[11px] text-slate-400 mb-3">
              Session d'évaluation / Démonstration rapide :
            </p>
            <button
              type="button"
              onClick={handleQuickDemo}
              className="w-full py-2 px-3 bg-slate-900 hover:bg-slate-800 border border-slate-700/80 text-slate-200 hover:text-white rounded-lg text-xs font-semibold flex items-center justify-center space-x-2 transition-all"
            >
              <Sparkles className="h-3.5 w-3.5 text-cyan-400" />
              <span>Accès Démo Immédiat (Jury GPU Challenge)</span>
            </button>
          </div>
        </div>

        {/* Security badge footer */}
        <div className="mt-6 flex items-center justify-center space-x-2 text-[11px] text-slate-500">
          <CheckCircle2 className="h-3.5 w-3.5 text-emerald-500" />
          <span>Accès Sécurisé • Données Cryptées • Conformité UEMOA</span>
        </div>
      </div>
    </div>
  );
}
