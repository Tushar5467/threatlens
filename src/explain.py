import numpy as np
import pandas as pd
import shap


class FlowExplainer:
    """Explains network flows with SHAP for the final XGBoost classifier."""

    def __init__(self, model, scaler, features, classes):
        self.model = model
        self.scaler = scaler
        self.features = list(features)
        self.classes = list(classes)
        self.explainer = shap.TreeExplainer(model)

    def _shap_values(self, X_scaled):
        raw = self.explainer.shap_values(X_scaled)
        return np.stack(raw, axis=-1) if isinstance(raw, list) else np.asarray(raw)

    def explain_flow(self, flow, top_k=5):
        """flow: a one-row DataFrame (or dict) with the feature columns."""
        if isinstance(flow, dict):
            flow = pd.DataFrame([flow])
        X = flow[self.features].astype("float64")
        Xs = self.scaler.transform(X)
        proba = self.model.predict_proba(Xs)[0]
        k = int(np.argmax(proba))
        sv = self._shap_values(Xs)[0, :, k]
        order = np.argsort(-np.abs(sv))[:top_k]
        top = [{
            "feature": self.features[i],
            "value": float(X.iloc[0, i]),
            "shap": float(sv[i]),
            "direction": "toward" if sv[i] > 0 else "away from",
        } for i in order]
        return {
            "predicted_class": self.classes[k],
            "confidence": float(proba[k]),
            "probabilities": {c: float(p) for c, p in zip(self.classes, proba)},
            "top_features": top,
        }