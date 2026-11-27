const API_BASE = '/api';

export const api = {
  // System & Overview
  getHealth: async () => {
    const res = await fetch(`${API_BASE}/health`);
    return res.json();
  },
  getGpuInfo: async () => {
    const res = await fetch(`${API_BASE}/system/gpu`);
    return res.json();
  },
  getOverview: async () => {
    const res = await fetch(`${API_BASE}/overview`);
    return res.json();
  },

  // Investigations
  getInvestigations: async () => {
    const res = await fetch(`${API_BASE}/investigations`);
    return res.json();
  },
  getInvestigation: async (id) => {
    const res = await fetch(`${API_BASE}/investigations/${id}`);
    return res.json();
  },
  createInvestigation: async (title, description) => {
    const res = await fetch(`${API_BASE}/investigations`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ title, description })
    });
    return res.json();
  },
  updateInvestigation: async (id, data) => {
    const res = await fetch(`${API_BASE}/investigations/${id}`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data)
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || 'Erreur lors de la mise à jour du dossier');
    }
    return res.json();
  },

  // Transactions import
  importTransactions: async (investigationId, file) => {
    const formData = new FormData();
    formData.append('file', file);
    const res = await fetch(`${API_BASE}/investigations/${investigationId}/transactions/import`, {
      method: 'POST',
      body: formData
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || 'Erreur lors de l\'import des transactions');
    }
    return res.json();
  },

  // TrustGraph & Network
  getGraphData: async (investigationId) => {
    const res = await fetch(`${API_BASE}/investigations/${investigationId}/graph`);
    return res.json();
  },

  // Financial Story Engine
  getAccountStory: async (investigationId, accountId) => {
    const res = await fetch(`${API_BASE}/investigations/${investigationId}/story/account/${accountId}`);
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || 'Compte introuvable dans ce circuit');
    }
    return res.json();
  },
  getTransactionStory: async (investigationId, txRef) => {
    const res = await fetch(`${API_BASE}/investigations/${investigationId}/story/transaction/${txRef}`);
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || 'Transaction introuvable dans ce circuit');
    }
    return res.json();
  },
  getChronology: async (investigationId, account = '', startDate = '', endDate = '') => {
    const params = new URLSearchParams();
    if (account) params.append('account', account);
    if (startDate) params.append('start_date', startDate);
    if (endDate) params.append('end_date', endDate);
    const q = params.toString() ? `?${params.toString()}` : '';
    const res = await fetch(`${API_BASE}/investigations/${investigationId}/chronology${q}`);
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || 'Erreur lors de la récupération de la chronologie');
    }
    return res.json();
  },

  // Block / Unblock Funds
  toggleBlockFunds: async (investigationId, txRef, block = true, reason = '', blockedBy = '') => {
    const res = await fetch(`${API_BASE}/investigations/${investigationId}/transactions/${txRef}/block-funds`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ block, reason, blocked_by: blockedBy })
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || 'Erreur lors de l\'action sur les fonds');
    }
    return res.json();
  },

  // KpayoTrace Evidence
  uploadEvidence: async (investigationId, file) => {
    const formData = new FormData();
    formData.append('file', file);
    const res = await fetch(`${API_BASE}/investigations/${investigationId}/evidences`, {
      method: 'POST',
      body: formData
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || 'Erreur lors du téléversement du justificatif');
    }
    return res.json();
  },

  // Correlation & Analysis
  analyzeInvestigation: async (investigationId) => {
    const res = await fetch(`${API_BASE}/investigations/${investigationId}/analyze`, {
      method: 'POST'
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || 'Erreur lors de l\'analyse');
    }
    return res.json();
  },

  // Results & Timeline
  getResults: async (investigationId) => {
    const res = await fetch(`${API_BASE}/investigations/${investigationId}/results`);
    return res.json();
  },
  getTimeline: async (investigationId) => {
    const res = await fetch(`${API_BASE}/investigations/${investigationId}/timeline`);
    return res.json();
  },

  // PDF Report
  getReportUrl: (investigationId) => {
    return `${API_BASE}/investigations/${investigationId}/report`;
  }
};
