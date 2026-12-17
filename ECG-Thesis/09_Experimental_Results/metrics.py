import numpy as np
from sklearn.metrics import roc_auc_score

def multiclass_ece(probs, labels, n_bins=10):
    confidences = np.max(probs, axis=1)
    predictions = np.argmax(probs, axis=1)
    accuracies = (predictions == labels).astype(float)

    ece = 0.0
    bin_boundaries = np.linspace(0, 1, n_bins + 1)
    for i in range(n_bins):
        lo, hi = bin_boundaries[i], bin_boundaries[i + 1]
        mask = (confidences > lo) & (confidences <= hi)
        if mask.sum() > 0:
            acc_bin = accuracies[mask].mean()
            conf_bin = confidences[mask].mean()
            ece += (mask.sum() / len(labels)) * abs(acc_bin - conf_bin)
    return ece

def multiclass_brier(probs, labels, num_classes):
    onehot = np.eye(num_classes)[labels]
    return np.mean(np.sum((probs - onehot) ** 2, axis=1))

def macro_roc_auc(probs, labels, num_classes):
    onehot = np.eye(num_classes)[labels]
    return roc_auc_score(onehot, probs, multi_class='ovr', average='macro')

def evaluate_calibration(probs, labels, num_classes, model_name="model"):
    return {
        "model": model_name,
        "ece": multiclass_ece(probs, labels),
        "brier": multiclass_brier(probs, labels, num_classes),
        "roc_auc_macro": macro_roc_auc(probs, labels, num_classes),
    }
