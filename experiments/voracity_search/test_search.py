import unittest
import numpy as np
from .algorithm import Problem, Solver, basis, choose_completed, discover, solve
from .fixtures import make_case
from .reference import oracle, singleton


class SearchTests(unittest.TestCase):
    def test_hidden_difference_needs_joint_proposal(self):
        case = make_case("hidden_pair", 42)
        greedy = solve(case.problem, "greedy")
        result = solve(case.problem)
        self.assertGreater(greedy.fit.loss, .3)
        self.assertEqual(result.fit.support, case.truth)
        self.assertLess(result.fit.loss, 1e-20)
        for step in result.trace:
            self.assertLessEqual(len(step["completed"]), case.problem.budget)
            self.assertTrue(set(step["seed"]).issubset(step["completed"]))

    def test_minor_directions_are_preserved(self):
        case = make_case("weak_difference", 44)
        result = solve(case.problem)
        self.assertEqual(result.fit.support, case.truth)
        self.assertLess(result.fit.loss, 1e-20)
        group = next(g for g in result.structure if len(g["atoms"]) == 2)
        self.assertEqual(group["rank"], 2)
        self.assertLess(group["reconstruction_error"], 1e-12)
        q = np.asarray(group["native_basis"])
        coordinates = np.asarray(group["atom_coordinates"])
        np.testing.assert_allclose(q @ coordinates, case.problem.dictionary[:, group["atoms"]], atol=1e-12)

    def test_shared_components_are_jointly_fitted(self):
        case = make_case("hidden_pair", 46)
        solver = Solver(case.problem)
        result = solver.fit(case.truth)
        np.testing.assert_allclose(result.coefficients, case.coefficients[list(case.truth)], atol=1e-10)
        self.assertLess(result.loss, 1e-20)

    def test_completed_baseline_cannot_be_displaced_by_worse_fit(self):
        case = make_case("orthogonal", 48)
        solver = Solver(case.problem)
        baseline = solver.greedy()
        bad_structural = solver.fit((case.truth[0],))
        self.assertGreater(bad_structural.loss, baseline.loss+.1)
        selected = choose_completed(solver, baseline, bad_structural)
        self.assertEqual(selected.support, baseline.support)
        good = choose_completed(solver, bad_structural, baseline)
        self.assertEqual(good.support, baseline.support)

    def test_unresolved_component_is_routed(self):
        case = make_case("missing_mechanism", 50)
        result = solve(case.problem)
        self.assertEqual(result.route, "unresolved_residual")
        self.assertAlmostEqual(np.linalg.norm(result.fit.residual), .1, places=11)
        np.testing.assert_allclose(result.fit.prediction+result.fit.residual, case.problem.observation, atol=1e-14)
        measured = solve(make_case("hidden_pair", 50).problem)
        self.assertEqual(measured.route, "within_declared_noise_bound")

    def test_structural_off_is_exactly_greedy(self):
        for family in ("hidden_pair", "triple", "random", "orthogonal"):
            case = make_case(family, 52)
            left = solve(case.problem, "greedy")
            right = solve(case.problem, structural=False)
            self.assertEqual(left.fit.support, right.fit.support)
            self.assertEqual(left.fit.loss, right.fit.loss)
            self.assertEqual(left.work, right.work)

    def test_rotation_and_atom_sign_invariance(self):
        case = make_case("hidden_pair", 54)
        q, _ = np.linalg.qr(np.random.default_rng(3).normal(size=(64, 64)))
        signs = np.where(np.arange(18)%2, -1., 1.)
        transformed = Problem(q @ (case.problem.dictionary*signs), q @ case.problem.observation, 2)
        result = solve(transformed)
        self.assertEqual(result.fit.support, case.truth)
        np.testing.assert_allclose(q.T @ result.fit.prediction, case.clean, atol=1e-12)
        # An exact correlation tie must not depend on array memory layout.
        p = Problem(np.array([[1., 0.], [0., 1.]]), np.ones(2), 1)
        self.assertEqual(solve(p, "omp").fit.support, (0,))
        for order in ("C", "F"):
            tied = Problem(np.array(case.problem.dictionary, order=order), case.problem.observation, 2)
            self.assertEqual(solve(tied, "omp").fit.support, solve(case.problem, "omp").fit.support)

    def test_three_part_composition(self):
        case = make_case("triple", 56)
        result = solve(case.problem)
        self.assertEqual(result.fit.support, case.truth)
        self.assertLess(result.fit.loss, 1e-20)
        self.assertGreater(solve(case.problem, "greedy").fit.loss, .01)

    def test_independent_references(self):
        for family in ("hidden_pair", "weak_difference", "random", "orthogonal"):
            case = make_case(family, 59)
            for method in ("greedy", "omp"):
                selected, value = singleton(case.problem, omp=method == "omp")
                native = solve(case.problem, method)
                self.assertEqual(native.fit.support, selected)
                self.assertAlmostEqual(native.fit.loss, value[0], places=11)
            _, exact, _ = oracle(case.problem)
            self.assertLessEqual(exact[0], solve(case.problem).fit.loss+1e-10)

    def test_known_below_threshold_boundary_is_not_hidden(self):
        case = make_case("below_threshold", 60)
        result = solve(case.problem)
        self.assertGreater(result.fit.loss, .1)
        _, exact, _ = oracle(case.problem)
        self.assertLess(exact[0], 1e-20)
        self.assertEqual(result.fit.support, solve(case.problem, "greedy").fit.support)

    def test_alias_is_exposed_not_called_identified(self):
        dictionary = np.eye(3)
        dictionary[:, 1] = dictionary[:, 0]
        result = solve(Problem(dictionary, np.array([1., 0., 0.]), 1))
        self.assertEqual(result.fit.support, (0,))
        self.assertEqual(result.ambiguity, [[0, 1]])
        self.assertLess(result.fit.loss, 1e-20)

    def test_bounds_and_finite_inputs(self):
        for d, y, budget, bound in [(np.eye(3), [1, 2], 1, 0),
                                   (np.eye(3)*2, [1, 2, 3], 1, 0),
                                   (np.eye(3), [1, float("nan"), 3], 1, 0),
                                   (np.eye(3), [1, 2, 3], 4, 0),
                                   (np.eye(3), [1, 2, 3], 1, -1)]:
            with self.assertRaises(ValueError):
                Problem(d, y, budget, bound)
        result = solve(Problem(np.eye(3), np.zeros(3), 2))
        self.assertEqual(result.fit.support, ())
        self.assertEqual(result.fit.loss, 0.)
        self.assertEqual(solve(Problem(np.eye(3), np.ones(3), 0)).fit.support, ())


if __name__ == "__main__":
    unittest.main()
