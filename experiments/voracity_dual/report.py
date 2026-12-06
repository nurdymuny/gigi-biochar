"""Tables and figures from the complete archived-input comparison."""
import argparse
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from .run import HERE, METHODS

LABELS = dict(ols="Original OLS", v1="Voracity V1", forward="QR forward OLS",
              forward_swap="OLS + swap", backward="Backward alone", hybrid="Forward/backward",
              v2="Voracity V2", oracle="Exhaustive oracle")


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--results",type=Path,default=HERE/"evidence/frame-bound-140/results.json")
    parser.add_argument("--output",type=Path,default=HERE)
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    data=json.loads(args.results.read_text(encoding="utf-8"))
    summaries=data["summary"]["methods"]
    lines=["# Voracity V2 results on the unchanged 140 problems", "",
        "V2 recovers all 140 planted supports and reaches the exhaustive observed-loss optimum on every case. The newly added OLS-plus-swap comparator recovers 138; it explains most of the gain over plain greedy. V2 is slower than OLS-plus-swap. These are synthetic, previously examined problems, not an external validation set.","",
        "| Method | Exact support | Observed optimum | Mean clean error | Recall | Cold ms | Compact-query ms | Median fits |",
        "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for method in METHODS:
        row=summaries[method]
        compact="—" if row["median_compact_ms"] is None else f"{row['median_compact_ms']:.3f}"
        lines.append(f"| {LABELS[method]} | {row['exact_support_count']}/140 | {row['optimum_count']}/140 | {row['mean_clean_error']:.8f} | {row['mean_recall']:.2%} | {row['median_cold_ms']:.3f} | {compact} | {row['median_fits']:.0f} |")
    comparison=data["summary"]["comparisons"]["forward_swap"]
    lines += ["",f"V2 vs OLS-plus-swap: **2 wins, 138 ties, 0 losses** in both clean error and recall. Median paired cold runtime ratio: **{comparison['median_paired_cold_ratio']:.2f}x**; compact-query ratio: **{comparison['median_paired_compact_ratio']:.2f}x**.",
        "Precision equals recall on this cohort; it is not independent corroboration. Per-family bootstrap intervals and every timing sample are in the result JSON. The pooled improvement interval reaches zero and does not establish a broad population advantage.","",
        "![Recovery and timing comparison](comparison.svg)","","## The two cases beyond swap refinement","",
        "| Case | True atoms | OLS + swap | V2 | Swap clean error | V2 clean error |","|---|---|---|---|---:|---:|"]
    for row in data["rows"]:
        old,new=row["methods"]["forward_swap"],row["methods"]["v2"]
        if not old["exact_support"]:
            lines.append(f"| {row['name']} | {row['truth']} | {old['selected']} | {new['selected']} | {old['clean_error']:.8f} | {new['clean_error']:.8f} |")
    branches={branch:sum(r["methods"]["v2"]["selected_branch"]==branch for r in data["rows"]) for branch in ("forward","backward")}
    changed=sum(r["methods"]["v2"]["work"]["accepted_swaps"]>0 for r in data["rows"])
    lines += ["",f"All 140 dictionaries pass the backward eligibility checks. V2 selects the forward candidate on {branches['forward']} cases and the backward candidate on {branches['backward']}. Its final swap pass changes {changed} answers on this cohort. Backward alone already attains the same quality here; the hybrid's forward safeguard and swap machinery earn their place in separate noisy development controls, not an additional headline improvement.","",
        "## What was tested separately","",
        "- Double distractor with 15 orthogonal filler atoms: OLS-plus-swap remains at loss 9/41; backward and V2 recover the true pair. This is a separate control, not part of the 140 denominator.",
        "- A noisy coherent fixture makes backward worse than forward, so the retained forward answer matters. Another needs a swap after selecting the better forward/backward answer.",
        "- Wide, rank-deficient and excessively ill-conditioned dictionaries produce named backward refusals. V2 still returns forward-plus-swap. A forward-expanded superset policy for wide dictionaries is not implemented.",
        "- Prepared-state tests retain perpendicular energy and reject a projection from a different dictionary or QR frame, including a sign-flipped representation of the same dictionary.","",
        "Fourteen tests pass. Nine actual source removals each cause one assertion failure and zero errors. The rank-removal test verifies the required named refusal; the independent condition guard still blocks that mutant's input. The original and restored suites pass. Independent direct-refit backward and swap implementations reproduce the decisions on all 140 problems.","",
        "## Timing interpretation","",
        "Cold measurements include geometry preparation and projection for compressed policies. Compact timings exclude both for every compact policy. Original V1/OLS return full-coordinate fit objects; compact policies return coefficients and loss. Full-coordinate reconstruction for quality scoring is outside the timer. These are implementation timings, not proof of asymptotic dominance.",
        "Each method is run five times in shuffled order with one-thread BLAS. All within-invocation caches are rebuilt for each query. Run-to-run absolute timings vary; the first run is retained and is not treated as a separate quality sample. The explicit frame-binding correction changes provenance, not search or inputs.",
        "The implementation refactors QR at each deletion and therefore does not claim an O(p^3) downdate implementation. At this problem size even the exhaustive oracle is competitive with the full hybrid. No speed win over OLS-plus-swap is claimed.","",
        "See [reproduction instructions](README.md), [response to the review and mathematics](REVIEW_RESPONSE.md), [frozen protocol](PROTOCOL.md), and [raw results](evidence/frame-bound-140/results.json)."]
    (args.output/"RESULTS.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    plt.rcParams.update({"font.size":10,"font.family":"DejaVu Sans","svg.fonttype":"none"})
    fig, axes=plt.subplots(1,2,figsize=(12,6),layout="constrained")
    y=np.arange(len(METHODS))
    colors=["#057a80" if m=="v2" else "#ad603d" if m=="forward_swap" else "#98a3ac" for m in METHODS]
    axes[0].barh(y,[summaries[m]["exact_support_count"] for m in METHODS],color=colors)
    axes[0].set(yticks=y,yticklabels=[LABELS[m] for m in METHODS],xlabel="Exact supports recovered / 140",xlim=(0,157),title="Quality: the stronger baseline matters")
    for i,m in enumerate(METHODS):
        axes[0].text(summaries[m]["exact_support_count"]+1,i,str(summaries[m]["exact_support_count"]),va="center")
    axes[0].invert_yaxis()
    axes[1].barh(y-.15,[summaries[m]["median_cold_ms"] for m in METHODS],height=.28,color="#98a3ac",label="Cold call")
    eligible=[i for i,m in enumerate(METHODS) if summaries[m]["median_compact_ms"] is not None]
    axes[1].barh(np.array(eligible)+.15,[summaries[METHODS[i]]["median_compact_ms"] for i in eligible],height=.28,color="#057a80",label="Compact query")
    axes[1].set(yticks=y,yticklabels=[LABELS[m] for m in METHODS],xlabel="Median milliseconds",title="Time: preprocessing is reported separately")
    axes[1].invert_yaxis()
    axes[1].legend(loc="upper center",bbox_to_anchor=(.5,-.12),ncol=2)
    fig.suptitle("Voracity V2 | same 140 archived mixtures, no new rows in the denominator",fontsize=13)
    fig.savefig(args.output/"comparison.svg")
    fig.savefig(args.output/"comparison.png",dpi=160)
    plt.close(fig)
    path=args.output/"comparison.svg"
    path.write_text("\n".join(s.rstrip() for s in path.read_text(encoding="utf-8").splitlines())+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
