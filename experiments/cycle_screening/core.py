"""C0 reference instrument. Synthetic, fixed-model checks; not a chemistry fitter."""
from dataclasses import dataclass
import numpy as np
from scipy.linalg import expm
from scipy.stats import chi2

@dataclass
class Phase:
    A: np.ndarray
    b: np.ndarray
    e: np.ndarray
    dwell: float

def phase_map(p):
    n = len(p.b)
    if not np.isfinite(p.dwell) or p.dwell <= 0:
        raise ValueError("dwell must be positive physical hours")
    if not all(np.all(np.isfinite(v)) for v in (p.A, p.b, p.e)):
        raise ValueError("finite measured coefficients required")
    if p.A.shape != (n, n) or p.e.shape != (n,):
        raise ValueError("state dimensions must agree")
    off = p.A - np.diag(np.diag(p.A))
    if off.min() < -1e-12 or p.b.min() < 0 or p.e.min() < 0:
        raise ValueError("positive compartment system required")
    if not np.allclose(p.A.sum(axis=0), -p.e, atol=1e-12, rtol=0):
        raise ValueError("phosphorus ledger: columns of A must sum to minus export")
    G = np.zeros((n+2, n+2))
    G[:n, :n], G[:n, n], G[n+1, :n] = p.A, p.b, p.e
    E = expm(G * p.dwell)
    return E[:n, :n], E[:n, n], E[n+1, :n], E[n+1, n]

def align(p, local_from_shared, shared_anchors, local_anchors, tolerance=1e-9):
    """Synthetic full-state calibration anchors identify a permutation link.
    No link/anchors means unresolved. This does not infer links from outlet-only data.
    """
    if local_from_shared is None or shared_anchors is None or local_anchors is None:
        raise ValueError("unresolved: shared-state calibration evidence missing")
    P, X, Z = map(np.asarray, (local_from_shared, shared_anchors, local_anchors))
    n = len(p.b)
    if P.shape != (n, n) or X.ndim != 2 or X.shape[0] != n or X.shape != Z.shape:
        raise ValueError("unresolved: incompatible shared-state dimensions")
    if not (np.all(np.isfinite(X)) and np.all(np.isfinite(Z)) and np.all(np.isfinite(P))):
        raise ValueError("unresolved: finite anchors required")
    if np.linalg.matrix_rank(X) < n or np.linalg.cond(X) > 1e6:
        raise ValueError("unresolved: anchors do not identify the full state link")
    if not (np.all((P == 0) | (P == 1)) and np.all(P.sum(0) == 1) and np.all(P.sum(1) == 1)):
        raise ValueError("C0 link contract is physical pool permutations only")
    if np.max(np.abs(P @ X - Z)) > tolerance:
        raise ValueError("unresolved: proposed link conflicts with calibration anchors")
    return Phase(P.T @ p.A @ P, P.T @ p.b, p.e @ P, p.dwell)

def certificate(phases):
    """Low-level composition for declared shared coordinates and counterexamples.
    Use predict_cycle for calibration-dependent predictions.
    """
    maps = [phase_map(p) for p in phases]
    n = len(phases[0].b)
    M, c = np.eye(n), np.zeros(n)
    for m, f, _, _ in maps:
        M, c = m @ M, m @ c + f
    mu = float(max(abs(np.linalg.eigvals(M))))
    if mu >= 1 - 1e-10:
        raise ValueError("unresolved: no numerically separated stable cycle")
    x0 = np.linalg.solve(np.eye(n)-M, c)
    x, exports = x0.copy(), []
    for m, f, h, d in maps:
        exports.append(float(h @ x + d))
        x = m @ x + f
    feed = float(sum(p.b.sum()*p.dwell for p in phases))
    residual = float(feed - sum(exports) - (x.sum()-x0.sum()))
    if abs(residual) > 1e-9 * max(1., feed):
        raise ValueError("cycle phosphorus ledger does not close")
    return dict(M=M, c=c, x0=x0, exports=exports, feed=feed, mu=mu, ledger_residual=residual)

def predict_cycle(phases, links=None, shared_anchors=None, local_anchors=None):
    """Guarded prediction entry point: every phase needs an identified state link."""
    n = len(phases)
    if not n or any(items is None or len(items) != n for items in (links, shared_anchors, local_anchors)):
        raise ValueError("unresolved: shared-state calibration evidence missing for a phase")
    aligned = [align(p, link, X, Z) for p, link, X, Z in
               zip(phases, links, shared_anchors, local_anchors)]
    return certificate(aligned)

def yield_trace(phases, count=48):
    maps = [phase_map(p) for p in phases]
    x = np.zeros(len(phases[0].b))
    yields = []
    for _ in range(count):
        for j, (m, f, h, d) in enumerate(maps):
            y = float(h @ x + d)
            x = m @ x + f
            if j == len(maps)-1:
                yields.append(y)
    return np.array(yields)

def screen_fixed_models(observed, candidates, sigma, tracer_cells, alpha=.01):
    """Simultaneous absolute lack-of-fit gates, no fitted parameters.
    Known independent Gaussian noise; Bonferroni over the declared candidates.
    Reports pool count only within this fixed, tracer-conditioned candidate family.
    """
    y = np.asarray(observed)
    if sigma <= 0 or not np.isfinite(sigma) or y.ndim != 1 or not np.all(np.isfinite(y)):
        raise ValueError("finite observations and positive known analytical sigma required")
    if tracer_cells is None:
        return dict(status="unresolved", reason="transport calibration missing", compatible=[])
    threshold = float(chi2.ppf(1-alpha/max(1, len(candidates)), len(y)))
    scores, accepted = {}, []
    for name, model in candidates.items():
        prediction = np.asarray(model["prediction"])
        if prediction.shape != y.shape or not np.all(np.isfinite(prediction)):
            raise ValueError("candidate predictions must match the real observation schedule")
        if model["transport_cells"] != tracer_cells:
            continue
        scores[name] = float(np.sum(((y-prediction)/sigma)**2))
        if scores[name] <= threshold:
            accepted.append(name)
    counts = {candidates[name]["pools"] for name in accepted}
    status = "resolved_within_family" if len(counts) == 1 else "unresolved"
    return dict(status=status, pools=next(iter(counts)) if len(counts)==1 else None,
                compatible=accepted, scores=scores, threshold=threshold,
                reason="conditional fixed-model compatibility, not chemical pool identification")

def routed_export(times, feed, inventory, routing):
    """Discrete midpoint identity for piecewise-linear N and w on a real clock."""
    t, f, N, w = map(np.asarray, (times, feed, inventory, routing))
    if not (t.shape == f.shape == N.shape == w.shape) or len(t)<2 or np.any(np.diff(t)<=0):
        raise ValueError("aligned observations on a strictly increasing physical clock required")
    if not all(np.all(np.isfinite(v)) for v in (t, f, N, w)):
        raise ValueError("finite trace required")
    # Feed is piecewise constant per interval, taken from the left endpoint.
    dynamic = np.sum(.5*(w[:-1]+w[1:])*f[:-1]*np.diff(t))
    geometric = np.sum(.5*(N[:-1]+N[1:])*np.diff(w))
    boundary = w[-1]*N[-1] - w[0]*N[0]
    return float(dynamic + geometric - boundary)

def settle(M, initial_error, fraction=.1, horizon=200):
    """First observed norm crossing; does not promise it stays below for nonnormal M."""
    x = np.asarray(initial_error).copy()
    threshold = fraction*np.linalg.norm(x, 1)
    for n in range(horizon+1):
        if np.linalg.norm(x, 1) <= threshold:
            return n
        x = M @ x
    return None
