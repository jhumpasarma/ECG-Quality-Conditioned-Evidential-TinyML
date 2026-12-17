import tensorflow as tf
from tensorflow.keras import layers, Model
from evidential_layer import EvidentialLayer

def build_backbone(input_shape):
    """
    TinyML CNN backbone - matches the original manuscript architecture exactly:
    Conv1D(16,5) -> BN -> Conv1D(32,3) -> MaxPool -> Conv1D(64,3) -> BN -> Conv1D(64,3) -> BN -> GAP
    """
    inp = layers.Input(shape=input_shape, name="ecg_input")

    x = layers.Conv1D(16, kernel_size=5, activation='relu', padding='same')(inp)
    x = layers.BatchNormalization()(x)

    x = layers.Conv1D(32, kernel_size=3, activation='relu', padding='same')(x)
    x = layers.BatchNormalization()(x)
    x = layers.MaxPooling1D(2)(x)

    x = layers.Conv1D(64, kernel_size=3, activation='relu', padding='same')(x)
    x = layers.BatchNormalization()(x)

    x = layers.Conv1D(64, kernel_size=3, activation='relu', padding='same')(x)
    x = layers.BatchNormalization()(x)

    feat = layers.GlobalAveragePooling1D(name="shared_features")(x)
    return inp, feat


def build_baseline_softmax_model(input_shape, num_classes):
    inp, feat = build_backbone(input_shape)
    x = layers.Dense(64, activation='relu')(feat)
    x = layers.Dropout(0.3)(x)
    out = layers.Dense(num_classes, activation='softmax', name="diag_out")(x)
    return Model(inputs=inp, outputs=out, name="baseline_tinyml_softmax_cnn")


def build_evidential_model(input_shape, num_classes):
    inp, feat = build_backbone(input_shape)
    x = layers.Dense(64, activation='relu')(feat)
    x = layers.Dropout(0.3)(x)
    alpha = EvidentialLayer(num_classes, name="diag_alpha")(x)
    return Model(inputs=inp, outputs=alpha, name="evidential_tinyml_cnn")


def build_quality_conditioned_model(input_shape, num_classes, num_quality):
    """
    Shared backbone -> Quality branch predicts signal quality.
    Quality prediction FiLM-conditions the diagnostic features BEFORE the evidential head,
    so the model's own confidence is shaped by its judgement of signal quality.
    FiLM layers are identity-initialized (gamma≈1, beta≈0) so conditioning starts as a no-op.
    """
    inp, feat = build_backbone(input_shape)
    feat_dim = feat.shape[-1]

    # ---- Quality branch ----
    q = layers.Dense(16, activation='relu', name="quality_hidden")(feat)
    quality_probs = layers.Dense(num_quality, activation='softmax', name="quality_out")(q)

    # ---- FiLM conditioning (identity-initialized) ----
    gamma = layers.Dense(
        feat_dim, activation='linear', name="film_gamma",
        kernel_initializer='zeros', bias_initializer='ones'
    )(quality_probs)

    beta = layers.Dense(
        feat_dim, activation='linear', name="film_beta",
        kernel_initializer='zeros', bias_initializer='zeros'
    )(quality_probs)

    conditioned_feat = layers.Multiply(name="film_scale")([feat, gamma])
    conditioned_feat = layers.Add(name="film_shift")([conditioned_feat, beta])

    # ---- Diagnostic evidential head ----
    d = layers.Dense(64, activation='relu', name="diag_hidden")(conditioned_feat)
    d = layers.Dropout(0.3)(d)
    alpha = EvidentialLayer(num_classes, name="diag_alpha")(d)

    return Model(inputs=inp, outputs=[alpha, quality_probs], name="quality_conditioned_evidential_cnn")
