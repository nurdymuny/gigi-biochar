"""V2: prepared QR geometry, dual-cost backward elimination and strict swaps.

Uses stable refactorization per deletion. No inverse-Gram downdate or native
database integration is claimed. The V1 code and benchmark are not modified.
"""
from dataclasses import dataclass, field
import hashlib
import numpy as np
from scipy.linalg import solve_triangular
from ..voracity_search.algorithm import Problem

RCOND = 1e-12
TOL = 1e-12
MAX_CONDITION = 1e6
MAX_SWAP_PASSES = 100


def readonly(value):
    result = np.array(value, dtype=float, copy=True, order="C")
    result.setflags(write=False)
    return result


def frame_key(dictionary, q, r):
    # Bind coordinates to the actual operator, not just D: QR signs/bases can
    # change across implementations even when Q @ R reconstructs the same D.
    parts = [b"voracity-qr-frame-v1"]
    for value in (dictionary, q, r):
        parts.append(np.asarray(value.shape, dtype="<i8").tobytes())
        parts.append(np.asarray(value, dtype="<f8").tobytes(order="C"))
    return hashlib.sha256(b"".join(parts)).hexdigest()


@dataclass(frozen=True)
class Observation:
    dictionary_key: str
    coordinates: np.ndarray
    perpendicular_loss: float
    norm2: float
    noise_bound: float


@dataclass(frozen=True)
class PreparedDictionary:
    key: str
    rows: int
    atoms: int
    q: np.ndarray
    r: np.ndarray
    rank: int
    condition: float

    @classmethod
    def prepare(cls, dictionary):
        d = np.asarray(dictionary, dtype=float)
        if d.ndim != 2:
            raise ValueError("dictionary must be a matrix")
        d = Problem(d, np.zeros(d.shape[0]), 0).dictionary
        q, r = np.linalg.qr(d, mode="reduced")
        singular = np.linalg.svd(r, compute_uv=False)
        rank = int(np.sum(singular > RCOND*singular[0]))
        condition = float(singular[0]/singular[-1]) if rank == d.shape[1] else float("inf")
        return cls(frame_key(d, q, r), *d.shape, readonly(q), readonly(r), rank, condition)

    def project(self, y, noise_bound=0.):
        y = np.asarray(y, dtype=float)
        if y.shape != (self.rows,) or not np.isfinite(y).all():
            raise ValueError("observation must be finite and match the prepared row count")
        if not np.isfinite(noise_bound) or noise_bound < 0:
            raise ValueError("noise_bound must be finite and nonnegative")
        w = self.q.T @ y
        perpendicular = y-self.q @ w
        norm2 = float(y @ y)
        offset = float(perpendicular @ perpendicular)
        if not np.isfinite(norm2) or not np.isfinite(offset) or not np.isfinite(w).all():
            raise ValueError("observation exceeds supported numerical dynamic range")
        return Observation(self.key, readonly(w), offset, norm2, float(noise_bound))


@dataclass
class Fit:
    support: tuple
    coefficients: np.ndarray
    loss: float


@dataclass
class Result:
    fit: Fit | None
    backward_status: str
    selected_branch: str
    swap_status: str
    residual_route: str | None
    work: dict
    forward_loss: float | None = None
    backward_loss: float | None = None
    trace: list = field(default_factory=list)


class Solver:
    def __init__(self, prepared, observation, budget):
        if observation.dictionary_key != prepared.key:
            raise ValueError("observation belongs to a different dictionary; reproject it")
        if type(budget) is not int or not 0 <= budget <= min(4, prepared.atoms):
            raise ValueError("budget must be integer 0..min(4, atoms)")
        if (observation.coordinates.shape != (prepared.r.shape[0],)
                or not np.isfinite(observation.coordinates).all()
                or not np.isfinite(observation.perpendicular_loss) or observation.perpendicular_loss < 0
                or not np.isfinite(observation.norm2) or observation.norm2 < 0):
            raise ValueError("invalid compact observation")
        self.prepared, self.observation, self.budget = prepared, observation, budget
        self.cache = {}
        self.tolerance = TOL*max(1., observation.norm2)
        self.work = dict(fits=0, qr=0, triangular_solves=0, swap_passes=0, accepted_swaps=0)
        self.trace = []

    def fit(self, support):
        support = tuple(sorted(support))
        if support not in self.cache:
            a = self.prepared.r[:, support]
            coefficients = np.linalg.lstsq(a, self.observation.coordinates, rcond=RCOND)[0]
            residual = self.observation.coordinates-a @ coefficients
            loss = float(residual @ residual)+self.observation.perpendicular_loss
            if not np.isfinite(loss) or not np.isfinite(coefficients).all():
                raise ValueError("fit exceeds supported numerical dynamic range")
            self.cache[support] = Fit(support, coefficients, loss)
            self.work["fits"] += 1
        return self.cache[support]

    def better(self, candidate, current):
        if candidate.loss < current.loss-self.tolerance:
            return True
        if abs(candidate.loss-current.loss) <= self.tolerance:
            return (len(candidate.support), candidate.support) < (len(current.support), current.support)
        return False

    def forward(self):
        current = self.fit(())
        while len(current.support) < self.budget:
            best = current
            for j in range(self.prepared.atoms):
                if j not in current.support:
                    trial = self.fit((*current.support, j))
                    if self.better(trial, best):
                        best = trial
            if best.support == current.support:
                break
            current = best
        return current

    def deletion_costs(self, support):
        a = self.prepared.r[:, support]
        q, r = np.linalg.qr(a, mode="reduced")
        coefficients = solve_triangular(r, q.T @ self.observation.coordinates)
        inverse_r = solve_triangular(r, np.eye(len(support)))
        dual_norm2 = np.sum(inverse_r*inverse_r, axis=1)
        costs = coefficients**2/dual_norm2
        self.work["qr"] += 1
        self.work["triangular_solves"] += 2
        return costs

    def backward(self):
        p = self.prepared
        if p.atoms > p.rows:
            return None, "refused_wide_dictionary"
        if p.rank < p.atoms:
            return None, "refused_rank_deficient"
        if p.condition > MAX_CONDITION:
            return None, "refused_condition_limit"
        current = self.fit(tuple(range(p.atoms)))
        while len(current.support) > self.budget:
            costs = self.deletion_costs(current.support)
            if not np.isfinite(costs).all() or np.any(costs < 0):
                return None, "refused_invalid_dual_cost"
            minimum = float(np.min(costs))
            position = int(np.flatnonzero(costs <= minimum+self.tolerance)[0])
            removed = current.support[position]
            trial = self.fit(tuple(j for j in current.support if j != removed))
            measured = trial.loss-current.loss
            if abs(measured-float(costs[position])) > 1e-8*max(1., self.observation.norm2):
                return None, "refused_deletion_identity"
            self.trace.append(dict(operation="delete", removed=removed, predicted_cost=float(costs[position]),
                                   measured_cost=measured, remaining=list(trial.support)))
            current = trial
        return current, "eligible_completed"

    def swaps(self, start):
        current = start
        for _ in range(MAX_SWAP_PASSES):
            self.work["swap_passes"] += 1
            best = current
            for removed in current.support:
                for added in range(self.prepared.atoms):
                    if added in current.support:
                        continue
                    trial = self.fit(tuple(j for j in current.support if j != removed)+(added,))
                    if trial.loss < current.loss-self.tolerance and self.better(trial, best):
                        best = trial
            if best.support == current.support:
                return current, "local_optimum"
            self.trace.append(dict(operation="swap", before=list(current.support), after=list(best.support),
                                   before_loss=current.loss, after_loss=best.loss))
            self.work["accepted_swaps"] += 1
            current = best
        return current, "pass_cap_reached"

    def retain_forward(self, forward, candidate):
        return candidate if self.better(candidate, forward) else forward

    def result(self, selected, backward_status, branch, swap_status="not_requested", forward=None, backward=None):
        route = None if selected is None else (
            "unresolved_residual" if np.sqrt(selected.loss) > self.observation.noise_bound+1e-9
            else "within_declared_noise_bound")
        return Result(selected, backward_status, branch, swap_status, route, dict(self.work),
                      None if forward is None else forward.loss, None if backward is None else backward.loss,
                      self.trace.copy())


def query(prepared, observation, budget, method="v2"):
    """Compact query: no access to n-coordinate y or construction of full residual."""
    if method not in ("forward", "forward_swap", "backward", "hybrid", "v2"):
        raise ValueError("unknown V2 method")
    solver = Solver(prepared, observation, budget)
    if method == "backward":
        backward, status = solver.backward()
        return solver.result(backward, status, "backward" if backward is not None else "none", backward=backward)
    forward = solver.forward()
    if method == "forward":
        return solver.result(forward, "not_requested", "forward", forward=forward)
    if method == "forward_swap":
        selected, swap_status = solver.swaps(forward)
        return solver.result(selected, "not_requested", "forward", swap_status, forward=forward)
    backward, status = solver.backward()
    selected = solver.retain_forward(forward, backward) if backward is not None else forward
    branch = "forward" if selected is forward else "backward"
    swap_status = "not_requested"
    if method == "v2":
        selected, swap_status = solver.swaps(selected)
    selected = solver.retain_forward(forward, selected)
    return solver.result(selected, status, branch, swap_status, forward, backward)


def solve(problem, method="v2"):
    prepared = PreparedDictionary.prepare(problem.dictionary)
    observation = prepared.project(problem.observation, problem.noise_bound)
    return query(prepared, observation, problem.budget, method)
