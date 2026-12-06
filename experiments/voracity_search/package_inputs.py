"""Archive exact frozen arrays so a different BLAS need not regenerate QR bits."""
from datetime import datetime, timezone
import json
from .run import HERE, digest, fingerprints
import numpy as np
from .fixtures import cohort


def main():
    cases = cohort()
    freeze = json.loads((HERE/"freeze.json").read_text(encoding="utf-8"))
    now = fingerprints(cases)
    assert now["sources"] == freeze["sources"]
    assert now["cases"] == freeze["cases"]
    path = HERE/"evidence"/"inputs.npz"
    with path.open("xb") as f:
        np.savez_compressed(f, dictionary=np.stack([c.problem.dictionary for c in cases]),
            observation=np.stack([c.problem.observation for c in cases]),
            clean=np.stack([c.clean for c in cases]), coefficients=np.stack([c.coefficients for c in cases]),
            names=np.array([c.name for c in cases]), families=np.array([c.family for c in cases]),
            seeds=np.array([c.seed for c in cases]), budgets=np.array([c.problem.budget for c in cases]),
            noise_bounds=np.array([c.problem.noise_bound for c in cases]))
    manifest = dict(created_utc=datetime.now(timezone.utc).isoformat(),
        purpose="Portable exact-input replay; original generator, source freeze and results unchanged",
        files={str(p.relative_to(HERE)).replace("\\", "/"): digest(p.read_bytes())
            for p in sorted((HERE/"evidence").rglob("*")) if p.is_file()},
        freeze_sha256=digest((HERE/"freeze.json").read_bytes()))
    (HERE/"evidence_manifest.json").write_text(json.dumps(manifest, indent=2)+"\n", encoding="utf-8")
    print(f"Archived {len(cases)} exact problems: {path.stat().st_size} bytes")


if __name__ == "__main__":
    main()
