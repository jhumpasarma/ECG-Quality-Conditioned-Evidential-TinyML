import tensorflow as tf

def dirichlet_kl(alpha):
    """KL divergence between Dir(alpha) and Dir(1,1,...,1) (uniform). Penalizes evidence on WRONG classes."""
    K = tf.cast(tf.shape(alpha)[1], tf.float32)
    S = tf.reduce_sum(alpha, axis=1, keepdims=True)

    term1 = (tf.math.lgamma(S) - tf.reduce_sum(tf.math.lgamma(alpha), axis=1, keepdims=True)
             - tf.math.lgamma(K))
    term2 = tf.reduce_sum((alpha - 1.0) * (tf.math.digamma(alpha) - tf.math.digamma(S)),
                           axis=1, keepdims=True)
    return tf.reduce_mean(term1 + term2)

def evidential_loss(y_true_onehot, alpha, epoch, total_epochs, lam_max=1.0):
    """
    Sensoy et al. (2018) evidential deep learning loss:
    expected sum-of-squares error (bias^2 + variance of the Dirichlet mean) + annealed KL regularizer.
    """
    y_true_onehot = tf.cast(y_true_onehot, tf.float32)
    S = tf.reduce_sum(alpha, axis=1, keepdims=True)
    p = alpha / S

    err = tf.reduce_sum((y_true_onehot - p) ** 2, axis=1, keepdims=True)
    var = tf.reduce_sum(alpha * (S - alpha) / (S * S * (S + 1.0)), axis=1, keepdims=True)
    mse_term = err + var

    # Only penalize evidence on the WRONG classes via KL -> alpha_tilde keeps true-class evidence untouched
    alpha_tilde = y_true_onehot + (1.0 - y_true_onehot) * alpha
    kl = dirichlet_kl(alpha_tilde)

    lam_t = tf.minimum(lam_max, tf.cast(epoch, tf.float32) / tf.cast(total_epochs, tf.float32))
    return tf.reduce_mean(mse_term) + lam_t * kl

def uncertainty_from_alpha(alpha):
    """Predictive uncertainty (vacuity): K / S. Ranges (0,1]; higher = more uncertain."""
    K = tf.cast(tf.shape(alpha)[1], tf.float32)
    S = tf.reduce_sum(alpha, axis=1)
    return K / S

def alpha_to_probs(alpha):
    """Expected class probabilities under the Dirichlet (its mean)."""
    S = tf.reduce_sum(alpha, axis=1, keepdims=True)
    return alpha / S
