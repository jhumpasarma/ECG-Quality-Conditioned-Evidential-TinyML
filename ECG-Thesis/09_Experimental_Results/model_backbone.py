import tensorflow as tf
from tensorflow.keras import layers, Model

def build_backbone(input_shape):
    """
    Exact match to the TinyML CNN from the original manuscript/comparison notebook:
    Conv1D(16,5) -> BN -> Conv1D(32,3) -> MaxPool -> Conv1D(64,3) -> BN -> Conv1D(64,3) -> GAP
    Kept as the shared feature extractor across baseline/evidential/quality-conditioned variants.
    """
    inp = layers.Input(shape=input_shape, name="ecg_input")

    x = layers.Conv1D(16, kernel_size=5, activation='relu')(inp)
    x = layers.BatchNormalization()(x)

    x = layers.Conv1D(32, kernel_size=3, activation='relu')(x)
    x = layers.MaxPooling1D(2)(x)

    x = layers.Conv1D(64, kernel_size=3, activation='relu')(x)
    x = layers.BatchNormalization()(x)

    x = layers.Conv1D(64, kernel_size=3, activation='relu')(x)

    feat = layers.GlobalAveragePooling1D(name="shared_features")(x)
    return inp, feat

def build_baseline_softmax_model(input_shape, num_classes):
    inp, feat = build_backbone(input_shape)
    x = layers.Dense(32, activation='relu')(feat)
    x = layers.Dropout(0.3)(x)
    out = layers.Dense(num_classes, activation='softmax', name="diag_out")(x)
    return Model(inputs=inp, outputs=out, name="baseline_tinyml_softmax_cnn")
