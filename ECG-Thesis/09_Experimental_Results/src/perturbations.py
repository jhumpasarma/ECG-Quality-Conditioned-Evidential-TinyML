
import numpy as np

def add_gaussian_noise(x, std, rng):
    return x + rng.normal(0, std, x.shape).astype(np.float32)

def scale_signal(x, factor):
    return x * factor

def time_shift(x, shift):
    return np.roll(x, shift, axis=0)

def apply_degradation(X, noise_std, scale_range, max_shift, rng):
    """Apply controlled degradation to a whole (N, T, 12) test array."""
    X_deg = X.copy()
    for i in range(len(X_deg)):
        if noise_std > 0:
            X_deg[i] = add_gaussian_noise(X_deg[i], noise_std, rng)
        if scale_range is not None:
            factor = rng.uniform(scale_range[0], scale_range[1])
            X_deg[i] = scale_signal(X_deg[i], factor)
        if max_shift > 0:
            shift_amt = int(rng.integers(-max_shift, max_shift + 1))
            X_deg[i] = time_shift(X_deg[i], shift_amt)
    return X_deg
