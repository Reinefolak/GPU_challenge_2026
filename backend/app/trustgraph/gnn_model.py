import time
import numpy as np
import pandas as pd
from typing import Dict, Any, List, Tuple
from backend.app.core.gpu import get_torch_device

class GraphAutoencoderPyTorch:
    """
    Advanced Graph Deep Learning Model: PyTorch Graph Autoencoder (GAE).
    Reconstructs both topological connectivity (Adjacency Matrix A)
    and node attribute features (Feature Matrix X).
    Nodes with high combined reconstruction loss are flagged as graph anomalies.

    Runs on NVIDIA CUDA (if available) or optimized CPU fallback.
    """
    def __init__(self, input_dim: int, hidden_dim: int = 32, latent_dim: int = 16, lr: float = 0.015):
        self.input_dim = input_dim
        self.hidden_dim = hidden_dim
        self.latent_dim = latent_dim
        self.lr = lr
        self.device = get_torch_device()
        self.model = None
        self.history = []

    def _build_model(self):
        import torch
        import torch.nn as nn

        class GraphAutoencoderModel(nn.Module):
            def __init__(self, in_features, hidden_features, latent_features):
                super().__init__()
                # Graph Convolution Encoder: X -> Z
                self.encoder_layer1 = nn.Linear(in_features, hidden_features)
                self.encoder_layer2 = nn.Linear(hidden_features, latent_features)
                self.relu = nn.ReLU()
                self.dropout = nn.Dropout(0.05)

                # Feature Decoder: Z -> X_hat
                self.feat_decoder = nn.Sequential(
                    nn.Linear(latent_features, hidden_features),
                    nn.ReLU(),
                    nn.Linear(hidden_features, in_features)
                )

            def forward(self, x, adj_norm):
                # 1. Message Passing / GCN Hop 1
                h1 = torch.matmul(adj_norm, x)
                h1 = self.relu(self.encoder_layer1(h1))
                h1 = self.dropout(h1)

                # 2. Hop 2 to Latent Embedding
                h2 = torch.matmul(adj_norm, h1)
                z = self.encoder_layer2(h2)

                # 3. Structure Reconstruction: Inner product decoder A_hat = Sigmoid(Z * Z^T)
                adj_rec = torch.sigmoid(torch.matmul(z, z.t()))

                # 4. Feature Reconstruction: X_hat
                x_rec = self.feat_decoder(z)

                return z, adj_rec, x_rec

        self.model = GraphAutoencoderModel(self.input_dim, self.hidden_dim, self.latent_dim)
        if isinstance(self.device, str):
            import torch
            self.device = torch.device(self.device)
        self.model.to(self.device)

    def train_and_evaluate(
        self,
        X_matrix: np.ndarray,
        adj_matrix: np.ndarray,
        account_ids: List[str],
        epochs: int = 100,
        alpha: float = 0.5
    ) -> Dict[str, Any]:
        """
        Trains GAE on node feature matrix and normalized adjacency matrix.
        Returns reconstruction loss, training time, inference time, and node anomaly scores.
        """
        import torch
        import torch.nn as nn

        if self.model is None:
            self._build_model()

        n = adj_matrix.shape[0]
        adj_self = adj_matrix + np.eye(n, dtype=np.float32)
        deg = np.sum(adj_self, axis=1)
        deg_inv_sqrt = np.zeros_like(deg, dtype=np.float32)
        mask = deg > 0
        deg_inv_sqrt[mask] = 1.0 / np.sqrt(deg[mask])
        D_inv_sqrt = np.diag(deg_inv_sqrt)
        adj_norm = D_inv_sqrt.dot(adj_self).dot(D_inv_sqrt)

        x_tensor = torch.tensor(X_matrix, dtype=torch.float32, device=self.device)
        adj_norm_tensor = torch.tensor(adj_norm, dtype=torch.float32, device=self.device)
        adj_target_tensor = torch.tensor(adj_matrix, dtype=torch.float32, device=self.device)

        optimizer = torch.optim.Adam(self.model.parameters(), lr=self.lr, weight_decay=1e-4)
        mse_loss_fn = nn.MSELoss()
        bce_loss_fn = nn.BCELoss()

        # Measure training time
        t_train_start = time.perf_counter()
        self.model.train()
        for epoch in range(epochs):
            optimizer.zero_grad()
            z, adj_rec, x_rec = self.model(x_tensor, adj_norm_tensor)
            loss_adj = bce_loss_fn(adj_rec, adj_target_tensor)
            loss_feat = mse_loss_fn(x_rec, x_tensor)
            loss = (1 - alpha) * loss_adj + alpha * loss_feat
            loss.backward()
            optimizer.step()
            self.history.append(float(loss.item()))
        training_time_ms = round((time.perf_counter() - t_train_start) * 1000, 2)

        # Measure inference time
        t_infer_start = time.perf_counter()
        self.model.eval()
        with torch.no_grad():
            z, adj_rec, x_rec = self.model(x_tensor, adj_norm_tensor)
            # Structure reconstruction error per node
            diff_adj = torch.mean((adj_rec - adj_target_tensor) ** 2, dim=1).cpu().numpy()
            # Feature reconstruction error per node
            diff_feat = torch.mean((x_rec - x_tensor) ** 2, dim=1).cpu().numpy()

            # Normalize both components
            norm_adj = (diff_adj - np.min(diff_adj)) / (np.ptp(diff_adj) + 1e-6)
            norm_feat = (diff_feat - np.min(diff_feat)) / (np.ptp(diff_feat) + 1e-6)

            combined_error = 0.5 * norm_adj + 0.5 * norm_feat
        inference_time_ms = round((time.perf_counter() - t_infer_start) * 1000, 2)

        # Normalize score into [0, 100]
        min_err = float(np.min(combined_error))
        max_err = float(np.max(combined_error))
        if max_err > min_err:
            norm_scores = 100.0 * (combined_error - min_err) / (max_err - min_err)
        else:
            norm_scores = np.zeros_like(combined_error)

        results = []
        for i, acc in enumerate(account_ids):
            results.append({
                "account_id": acc,
                "gnn_reconstruction_error": float(combined_error[i]),
                "gnn_score": float(round(norm_scores[i], 2))
            })

        return {
            "account_scores": pd.DataFrame(results),
            "final_loss": self.history[-1] if self.history else 0.0,
            "training_time_ms": training_time_ms,
            "inference_time_ms": inference_time_ms,
            "device_used": str(self.device).upper(),
            "epochs": epochs
        }
