from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.metrics import (
    classification_report, confusion_matrix, ConfusionMatrixDisplay,
    roc_curve, precision_recall_curve, roc_auc_score, average_precision_score,
)
from sklearn.preprocessing import label_binarize


def evaluate(name, model, X_test, y_test, fig_dir="../results/figures", res_dir="../results"):
    """Print and save metrics and plots for one multi-class classifier."""
    Path(fig_dir).mkdir(parents=True, exist_ok=True)
    Path(res_dir).mkdir(parents=True, exist_ok=True)

    classes = list(model.classes_)
    y_pred = model.predict(X_test)
    proba = model.predict_proba(X_test)
    Y = label_binarize(y_test, classes=classes)          # one-vs-rest targets

    # ---- per-class table ----
    rep = classification_report(y_test, y_pred, labels=classes, output_dict=True, zero_division=0)
    rows = []
    for i, c in enumerate(classes):
        rows.append({
            "class": c,
            "precision": rep[c]["precision"],
            "recall": rep[c]["recall"],
            "f1": rep[c]["f1-score"],
            "pr_auc": average_precision_score(Y[:, i], proba[:, i]),
            "roc_auc": roc_auc_score(Y[:, i], proba[:, i]),
            "support": int(rep[c]["support"]),
        })
    per_class = pd.DataFrame(rows).set_index("class").round(4)
    per_class.to_csv(f"{res_dir}/{name}_per_class.csv")

    summary = {
        "model": name,
        "accuracy": rep["accuracy"],
        "macro_f1": rep["macro avg"]["f1-score"],
        "weighted_f1": rep["weighted avg"]["f1-score"],
        "macro_pr_auc": per_class["pr_auc"].mean(),
        "macro_roc_auc": per_class["roc_auc"].mean(),
    }

    # ---- confusion matrix (each row sums to 1, so tiny classes are visible) ----
    cm = confusion_matrix(y_test, y_pred, labels=classes, normalize="true")
    fig, ax = plt.subplots(figsize=(9, 7))
    ConfusionMatrixDisplay(cm, display_labels=classes).plot(
        ax=ax, cmap="Blues", values_format=".2f", xticks_rotation=45, colorbar=False)
    ax.set_title(f"{name}: normalized confusion matrix (test set)")
    plt.tight_layout()
    plt.savefig(f"{fig_dir}/{name}_confusion_matrix.png", dpi=150)
    plt.show()

    # ---- ROC and Precision-Recall curves side by side ----
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
    for i, c in enumerate(classes):
        fpr, tpr, _ = roc_curve(Y[:, i], proba[:, i])
        ax1.plot(fpr, tpr, label=f"{c} (AUC {per_class.loc[c, 'roc_auc']:.3f})")
        p, r, _ = precision_recall_curve(Y[:, i], proba[:, i])
        ax2.plot(r, p, label=f"{c} (AP {per_class.loc[c, 'pr_auc']:.3f})")
    ax1.plot([0, 1], [0, 1], "k--", linewidth=0.8)
    ax1.set(xlabel="False positive rate", ylabel="True positive rate", title=f"{name}: ROC curves (one-vs-rest)")
    ax2.set(xlabel="Recall", ylabel="Precision", title=f"{name}: Precision-Recall curves (one-vs-rest)")
    ax1.legend(fontsize=8, loc="lower right")
    ax2.legend(fontsize=8, loc="lower left")
    plt.tight_layout()
    plt.savefig(f"{fig_dir}/{name}_roc_pr.png", dpi=150)
    plt.show()

    print(per_class)
    print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in summary.items()})
    return summary, per_class

class NamedModel:
    """Wraps a model trained on encoded labels (0..7) so evaluate() sees class names."""
    def __init__(self, model, label_encoder):
        self.model = model
        self.le = label_encoder
        self.classes_ = label_encoder.classes_

    def predict(self, X):
        return self.le.inverse_transform(self.model.predict(X))

    def predict_proba(self, X):
        return self.model.predict_proba(X)