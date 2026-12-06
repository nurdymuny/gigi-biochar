"""Synthetic checks for CYCLE_SCREENING_SPEC.md. NumPy only. No chemical data.

Two linear compartment models with the SAME quasi-steady loaded inventory
(equilibrium-aliased) are driven through a load/recover cycle. The script
checks the ledger, the quasi-static limit, and prints the cycle certificate.
Units: mg P, hours. Run: python docs/check_cycle_screening.py
"""
import numpy as np


def expm(M):
    n = max(0, int(np.ceil(np.log2(max(1e-16, np.linalg.norm(M, 1))))) + 6)
    A = M / 2**n
    E = np.eye(M.shape[0]); term = np.eye(M.shape[0])
    for k in range(1, 25):
        term = term @ A / k
        E = E + term
    for _ in range(n):
        E = E @ E
    return E


def gen(model, kappa, F, q=1.0, a=5.0, c=0.05, beta=4.0):
    """States: mobile, fast-bound, (slow-bound). Returns A, b, export row."""
    if model == 1:  # one bound pool with the two-pool model's total partition
        ke = kappa * (1 + beta)
        A = np.array([[-q - a, a / ke], [a, -a / ke]])
        return A, np.array([F, 0.0]), np.array([q, 0.0])
    A = np.array([[-q - a, a / kappa, 0.0],
                  [a, -a / kappa - c, c / beta],
                  [0.0, c, -c / beta]])
    return A, np.array([F, 0.0, 0.0]), np.array([q, 0.0, 0.0])


def phase_map(A, b, e, tau):
    """Augmented exponential: state, constant forcing, integrated export."""
    n = len(b)
    G = np.zeros((n + 2, n + 2))
    G[:n, :n] = A; G[:n, n] = b; G[n + 1, :n] = e
    return expm(G * tau)


K_LOAD, K_REC, FEED = 2.0, 0.05, 1.0


def cycle(model, tau_load, tau_rec):
    AL, bL, eL = gen(model, K_LOAD, FEED); AR, bR, eR = gen(model, K_REC, 0.0)
    n = len(bL)
    EL = phase_map(AL, bL, eL, tau_load); ER = phase_map(AR, bR, eR, tau_rec)
    ML, cL, MR, cR = EL[:n, :n], EL[:n, n], ER[:n, :n], ER[:n, n]
    M = MR @ ML
    x0 = np.linalg.solve(np.eye(n) - M, MR @ cL + cR)   # limit cycle
    leak = EL[n + 1, :n] @ x0 + EL[n + 1, n]
    x1 = ML @ x0 + cL
    yld = ER[n + 1, :n] @ x1 + ER[n + 1, n]
    mu = np.sort(np.abs(np.linalg.eigvals(M)))[::-1]
    return dict(x0=x0, leak=leak, yld=yld, feed=FEED * tau_load, mu=mu, EL=EL, ER=ER)


def main():
    # 1. Equilibrium aliasing: identical quasi-steady loaded inventory.
    inv = []
    for m in (1, 2):
        A, b, _ = gen(m, K_LOAD, FEED)
        inv.append((-np.linalg.solve(A, b)).sum())
    assert abs(inv[0] - inv[1]) < 1e-9 and abs(inv[0] - 11.0) < 1e-9
    print(f"quasi-steady loaded inventory N*: {inv[0]:.6f} (both models)")

    # 2. Quasi-static limit: yield per cycle -> N* (working capacity).
    for m in (1, 2):
        r = cycle(m, 2000.0, 2000.0)
        assert abs(r["yld"] - 11.0) < 1e-6
    print("quasi-static yield equals N* for both models")

    # 3. Certificate table; ledger feed = yield + leak at the limit cycle.
    print("\ntau_load tau_rec | model  capture  productivity  mu_1")
    for tl, tr in [(1, 1), (3, 3), (10, 10), (30, 30), (100, 100)]:
        for m in (1, 2):
            r = cycle(m, tl, tr)
            assert abs(r["feed"] - r["leak"] - r["yld"]) < 1e-9
            print(f"{tl:8} {tr:7} | {m:5}  {r['yld']/r['feed']:.4f}   "
                  f"{r['yld']/(tl+tr):.4f}        {r['mu'][0]:.5f}")

    # 4. Defect decay from a clean bed: one multiplier vs a mixture.
    for m in (1, 2):
        r = cycle(m, 3.0, 3.0); n = len(r["x0"]); x = np.zeros(n); d = []
        for _ in range(8):
            d.append(abs((x - r["x0"]).sum()))
            x = r["ER"][:n, :n] @ (r["EL"][:n, :n] @ x + r["EL"][:n, n]) + r["ER"][:n, n]
        ratios = np.array([d[k + 1] / d[k] for k in range(7)])
        print(f"model {m} defect ratios D(n+1)/D(n): {np.round(ratios, 4)}")
        spread = ratios.max() - ratios.min()
        assert (spread < 1e-3) if m == 1 else (spread > 0.03)

    # 5. Order effect of the two phase maps: first-order commutator.
    for m in (1, 2):
        AL, _, _ = gen(m, K_LOAD, FEED); AR, _, _ = gen(m, K_REC, 0.0)
        t = 1e-3
        num = (expm(AR * t) @ expm(AL * t) - expm(AL * t) @ expm(AR * t)) / t**2
        C = AR @ AL - AL @ AR
        assert np.abs(num - C).max() / np.linalg.norm(C) < 0.05
    print("small-dwell order effect matches tau^2 [A_rec, A_load]")
    print("\nall synthetic checks passed")


def review_checks():
    """Checks added after review (v0.2 of the spec)."""
    print("\nreview checks")
    # 6. A repeating two-phase cycle has one orbit: load-recover and
    #    recover-load are cyclic permutations with equal multipliers and
    #    equal per-cycle yield and leak.
    for m in (1, 2):
        r = cycle(m, 3.0, 3.0); n = len(r["x0"])
        ML, MR = r["EL"][:n, :n], r["ER"][:n, :n]
        cL, cR = r["EL"][:n, n], r["ER"][:n, n]
        mu_lr = np.sort(np.abs(np.linalg.eigvals(MR @ ML)))
        mu_rl = np.sort(np.abs(np.linalg.eigvals(ML @ MR)))
        assert np.allclose(mu_lr, mu_rl, atol=1e-12)
        y0 = np.linalg.solve(np.eye(n) - ML @ MR, ML @ cR + cL)  # start of recover
        yld_rl = r["ER"][n + 1, :n] @ y0 + r["ER"][n + 1, n]
        assert abs(yld_rl - r["yld"]) < 1e-9
    print("two-phase cycle: order is a phase shift, not a different cycle")

    # 7. Filter with no harvest: score the transient. Time for outlet flux
    #    to reach half the feed, from a clean bed, under constant loading.
    for m in (1, 2):
        A, b, e = gen(m, K_LOAD, FEED); n = len(b)
        ts = np.linspace(0.05, 400, 8000); t_half = None
        for t in ts:
            E = phase_map(A, b, e, t)
            x = E[:n, n]
            if e @ x >= 0.5 * FEED:
                t_half = t; kept = FEED * t - E[n + 1, n]; break
        print(f"model {m}: outlet reaches 50% of feed at {t_half:.2f} h, "
              f"{kept:.3f} mg retained by then")

    # 8. Hidden-state labels. Fit each condition separately with free hidden
    #    inventories and the two bound pools can come back in either order.
    #    P swaps them in the recovery model. That model is still an admissible
    #    compartment system and reproduces the step-down calibration from the
    #    fully loaded bed exactly, but composing it with the load model under
    #    an identity link between the two state vectors changes the prediction.
    AL, bL, eL = gen(2, K_LOAD, FEED); AR, bR, eR = gen(2, K_REC, 0.0)
    xs = -np.linalg.solve(AL, bL)
    P = np.array([[1, 0, 0], [0, 0, 1], [0, 1, 0]], float)
    AR2 = P @ AR @ P
    off = AR2 - np.diag(np.diag(AR2))
    assert off.min() >= 0 and np.allclose(AR2.sum(0), -eR, atol=1e-12)
    for t in (0.5, 3.0, 30.0):                       # step-down calibration
        o1 = eR @ (expm(AR * t) @ xs); o2 = eR @ (expm(AR2 * t) @ (P @ xs))
        assert abs(o1 - o2) < 1e-10

    def composed(ARx, tl=3.0, tr=3.0):
        n = 3
        EL = phase_map(AL, bL, eL, tl); ER = phase_map(ARx, bR, eR, tr)
        ML, cL, MR, cR = EL[:n, :n], EL[:n, n], ER[:n, :n], ER[:n, n]
        x0 = np.linalg.solve(np.eye(n) - MR @ ML, MR @ cL + cR)
        x1 = ML @ x0 + cL
        return ER[n + 1, :n] @ x1 + ER[n + 1, n]

    w_true, w_alt = composed(AR), composed(AR2)
    print(f"composed yield at 3 h dwells: {w_true:.4f} mg with a shared state, "
          f"{w_alt:.4f} mg with swapped pool labels")
    assert abs(w_true - w_alt) > 0.05


if __name__ == "__main__":
    main()
    review_checks()
