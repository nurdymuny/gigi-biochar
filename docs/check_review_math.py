"""Analytic counterexamples for the research-spec review; no GIGI calls or chemical data.

Run: python docs/check_review_math.py
These checks establish mathematical possibilities, not empirical biochar mechanisms.
"""
import json
import math


def phase(x, input_value, duration=1.0):
    return input_value + (x - input_value) * math.exp(-duration)


def check():
    # One retained pool: dx/dt = u - x. Same dose and time, different order.
    ab = phase(phase(0.0, 2.0), 1.0)
    ba = phase(phase(0.0, 1.0), 2.0)
    predicted_gap = (1.0 - math.exp(-1.0)) ** 2
    assert math.isclose(ba - ab, predicted_gap, rel_tol=1e-14)
    assert ba > ab
    # Common clean flush: release is fully determined by measured starting state.
    flush = lambda x: x * (1.0 - math.exp(-1.0))
    assert math.isclose(flush(ba) - flush(ab), predicted_gap * (1.0 - math.exp(-1.0)), rel_tol=1e-14)

    # Linear cascade with zero inlet: s'=-s, c'=s-2c, s(0)=1, c(0)=0.
    # Its Euclidean symmetric part is negative definite: trace=-6, det=7.
    # Yet output c(t)=exp(-t)-exp(-2t) has an interior positive peak.
    t_peak = math.log(2.0)
    c_peak = math.exp(-t_peak) - math.exp(-2.0 * t_peak)
    assert math.isclose(c_peak, 0.25, abs_tol=1e-15)
    output_mass = lambda t: (1.0 - math.exp(-t)) ** 2
    inventory = lambda t: 2.0 * math.exp(-t) - math.exp(-2.0 * t)
    for t in (0.0, 0.2, t_peak, 2.0, 10.0):
        assert math.isclose(inventory(t) + output_mass(t), 1.0, abs_tol=1e-14)

    # Same piecewise-linear path, different physical timing.
    values = (0.0, 1.0, 0.0)
    area = lambda times: sum((times[i+1]-times[i])*(values[i+1]+values[i])/2 for i in range(2))
    fast_area, slow_area = area((0.0, 1.0, 2.0)), area((0.0, 3.0, 6.0))
    assert fast_area == 1.0 and slow_area == 3.0
    return {
        'scope': 'analytic synthetic controls; not GIGI execution or chemical validation',
        'one_pool_state_ab': ab,
        'one_pool_state_ba': ba,
        'one_pool_order_gap': ba - ab,
        'linear_contracting_system_output_peak': c_peak,
        'linear_output_peak_time': t_peak,
        'same_path_integral_fast': fast_area,
        'same_path_integral_slow': slow_area,
    }


if __name__ == '__main__':
    print(json.dumps(check(), indent=2, sort_keys=True))
