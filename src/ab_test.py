"""Statistics used for the A/B test."""
import numpy as np
from scipy.stats import norm


def two_proportion_ztest(x_a, n_a, x_b, n_b, alpha=0.05):
    """Two-sided z-test for conversion B vs A, with a CI for the difference."""
    p_a, p_b = x_a / n_a, x_b / n_b
    pool = (x_a + x_b) / (n_a + n_b)
    z = (p_b - p_a) / np.sqrt(pool * (1 - pool) * (1 / n_a + 1 / n_b))
    se = np.sqrt(p_a * (1 - p_a) / n_a + p_b * (1 - p_b) / n_b)
    half = norm.ppf(1 - alpha / 2) * se
    diff = p_b - p_a
    return dict(p_a=p_a, p_b=p_b, diff=diff, relative=p_b / p_a - 1, z=z,
                p_value=2 * norm.sf(abs(z)), ci=(diff - half, diff + half))


def sample_size(p1, p2, alpha=0.05, power=0.8):
    """Users needed in EACH group to detect p1 -> p2."""
    za, zb = norm.ppf(1 - alpha / 2), norm.ppf(power)
    return int(np.ceil((za + zb) ** 2 * (p1 * (1 - p1) + p2 * (1 - p2)) / (p2 - p1) ** 2))
