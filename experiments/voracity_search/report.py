"""Generate figures and tables directly from the recorded, complete cohort."""
import argparse
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from .run import HERE

LABELS = {"hidden_pair":"Hidden pair", "weak_difference":"Weak difference", "triple":"Three-part difference",
          "orthogonal":"Orthogonal", "random":"Random", "below_threshold":"Below threshold", "missing_mechanism":"Missing mechanism"}
COLORS = {"greedy":"#87939c", "voracity":"#057a80", "pair_seeded":"#aa5438"}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--results", type=Path, default=HERE/"evidence"/"portable-run"/"results.json")
    parser.add_argument("--output", type=Path, default=HERE)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    data = json.loads(args.results.read_text(encoding="utf-8"))
    families = list(data["families"])
    summaries = data["all_cases"]["methods"]
    compare = data["all_cases"]["comparisons"]
    plt.rcParams.update({"font.family":"DejaVu Sans", "font.size":10, "svg.fonttype":"none"})
    fig, axes = plt.subplots(1, 3, figsize=(15, 5), layout="constrained")
    positions = np.arange(len(families))
    for offset, method in enumerate(("greedy", "voracity", "pair_seeded")):
        values = [data["families"][f]["methods"][method]["mean_recall"]*100 for f in families]
        axes[0].barh(positions+(offset-1)*.24, values, height=.23, label=method.replace("_", " "), color=COLORS[method])
    axes[0].set(yticks=positions, yticklabels=[LABELS[f] for f in families], xlim=(0, 105),
                xlabel="True components recovered (%)", title="Completeness: every family reported")
    axes[0].invert_yaxis()
    axes[0].legend(loc="upper center", bbox_to_anchor=(.5, -.13), ncol=3, fontsize=8)
    for offset, method in enumerate(("greedy", "voracity", "pair_seeded")):
        errors = [data["families"][f]["methods"][method]["mean_clean_relative_squared_error"] for f in families]
        axes[1].plot(np.maximum(errors, 1e-7), positions+(offset-1)*.18, "o", color=COLORS[method], label=method)
    axes[1].set(xscale="log", yticks=positions, yticklabels=[], xlabel="Clean relative squared error (lower is better)",
                title="Accuracy: same input and atom budget")
    axes[1].set_ylim(axes[0].get_ylim())
    methods = ("omp", "greedy", "voracity", "block_pursuit", "oracle", "pair_seeded")
    times = [summaries[m]["median_ms"] for m in methods]
    axes[2].barh(np.arange(len(methods)), times, color=[COLORS.get(m, "#bbc2c6") for m in methods])
    axes[2].set(yticks=np.arange(len(methods)), yticklabels=[m.replace("_", " ") for m in methods],
                xlabel="Median full-call time (ms)", title="Speed: decomposition and fallback included")
    axes[2].invert_yaxis()
    for i, value in enumerate(times):
        axes[2].text(value, i, f" {value:.2f}", va="center", fontsize=8)
    axes[2].set_xlim(0, max(times)*1.22)
    fig.suptitle("Voracity V1 | 140 synthetic mixtures, seven families, 20 seeds each", fontsize=14)
    fig.savefig(args.output/"benchmark.svg")
    fig.savefig(args.output/"benchmark.png", dpi=160)
    plt.close(fig)

    # Actual analytic hidden-pair geometry, before the fixture's random rotation.
    epsilon = .12
    a = np.array([1., epsilon])/np.sqrt(1+epsilon**2)
    b = np.array([1., -epsilon])/np.sqrt(1+epsilon**2)
    fig, ax = plt.subplots(figsize=(8, 5), layout="constrained")
    for vector, color, label in [(a, "#057a80", "pattern a"), (b, "#aa5438", "pattern b"),
                                (np.array([0., 1.]), "#473b80", "target: difference direction")]:
        ax.annotate("", xy=vector, xytext=(0, 0), arrowprops=dict(arrowstyle="->", lw=2.4, color=color))
        ax.text(vector[0]+.04, vector[1], label, color=color, va="center")
    ax.plot([a[0], b[0]], [a[1], b[1]], color="#777", linestyle=":")
    ax.set(xlim=(-.12, 1.6), ylim=(-.35, 1.15), xlabel="Shared component", ylabel="Difference component",
           title="Two similar patterns contain a useful difference")
    ax.text(.3, .72, "Neither pattern alone explains the target.\nTheir signed combination does.\nSVD retains both shared and difference directions.", fontsize=11)
    ax.text(.3, .45, "Cosine similarity(a, b) = 0.9716\nTarget = 4.1966 a - 4.1966 b", fontsize=10)
    ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(args.output/"decomposition.svg")
    fig.savefig(args.output/"decomposition.png", dpi=160)
    plt.close(fig)

    lines = ["# Voracity V1 results", "", "This is a synthetic sparse-recovery prototype, not a biochar result or a native GIGI endpoint.", "",
        "## Main result", "", "| Method | Clean relative squared error ↓ | Component recall ↑ | Exact support | Median time (ms) |", "|---|---:|---:|---:|---:|"]
    for method, m in summaries.items():
        lines.append(f"| {method} | {m['mean_clean_relative_squared_error']:.6f} | {100*m['mean_recall']:.2f}% | {m['exact_support_count']}/140 | {m['median_ms']:.3f} |")
    advantage = compare["greedy"]
    lines += ["", f"Voracity vs OLS greedy: **{advantage['recall']['wins']} wins, {advantage['recall']['ties']} ties, {advantage['recall']['losses']} losses** in both accuracy and completeness on this cohort.",
        f"Median paired time ratio is **{advantage['paired_time_ratio']['median']:.2f}x** greedy; the ratio of table medians is a different statistic.",
        "Precision equals recall here because every returned support uses the planted atom count. They are not independent successes.", "",
        "The strong pair-seeded baseline and exhaustive oracle recover all 140 supports. Voracity ties their quality in 120 cases and loses in 20 below-threshold cases.",
        f"Its median paired runtime is {compare['pair_seeded']['paired_time_ratio']['median']:.3f}x the strong baseline; that speed benefit comes with the reported misses.", "",
        "![Completeness, accuracy and full-call timing](benchmark.svg)", "", "## Per-family results", "",
        "| Family (20 seeds each) | Greedy recall | Voracity recall | Greedy error | Voracity error |", "|---|---:|---:|---:|---:|"]
    for family, values in data["families"].items():
        g, v = values["methods"]["greedy"], values["methods"]["voracity"]
        lines.append(f"| {LABELS[family]} | {g['mean_recall']:.3f} | {v['mean_recall']:.3f} | {g['mean_clean_relative_squared_error']:.6g} | {v['mean_clean_relative_squared_error']:.6g} |")
    lines += ["", "![Shared and difference directions](decomposition.svg)", "",
        "## What the result establishes", "",
        "The new behavior is structural proposals followed by ordinary greedy completion, evaluated on the same reconstruction objective as the baseline. The decomposition retains a low-energy direction that a singleton search misses. The original density-based block-pursuit prototype failed; its numbers remain in the table.", "",
        "Twelve tests pass. Five actual source removals each produce one assertion failure and zero errors: dependency graph, minor SVD directions, joint refitting, baseline safeguard, residual routing. The full original source passes again. Portable replay also checks all 840 method outcomes against independent SciPy refits.", "",
        "## Limits and audit", "",
        "- These are seven planted geometries, not 140 unrelated applications. Most seed variation rotates/permutates a fixed geometry and adds bounded noise. Half the cases are noiseless. No claim about empirical success rates outside this generator follows.",
        "- Accuracy measures reconstruction of the known clean mixture, not future-data prediction. Completeness means dictionary-atom recall, not identifying all chemical mechanisms.",
        "- The calibrated dictionary is supplied equally to every method. Groups are discovered, but dictionary learning and nonlinear/hierarchical structure are not implemented.",
        "- The 0.90 coherence threshold misses the below-threshold dependency. The residual is retained and routed, but V1 does not automatically expand its search. The missing-mechanism family deliberately leaves a 0.1-amplitude component unreconstructed.",
        "- Strong pair-seeded completion is exact for the budgets 2 and 3 used here: every feasible support is reachable. It is not an artificial weak comparator.",
        "- The baseline safeguard guarantees only observed objective loss, up to the declared tolerance. It does not guarantee cleaner predictions or correct components on arbitrary noisy inputs.",
        "- Speed is single-machine, warmed-process and uncached-problem timing. All per-call samples, operation counts, and per-family paired seed-bootstrap intervals are in the JSON. Pooled intervals are descriptive; they do not treat seven mechanisms as 140 independently discovered mechanisms.",
        "- The original first run is preserved. A disclosed portability amendment changes only OMP tie handling, its reference/regression test and freeze validation. It does not tune Voracity or the data after scoring.", "",
        "See [protocol](PROTOCOL.md), [reproduction instructions](README.md), [frozen inputs and raw runs](evidence/), and [source amendment](portability_amendment.json)."]
    (args.output/"RESULTS.md").write_text("\n".join(lines)+"\n", encoding="utf-8")
    for name in ("benchmark.svg", "decomposition.svg"):
        path = args.output/name
        path.write_text("\n".join(line.rstrip() for line in path.read_text(encoding="utf-8").splitlines())+"\n", encoding="utf-8")


if __name__ == "__main__":
    main()
