"""Separate analytic/development fixtures; none are added to the frozen 140."""
import numpy as np
from ..voracity_search.algorithm import Problem


def pair(epsilon=.12, double=False, two=False, fillers=0):
    n = 8+fillers
    e = np.eye(n)
    atoms = [(e[0]+epsilon*e[1])/np.sqrt(1+epsilon**2),
             (e[0]-epsilon*e[1])/np.sqrt(1+epsilon**2), .8*e[1]+.6*e[2]]
    y, budget, truth = e[1].copy(), 2, (0, 1)
    if double:
        atoms.append(.8*e[1]+.6*e[3])
    if two:
        atoms.extend([(e[3]+epsilon*e[4])/np.sqrt(1+epsilon**2),
                      (e[3]-epsilon*e[4])/np.sqrt(1+epsilon**2), .8*e[4]+.6*e[5]])
        y += e[4]
        budget, truth = 4, (0, 1, 3, 4)
    atoms.extend(e[8+i] for i in range(fillers))
    return Problem(np.column_stack(atoms), y, budget), truth


def coherent(seed, noise=.3):
    rng = np.random.default_rng(seed)
    centers = rng.normal(size=(32, 4))
    atoms = np.column_stack([centers[:, i]+.2*rng.normal(size=32) for i in range(4) for _ in range(3)])
    atoms /= np.linalg.norm(atoms, axis=0)
    truth = tuple(sorted(rng.choice(12, size=3, replace=False)))
    coefficients = rng.normal(size=3)
    clean = atoms[:, truth] @ coefficients
    perturbation = rng.normal(size=32)
    perturbation *= noise*np.linalg.norm(clean)/np.linalg.norm(perturbation)
    return Problem(atoms, clean+perturbation, 3, float(np.linalg.norm(perturbation))), truth
