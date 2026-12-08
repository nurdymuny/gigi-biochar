"""Optional scientific figure from the recorded C2 results; no refitting."""
import argparse,json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from . import core
def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--results",type=Path,required=True); ap.add_argument("--output",type=Path,required=True)
    args=ap.parse_args(); report=json.loads(args.results.read_text()); assert report["passed"]
    args.output.mkdir(parents=True,exist_ok=True)
    plt.rcParams.update({"svg.hashsalt":"biochar-c2-fixed","font.size":9})
    fig,axes=plt.subplots(2,3,figsize=(12,6.7),layout="constrained")
    raw=core.load()["wang"]
    for ax,r in zip(axes.flat,report["results"]["predictions"]["gigi"]):
        early=sorted([x for x in raw if x["material"]==r["material"] and x["time_h"]<=6],key=lambda x:x["time_h"])
        ax.axvspan(.45,6,color="#dbeafe",alpha=.5)
        ax.scatter([x["time_h"] for x in early],[x["q_mean_mg_g"] for x in early],color="#1d4ed8",label="Training means")
        ax.scatter(r["times_h"],r["observed"],marker="x",s=48,color="#111827",label="Withheld means")
        ax.plot(r["times_h"],r["predicted"],color="#b91c1c",marker=".",label="Fitted model / GIGI")
        ax.plot(r["times_h"],[r["carry_forward"]]*5,color="#15803d",linestyle="--",label="Carry forward 6 h")
        ax.axvline(6,color="#64748b",linestyle=":",linewidth=1)
        ax.set_xscale("log"); ax.set_xticks([.5,2,6,24,72],labels=["0.5","2","6","24","72"])
        ax.set_xlabel("Contact time (h, log axis)"); ax.set_ylabel("Net uptake (mg/g)")
        ax.set_title(r["material"]+(" — parameter at bound" if r["model"]["near_bound"] else ""))
        ax.grid(alpha=.2)
    handles,labels=axes.flat[0].get_legend_handles_labels()
    fig.legend(handles,labels,loc="outside lower center",ncol=4)
    fig.suptitle("Real biochar data: early one-rate fits fail to beat a simple baseline\nRetrospective mean prediction; no confidence intervals or cycle-safety claim",fontsize=12)
    fig.savefig(args.output/"heldout_predictions.svg",metadata={"Date":None})
    svg=args.output/"heldout_predictions.svg"
    svg.write_text("\n".join(line.rstrip() for line in svg.read_text(encoding="utf-8").splitlines())+"\n",encoding="utf-8")
    fig.savefig(args.output/"heldout_predictions.png",dpi=150)
    plt.close(fig)
if __name__=="__main__": main()
