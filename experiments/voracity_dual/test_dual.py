from dataclasses import replace
from itertools import combinations
import unittest
import numpy as np
from .algorithm import PreparedDictionary, Solver, frame_key, query, solve
from .controls import pair, coherent
from .reference import backward, swaps
from ..voracity_search.algorithm import Problem
from ..voracity_search.reference import fit


def solver_for(problem):
    prepared = PreparedDictionary.prepare(problem.dictionary)
    return Solver(prepared, prepared.project(problem.observation, problem.noise_bound), problem.budget)


class DualTests(unittest.TestCase):
    def test_dual_escapes_double_distractor_swap_trap(self):
        problem, truth = pair(double=True, fillers=15)
        ordinary = solve(problem, "forward_swap")
        self.assertEqual(ordinary.fit.support, (2, 3))
        self.assertAlmostEqual(ordinary.fit.loss, 9/41, places=12)
        result = solve(problem)
        self.assertEqual(result.fit.support, truth)
        self.assertLess(result.fit.loss, 1e-20)
        self.assertEqual(result.selected_branch, "backward")

    def test_dual_cost_matches_direct_deletions(self):
        problem, _ = coherent(7)
        solver = solver_for(problem)
        support = tuple(range(problem.dictionary.shape[1]))
        costs = solver.deletion_costs(support)
        original = fit(problem, support)[0]
        measured = np.array([fit(problem, tuple(j for j in support if j != i))[0]-original for i in support])
        np.testing.assert_allclose(costs, measured, rtol=1e-9, atol=1e-12)

    def test_swaps_improve_the_hybrid(self):
        problem, _ = coherent(0)
        before = solve(problem, "hybrid")
        after = solve(problem, "v2")
        self.assertEqual(before.fit.support, (2, 4, 8))
        self.assertEqual(after.fit.support, (2, 4, 6))
        self.assertLess(after.fit.loss, before.fit.loss-.01)
        self.assertGreater(after.work["accepted_swaps"], 0)
        for entry in after.trace:
            if entry["operation"] == "swap":
                self.assertLess(entry["after_loss"], entry["before_loss"]-1e-12)

    def test_forward_guard_when_backward_is_worse(self):
        problem, _ = coherent(1)
        forward = solve(problem, "forward")
        reverse = solve(problem, "backward")
        self.assertGreater(reverse.fit.loss, forward.fit.loss+.001)
        hybrid = solve(problem, "hybrid")
        self.assertEqual(hybrid.fit.support, forward.fit.support)
        self.assertEqual(hybrid.selected_branch, "forward")

    def test_condition_refusal_is_explicit(self):
        d = np.array([[1., 1.], [0., 1e-8], [0., 0.]])
        d /= np.linalg.norm(d, axis=0)
        problem = Problem(d, np.array([0., 1., 0.]), 1)
        reverse = solve(problem, "backward")
        self.assertEqual(reverse.backward_status, "refused_condition_limit")
        self.assertIsNone(reverse.fit)
        hybrid = solve(problem)
        self.assertEqual(hybrid.backward_status, "refused_condition_limit")
        self.assertEqual(hybrid.fit.support, solve(problem, "forward_swap").fit.support)
        self.assertEqual(solve(pair()[0], "backward").backward_status, "eligible_completed")

    def test_rank_refusal_is_named_before_condition(self):
        problem = Problem(np.array([[1., 1.], [0., 0.], [0., 0.]]), np.array([1., 0., 0.]), 1)
        result = solve(problem, "backward")
        self.assertEqual(result.backward_status, "refused_rank_deficient")
        self.assertIsNone(result.fit)

    def test_wide_dictionary_returns_valid_forward_fallback(self):
        d = np.array([[1., 0., 1/np.sqrt(2)], [0., 1., 1/np.sqrt(2)]])
        problem = Problem(d, np.array([1., .2]), 1)
        reverse = solve(problem, "backward")
        self.assertEqual(reverse.backward_status, "refused_wide_dictionary")
        self.assertIsNone(reverse.fit)
        result = solve(problem)
        self.assertEqual(result.backward_status, "refused_wide_dictionary")
        self.assertEqual(result.fit.support, (0,))
        self.assertAlmostEqual(result.fit.loss, .04, places=12)

    def test_perpendicular_energy_is_preserved(self):
        problem = Problem(np.eye(3)[:, :2], np.array([1., 0., .25]), 1)
        result = solve(problem)
        self.assertAlmostEqual(result.fit.loss, .0625, places=12)
        self.assertEqual(result.residual_route, "unresolved_residual")
        solver = solver_for(problem)
        for n in range(3):
            for support in combinations(range(2), n):
                self.assertAlmostEqual(solver.fit(support).loss, fit(problem, support)[0], places=12)

    def test_dictionary_binding_rejects_stale_projection(self):
        problem, _ = pair()
        prepared = PreparedDictionary.prepare(problem.dictionary)
        observation = prepared.project(problem.observation)
        modified = problem.dictionary.copy()
        modified[:, 0] *= -1
        other = PreparedDictionary.prepare(modified)
        with self.assertRaisesRegex(ValueError, "different dictionary"):
            query(other, observation, 2)
        self.assertEqual(query(prepared, observation, 2).fit.support, (0, 1))
        self.assertFalse(prepared.r.flags.writeable)
        self.assertFalse(observation.coordinates.flags.writeable)
        # Same dictionary, different QR signs: old w must not be reused.
        signs = np.ones(prepared.r.shape[0])
        signs[0] = -1
        new_q, new_r = prepared.q*signs, prepared.r*signs[:, None]
        np.testing.assert_allclose(new_q @ new_r, problem.dictionary, atol=1e-12)
        changed_frame = replace(prepared, q=new_q, r=new_r,
                                key=frame_key(problem.dictionary, new_q, new_r))
        with self.assertRaisesRegex(ValueError, "different dictionary"):
            query(changed_frame, observation, 2)

    def test_swaps_reject_equal_loss_moves(self):
        problem = Problem(np.eye(2), np.ones(2), 1)
        solver = solver_for(problem)
        start = solver.fit((1,))
        result, status = solver.swaps(start)
        self.assertEqual(result.support, (1,))
        self.assertEqual(status, "local_optimum")
        self.assertEqual(solver.work["accepted_swaps"], 0)

    def test_independent_backward_and_swap_references(self):
        for seed in (0, 1, 4, 7):
            problem, _ = coherent(seed)
            reference_support, value, steps = backward(problem)
            actual = solve(problem, "backward")
            self.assertEqual(actual.fit.support, reference_support)
            self.assertAlmostEqual(actual.fit.loss, value[0], places=11)
            self.assertEqual([r[0] for r in steps], [r["removed"] for r in actual.trace])
            hybrid = solve(problem, "hybrid")
            support, value = swaps(problem, hybrid.fit.support)
            actual = solve(problem)
            self.assertEqual(actual.fit.support, support)
            self.assertAlmostEqual(actual.fit.loss, value[0], places=11)

    def test_all_planted_controls_recover(self):
        for settings in ({}, {"epsilon":.5}, {"double":True}, {"two":True}, {"two":True,"fillers":15}):
            problem, truth = pair(**settings)
            result = solve(problem)
            self.assertEqual(result.fit.support, truth)
            self.assertLess(result.fit.loss, 1e-20)

    def test_compact_query_needs_no_row_coordinate_access(self):
        problem, truth = pair(two=True)
        prepared = PreparedDictionary.prepare(problem.dictionary)
        observation = prepared.project(problem.observation)
        query_only = replace(prepared, q=np.empty((0, 0)))
        actual = query(query_only, observation, problem.budget)
        self.assertEqual(actual.fit.support, truth)
        self.assertLess(actual.fit.loss, 1e-20)

    def test_zero_budget_and_invalid_observation(self):
        problem = Problem(np.eye(3), np.array([1., 2., 0.]), 0)
        result = solve(problem)
        self.assertEqual(result.fit.support, ())
        self.assertAlmostEqual(result.fit.loss, 5.)
        prepared = PreparedDictionary.prepare(np.eye(3))
        with self.assertRaisesRegex(ValueError, "finite"):
            prepared.project(np.array([0., float("nan"), 0.]))
        with self.assertRaisesRegex(ValueError, "noise_bound"):
            prepared.project(np.ones(3), -1.)


if __name__ == "__main__":
    unittest.main()
