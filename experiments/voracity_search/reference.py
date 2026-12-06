"""Independent small-instance and singleton references using SciPy GELSY."""
from itertools import combinations
import numpy as np
from scipy.linalg import lstsq


def fit(problem, support):
    a = problem.dictionary[:, support]
    if support:
        coef = lstsq(a, problem.observation, cond=1e-12, lapack_driver="gelsy")[0]
    else:
        coef = np.empty(0)
    prediction = a @ coef
    residual = problem.observation - prediction
    return float(residual @ residual), coef, prediction


def oracle(problem):
    if problem.dictionary.shape[1] > 20 or problem.budget > 3:
        raise ValueError("exhaustive reference limited to 20 atoms and budget 3")
    best, value, calls = (), fit(problem, ()), 1
    tolerance = 1e-12*max(1., float(problem.observation @ problem.observation))
    for k in range(1, problem.budget+1):
        for support in combinations(range(problem.dictionary.shape[1]), k):
            trial = fit(problem, support)
            calls += 1
            if trial[0] < value[0]-tolerance:
                best, value = support, trial
    return best, value, calls


def singleton(problem, omp=False):
    selected = ()
    current = fit(problem, selected)
    tolerance = 1e-12*max(1., float(problem.observation @ problem.observation))
    for _ in range(problem.budget):
        remaining = [j for j in range(problem.dictionary.shape[1]) if j not in selected]
        if omp:
            residual = problem.observation-current[2]
            values = {j: abs(problem.dictionary[:, j] @ residual) for j in remaining}
            peak = max(values.values())
            j = next(j for j in remaining if values[j] >= peak-1e-12)
            if abs(problem.dictionary[:, j] @ residual) <= 1e-12:
                break
            selected = tuple(sorted((*selected, j)))
            current = fit(problem, selected)
        else:
            candidate, value = selected, current
            for j in remaining:
                support = tuple(sorted((*selected, j)))
                trial = fit(problem, support)
                if trial[0] < value[0]-tolerance:
                    candidate, value = support, trial
            if candidate == selected:
                break
            selected, current = candidate, value
    return selected, current
