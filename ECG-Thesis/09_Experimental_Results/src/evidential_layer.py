import tensorflow as tf
from tensorflow.keras.layers import Layer, Dense

class EvidentialLayer(Layer):
    """
    Outputs Dirichlet concentration parameters (alpha) instead of softmax probabilities.
    evidence = softplus(logits) >= 0   -> guarantees non-negative evidence
    alpha = evidence + 1               -> Dirichlet requires alpha >= 1 (uniform prior when evidence=0)
    """
    def __init__(self, num_classes, **kwargs):
        super().__init__(**kwargs)
        self.num_classes = num_classes
        self.dense = Dense(num_classes, activation=None)

    def call(self, x):
        logits = self.dense(x)
        evidence = tf.nn.softplus(logits)
        alpha = evidence + 1.0
        return alpha

    def get_config(self):
        config = super().get_config()
        config.update({"num_classes": self.num_classes})
        return config
