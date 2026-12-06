"""Fixed synthetic generator. The scorer, not the solver, gets truth."""
from dataclasses import dataclass
import numpy as np
from .algorithm import Problem

FAMILIES = ("hidden_pair", "weak_difference", "triple", "orthogonal", "random",
            "below_threshold", "missing_mechanism")


@dataclass
class Case:
    name: str
    family: str
    seed: int
    problem: Problem
    clean: np.ndarray
    truth: tuple
    coefficients: np.ndarray


def make_case(family, seed):
    rng = np.random.default_rng(seed)
    n, p = 64, 18
    axes = np.eye(n)
    e0, e1, e2, e3 = axes[:4]
    epsilon = 0.12
    budget = 2
    dictionary = axes[4:4+p].T.copy()
    coefficients = np.zeros(p)
    omitted = np.zeros(n)
    if family in ("hidden_pair", "weak_difference", "below_threshold", "missing_mechanism"):
        if family == "below_threshold":
            epsilon = 0.5
        a = (e0 + epsilon*e1) / np.sqrt(1+epsilon**2)
        b = (e0 - epsilon*e1) / np.sqrt(1+epsilon**2)
        dictionary[:, :3] = np.stack([a, b, 0.8*e1+0.6*e2], axis=1)
        amplitude = 0.08 if family == "weak_difference" else 1.
        coefficients[0] = amplitude*np.sqrt(1+epsilon**2)/(2*epsilon)
        coefficients[1] = -coefficients[0]
        if family == "weak_difference":
            dictionary[:, 3] = e3
            coefficients[3] = 1.
            budget = 3
        if family == "missing_mechanism":
            omitted = 0.1*axes[-1]
    elif family == "triple":
        atoms = [e0+epsilon*e1, e0+epsilon*e2, e0-epsilon*(e1+e2)]
        lengths = np.array([np.linalg.norm(a) for a in atoms])
        dictionary[:, :3] = np.stack([a/l for a, l in zip(atoms, lengths)], axis=1)
        coefficients[:3] = np.array([1., 1., -2.])*lengths/(3*epsilon*np.sqrt(2))
        dictionary[:, 3] = 0.8*(e1+e2)/np.sqrt(2)+0.6*e3
        budget = 3
    elif family == "orthogonal":
        coefficients[[0, 1]] = [1., 0.4]
    elif family == "random":
        dictionary = rng.normal(size=(n, p))
        dictionary /= np.linalg.norm(dictionary, axis=0)
        coefficients[[0, 1]] = [1., -0.4]
    else:
        raise ValueError(f"unknown family: {family}")
    rotation, _ = np.linalg.qr(rng.normal(size=(n, n)))
    dictionary = rotation @ dictionary
    clean = dictionary @ coefficients + rotation @ omitted
    noise = rng.normal(size=n)
    noise *= (0.02 if seed % 2 else 0.) * np.linalg.norm(clean)/np.linalg.norm(noise)
    permutation = rng.permutation(p)
    dictionary, coefficients = dictionary[:, permutation], coefficients[permutation]
    truth = tuple(np.flatnonzero(coefficients).tolist())
    problem = Problem(dictionary, clean+noise, budget, float(np.linalg.norm(noise)))
    return Case(f"{family}_{seed}", family, seed, problem, clean, truth, coefficients)


def cohort():
    return [make_case(f, seed) for f in FAMILIES for seed in range(1000, 1020)]
