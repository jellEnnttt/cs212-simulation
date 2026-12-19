"""
test_engine.py - tests for the simulation logic and input validation.
Run with:   python test_engine.py
Uses only the standard library (unittest). No GUI is opened.
"""

import unittest
import life_engine as eng


def make(size, live, wrap=True, rule=eng.DEFAULT_RULE):
    m = eng.LifeModel(size=size, rule=rule, wrap=wrap)
    for r, c in live:
        m.cells[r][c] = 1
    m.history = [m.population]
    return m


def live_set(m):
    return {(r, c) for r in range(m.size) for c in range(m.size) if m.cells[r][c]}


class RuleTests(unittest.TestCase):
    def test_blinker_oscillates(self):
        """Hand-worked case: horizontal blinker -> vertical -> horizontal."""
        m = make(5, [(2, 1), (2, 2), (2, 3)], wrap=False)
        m.step()
        self.assertEqual(live_set(m), {(1, 2), (2, 2), (3, 2)})
        m.step()
        self.assertEqual(live_set(m), {(2, 1), (2, 2), (2, 3)})

    def test_block_is_still_life(self):
        m = make(6, [(2, 2), (2, 3), (3, 2), (3, 3)], wrap=False)
        before = live_set(m)
        changed = m.step()
        self.assertFalse(changed)
        self.assertEqual(live_set(m), before)

    def test_lonely_cell_dies(self):
        m = make(5, [(2, 2)], wrap=False)
        m.step()
        self.assertEqual(m.population, 0)
        self.assertEqual(m.deaths, 1)

    def test_birth_with_exactly_three_neighbours(self):
        m = make(5, [(1, 1), (1, 2), (1, 3)], wrap=False)   # cell (2,2) has 3 live neighbours
        self.assertEqual(m.count_neighbors(2, 2), 3)
        m.step()
        self.assertEqual(m.cells[2][2], 1)

    def test_glider_moves_one_cell_diagonally_every_4_steps(self):
        base = [(0, 1), (1, 2), (2, 0), (2, 1), (2, 2)]
        m = make(10, base, wrap=True)
        for _ in range(4):
            m.step()
        self.assertEqual(live_set(m), {(r + 1, c + 1) for r, c in base})

    def test_wrap_vs_no_wrap_edge_neighbour(self):
        live = [(0, 0)]
        self.assertEqual(make(5, live, wrap=True).count_neighbors(4, 4), 1)   # diagonal across the edge
        self.assertEqual(make(5, live, wrap=False).count_neighbors(4, 4), 0)

    def test_seeds_rule_has_no_survival(self):
        m = make(7, [(3, 3), (3, 4)], wrap=False, rule="Seeds (B2/S-)")
        m.step()
        self.assertNotIn((3, 3), live_set(m))
        self.assertNotIn((3, 4), live_set(m))

    def test_population_history_and_counters(self):
        m = make(5, [(2, 1), (2, 2), (2, 3)], wrap=False)
        m.step()
        self.assertEqual(m.generation, 1)
        self.assertEqual(m.history, [3, 3])
        self.assertEqual((m.births, m.deaths), (2, 2))


class SeedAndResetTests(unittest.TestCase):
    def test_same_seed_same_grid(self):
        a, b = eng.LifeModel(20), eng.LifeModel(20)
        a.randomize(0.3, 7)
        b.randomize(0.3, 7)
        self.assertEqual(a.cells, b.cells)

    def test_different_seed_different_grid(self):
        a, b = eng.LifeModel(20), eng.LifeModel(20)
        a.randomize(0.3, 7)
        b.randomize(0.3, 8)
        self.assertNotEqual(a.cells, b.cells)

    def test_density_extremes(self):
        m = eng.LifeModel(10)
        m.randomize(0.0, 1)
        self.assertEqual(m.population, 0)
        m.randomize(1.0, 1)
        self.assertEqual(m.population, 100)

    def test_rerandomize_resets_generation_and_history(self):
        m = eng.LifeModel(15)
        m.randomize(0.3, 5)
        for _ in range(5):
            m.step()
        m.randomize(0.3, 5)
        self.assertEqual(m.generation, 0)
        self.assertEqual(len(m.history), 1)

    def test_gun_needs_big_grid(self):
        m = eng.LifeModel(20)
        with self.assertRaises(eng.ParamError):
            m.load_pattern("Gosper glider gun")


class ValidationTests(unittest.TestCase):
    def test_valid_inputs(self):
        p = eng.parse_params("40", "30", "42", "500")
        self.assertEqual(p, {"size": 40, "density": 0.30, "seed": 42, "max_gen": 500})

    def test_empty(self):
        with self.assertRaises(eng.ParamError):
            eng.parse_params("", "30", "42", "500")

    def test_non_numeric(self):
        with self.assertRaises(eng.ParamError):
            eng.parse_params("abc", "30", "42", "500")
        with self.assertRaises(eng.ParamError):
            eng.parse_params("40", "lots", "42", "500")

    def test_decimal_size_rejected(self):
        with self.assertRaises(eng.ParamError):
            eng.parse_params("40.5", "30", "42", "500")

    def test_out_of_range(self):
        for args in (("5", "30", "42", "500"), ("101", "30", "42", "500"),
                     ("40", "-1", "42", "500"), ("40", "100.1", "42", "500"),
                     ("40", "30", "-3", "500"), ("40", "30", "42", "0"),
                     ("40", "nan", "42", "500")):
            with self.assertRaises(eng.ParamError, msg=str(args)):
                eng.parse_params(*args)

    def test_boundaries_accepted(self):
        eng.parse_params("10", "0", "0", "1")
        eng.parse_params("100", "100", "2147483647", "10000")


if __name__ == "__main__":
    unittest.main(verbosity=2)
