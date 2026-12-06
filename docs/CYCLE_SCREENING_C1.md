# C1 live execution addendum

The v0.3 cycle-screening specification and frozen C0 controls are unchanged. C1 now executes those planted models through the live forced-response and response-trace endpoints, with an independent SciPy comparison.

The final run passed 12 unchanged C0 tests and 11 added live checks, across 470 HTTP calls. Maximum per-cycle yield disagreement over 48 cycles was 4.22e-14 mg. Both implementations rejected 7/7 invalid requests and accepted 2/2 valid requests. This is numerical agreement, not a demonstrated predictive advantage over validated SciPy.

The final workflow catches ten actual Python source mutations; seven independently rebuilt native Rust mutants are also caught. The nine original C0 mutations were rerun unchanged. The same fixed noise trials, shared-state alignment controls, ambiguity rule, tracer conditioning and finite-time settling controls remain in force. Added checks explicitly exercise native near-alias/transport curves and state carry across HTTP request boundaries.

Implementation, exact commands, attribution, limitations and archived evidence: [C1 README](../experiments/cycle_screening_c1/README.md). The record distinguishes the initial freeze from later additive coverage amendments. Laboratory calibration and independent cycle scoring remain outstanding.
