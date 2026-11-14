r"""gp_bo.py -- small Gaussian-process Bayesian optimizer for expensive black boxes.

Matern-5/2 kernel on the unit cube, hyperparameters (one shared lengthscale, signal
variance, noise) chosen by maximum marginal likelihood over a small grid, expected
improvement maximised over random candidates that already passed a cheap feasibility
filter (build + print audit, no solver call).  Deterministic given the seed.
"""
from __future__ import annotations

import numpy as np


def _matern52(A, B, ls):
    d = np.sqrt(np.maximum(((A[:, None, :] - B[None, :, :]) ** 2).sum(-1), 0.0)) / ls
    s5 = np.sqrt(5.0) * d
    return (1.0 + s5 + 5.0 / 3.0 * d ** 2) * np.exp(-s5)


class GP:
    def fit(self, X, y):
        self.X = np.asarray(X, float)
        y = np.asarray(y, float)
        self.mu, self.sd = y.mean(), (y.std() or 1.0)
        self.y = (y - self.mu) / self.sd
        best = None
        for ls in (0.08, 0.12, 0.18, 0.27, 0.4, 0.6, 0.9):
            for noise in (1e-4, 1e-2, 5e-2):
                Kx = _matern52(self.X, self.X, ls) + noise * np.eye(len(self.X))
                try:
                    L = np.linalg.cholesky(Kx)
                except np.linalg.LinAlgError:
                    continue
                a = np.linalg.solve(L.T, np.linalg.solve(L, self.y))
                nll = 0.5 * self.y @ a + np.log(np.diag(L)).sum()
                if best is None or nll < best[0]:
                    best = (nll, ls, noise, L, a)
        _, self.ls, self.noise, self.L, self.alpha = best
        return self

    def predict(self, Xs):
        Ks = _matern52(np.asarray(Xs, float), self.X, self.ls)
        m = Ks @ self.alpha
        v = np.linalg.solve(self.L, Ks.T)
        var = np.maximum(1.0 - (v ** 2).sum(0), 1e-12)
        return m * self.sd + self.mu, np.sqrt(var) * self.sd


def expected_improvement(mu, sd, best, xi=0.01):
    from scipy.stats import norm
    z = (mu - best - xi) / sd
    return (mu - best - xi) * norm.cdf(z) + sd * norm.pdf(z)


def propose(X, y, sample_feasible, rng, n_cand=4000):
    """Next point (unit cube) by EI over feasible random candidates."""
    C = sample_feasible(n_cand, rng)
    gp = GP().fit(X, y)
    mu, sd = gp.predict(C)
    ei = expected_improvement(mu, sd, max(y))
    return C[int(np.argmax(ei))], dict(lengthscale=gp.ls, noise=gp.noise, ei_max=float(ei.max()))
