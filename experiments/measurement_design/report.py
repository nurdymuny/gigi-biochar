"""Render the complete paired results without rerunning or selecting cases."""
import argparse,json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--results",type=Path,required=True); ap.add_argument("--output",type=Path,required=True)
    args=ap.parse_args(); report=json.loads(args.results.read_text())
    assert report["passed"] and report["tests_run"]==15
    rows=report["results"]["comparison"]; assert len(rows)==14
    args.output.mkdir(parents=True,exist_ok=True)
    methods=["geometry","greedy","strong","exhaustive","uniform"]
    lines=["# D0: Voracity measurement-design results","",
        "All cases are planted. None is a newly calibrated real biochar. The original",
        "14-case protocol and the later geometry amendment are retained separately.","",
        "Voracity is native posterior-weighted Hellinger-spread greedy selection with",
        "singleton/pair lookahead. Standard information design uses a different objective.",
        "All methods receive the same finite priors, likelihoods, costs and constraints.","",
        "## Complete paired scores","",
        "Expected information about model identity, in bits (larger is better).",
        "These are exact averages under the supplied finite prior/likelihood model,",
        "not empirical confidence intervals or an estimate of laboratory performance.","",
        "| Planted case | Voracity | Greedy EIG | Strong EIG | Exhaustive EIG | Uniform |",
        "|---|---:|---:|---:|---:|---:|"]
    for row in rows:
        lines.append("| "+row["name"]+" | "+" | ".join(f'{row[k]["information_bits"]:.6f}' for k in methods)+" |")
    lines+=["","![All paired scores](comparison.svg)","",
        "## What the comparison establishes",""]
    for baseline,label in [("greedy","plain greedy"),("strong","pair-seeded greedy"),("uniform","uniform")]:
        delta=np.array([r["geometry"]["information_bits"]-r[baseline]["information_bits"] for r in rows])
        lines.append(f'- Against {label}: {int((delta>1e-10).sum())} higher, {int((abs(delta)<=1e-10).sum())} tied, {int((delta < -1e-10).sum())} lower information scores.')
    lines+=["","The strong baseline equals exhaustive information design in all 14 cases.",
        "The native exhaustive mode agrees with the independent NumPy/SciPy oracle.",
        "Voracity agrees with the independent square-root implementation in all 14.",
        "Thus this is a new verified GIGI capability, not a demonstrated advantage",
        "over the strongest standard design method.","",
        "The loss at complementary_0.15 is retained: Voracity selects the cheaper",
        "single decoy for 0.118709 bits at cost 1; the strong baseline selects the",
        "complementary pair for 0.180893 bits at cost 2. Marginal gain per cost can",
        "commit too early. Geometric lookahead does not eliminate this greedy weakness.",
        "That also puts Voracity below uniform's 0.139437 expected bits in this case.",
        "The alias case stops at cost 0 for all informed methods; uniform spends 1",
        "and learns nothing. Inspect costs, not just information.","",
        "## Cost and prediction scores","",
        "Model Brier is the expected multiclass probability Brier loss (smaller is",
        "better). P72 MSE is the posterior-mean squared error for the planted",
        "72-hour release target, in mg^2. Selection never reads that target.","",
        "| Case | Method | Cost | Model Brier | P72 MSE |",
        "|---|---|---:|---:|---:|"]
    for row in rows:
        for method in methods:
            score=row[method]; mse=score.get("release_72h_mse_mg2")
            lines.append(f'| {row["name"]} | {method} | {score["cost"]:.3f} | {score["model_brier"]:.6f} | '+(f'{mse:.6f}' if mse is not None else "n/a")+" |")
    lines+=["","Full precision, selected assays, conditional resolution probability and",
        "expected wrong-confident-decision probability are in results/results.json.",
        "The .95 resolution score is conditional on the supplied family/prior, not",
        "frequentist coverage or assurance against omitted mechanisms.","",
        "## Geometry changes actual decisions","",
        "The objective control deliberately separates Hellinger and information",
        "rankings. Voracity picks an intermittent, fully revealing assay (spread .12,",
        "information .24 bits); information design picks a symmetric noisy assay",
        "(spread .10, information 0.278072 bits). This is evidence of different",
        "behavior, not a win for Voracity on the information metric.","",
        "After opposite outcomes of a shared-nuisance calibration, the live engine",
        "recommends different assays: left after low, right after high. Freezing",
        "the posterior breaks that branch test. This proves online replanning",
        "on this planted state, not a hard real-time control guarantee.","",
        "![Geometric selection and observation update](geometry.svg)","",
        "## Native removal audit","",
        "Ten distinct compiled source mutants are caught across eleven single-test",
        "live runs, each with one assertion failure and zero errors. All tested HTTP",
        "calculations execute successfully; compilation failure or an HTTP refusal",
        "cannot count as a detected algorithm mutation. One posterior mutant is",
        "checked by both a posterior-value gate and the online-branch gate.",
        "The original bytes are restored and the full 15-test live suite passes.",
        "See evidence_manifest.json, evidence.zip and verify_evidence.py.","",
        "## Interpretation for the biochar project","",
        "GIGI now can choose measurements from declared model predictions and revise",
        "that choice after observing results. This goes beyond matching SciPy's ODE",
        "solution, but it is standard mathematical design implemented and audited",
        "inside GIGI. The present study demonstrates no unique scientific advantage",
        "over the strong information-design reference.","",
        "Turning these into real assay recommendations still requires independent",
        "release/transport calibration, justified noise distributions, shared-state",
        "identification and actual costs. Existing C2 source data and conclusions",
        "are unchanged. No laboratory savings or new chemical mechanism is claimed.","",
        "Established model-discrimination design: [Vanlier et al. (2014)](https://doi.org/10.1186/1752-0509-8-20).",
        "The frozen geometry amendment was added after the initial non-geometric",
        "D0 run, in response to the user's steering, before scoring Voracity.",""]
    (args.output/"RESULTS.md").write_text("\n".join(lines),encoding="utf-8")
    plt.rcParams.update({"svg.fonttype":"none","font.family":"DejaVu Sans","font.size":10})
    fig,ax=plt.subplots(figsize=(12,7.5))
    y=np.arange(len(rows)); labels=[r["name"] for r in rows]
    for offset,key,label,color,marker in [(-.18,"geometry","Voracity","#c44429","o"),(0,"greedy","Greedy EIG","#777777","x"),
        (.18,"strong","Strong EIG = exhaustive","#185c88","s"),(.33,"uniform","Uniform","#008575",".")]:
        ax.scatter([r[key]["information_bits"] for r in rows],y+offset,label=label,c=color,marker=marker,s=35)
    ax.set_yticks(y,labels); ax.invert_yaxis(); ax.set_xlabel("Expected model information (bits; higher is better)")
    ax.set_title("All 14 planted designs — no fitted biochar or laboratory outcomes")
    ax.grid(axis="x",alpha=.2); ax.legend(loc="lower right"); fig.tight_layout()
    fig.savefig(args.output/"comparison.svg",metadata={"Date":None}); plt.close(fig)
    fig,ax=plt.subplots(figsize=(11,5)); ax.set_xlim(0,11); ax.set_ylim(0,5); ax.axis("off")
    def box(x,y,text,color="#edf3f7"):
        ax.text(x,y,text,ha="center",va="center",bbox=dict(boxstyle="round,pad=.6",fc=color,ec="#24465b"),fontsize=11)
    box(2,3.7,"Shared model + nuisance states\nA0, A1, B0, B1")
    box(5.8,3.7,"Predict responses\nIntegrate nuisance within model")
    box(9.1,3.7,"Square-root coordinates\nCompare Hellinger spread")
    box(5.8,1.9,"Consume calibration outcome\nBayesian posterior update","#fbeee7")
    box(3,0.55,"Observed low → left assay")
    box(8.6,0.55,"Observed high → right assay")
    for a,b in [((3.25,3.7),(4.3,3.7)),((7.3,3.7),(7.8,3.7)),((9.1,3.1),(6.8,2.25)),
                ((5.1,1.5),(3.4,.9)),((6.5,1.5),(8.1,.9))]:
        ax.annotate("",xy=b,xytext=a,arrowprops=dict(arrowstyle="->",lw=1.7,color="#24465b"))
    ax.set_title("Voracity: geometry is rebuilt after evidence arrives\nPlanted branch control; full observation ledger supplied on each request",fontsize=13)
    fig.tight_layout(); fig.savefig(args.output/"geometry.svg",metadata={"Date":None}); plt.close(fig)
    for p in args.output.glob("*.svg"):
        p.write_text("\n".join(line.rstrip() for line in p.read_text(encoding="utf-8").splitlines())+"\n",encoding="utf-8")
if __name__=="__main__": main()
