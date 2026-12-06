"""Independent direct-refit policies, no dual identity or compressed coordinates."""
import numpy as np
from ..voracity_search.reference import fit


def backward(problem):
    support = tuple(range(problem.dictionary.shape[1]))
    tolerance = 1e-12*max(1., float(problem.observation @ problem.observation))
    value = fit(problem, support)
    trace = []
    while len(support) > problem.budget:
        trials = [(j, tuple(i for i in support if i != j)) for j in support]
        values = [(j, candidate, fit(problem, candidate)) for j, candidate in trials]
        lowest = min(item[2][0] for item in values)
        removed, support, selected = next(item for item in values if item[2][0] <= lowest+tolerance)
        trace.append((removed, selected[0]-value[0]))
        value = selected
    return support, value, trace


def swaps(problem, seed):
    support = tuple(seed)
    value = fit(problem, support)
    tolerance = 1e-12*max(1., float(problem.observation @ problem.observation))
    for _ in range(100):
        candidates = []
        for removed in support:
            for added in range(problem.dictionary.shape[1]):
                if added not in support:
                    candidate = tuple(sorted(tuple(i for i in support if i != removed)+(added,)))
                    result = fit(problem, candidate)
                    if result[0] < value[0]-tolerance:
                        candidates.append((candidate, result))
        if not candidates:
            return support, value
        best = min(result[0] for _, result in candidates)
        support, value = min((s, r) for s, r in candidates if r[0] <= best+tolerance)
    raise AssertionError("reference swap pass cap reached")
