"""
life_engine.py - simulation logic for the CS 212 Cellular Automata app.

This module has NO GUI code. It can be tested on its own (see test_engine.py).

Model: a 2D, two-state cellular automaton on a square grid.
  * Cell states : 0 = dead, 1 = alive
  * Neighbourhood: Moore (the 8 surrounding cells)
  * Update rule : "Birth/Survival" rule written as Bx/Sy.
        A dead cell becomes alive if its live-neighbour count is in B.
        A live cell stays alive if its live-neighbour count is in S,
        otherwise it dies.
    Default rule: Conway's Game of Life, B3/S23.
  * Edges       : either wrap around (torus) or treated as permanently dead.
  * Time        : discrete generations; all cells update simultaneously.
"""

import random

# ----------------------------------------------------------------------------
# Rules: name -> (birth set, survival set)
# ----------------------------------------------------------------------------
RULES = {
    "Conway's Life (B3/S23)": ({3}, {2, 3}),
    "HighLife (B36/S23)": ({3, 6}, {2, 3}),
    "Day & Night (B3678/S34678)": ({3, 6, 7, 8}, {3, 4, 6, 7, 8}),
    "Seeds (B2/S-)": ({2}, set()),
}
DEFAULT_RULE = "Conway's Life (B3/S23)"

# ----------------------------------------------------------------------------
# Starting patterns, as lists of (row, col) offsets
# ----------------------------------------------------------------------------
PATTERNS = {
    "Random": None,  # filled using density + seed
    "Glider": [(0, 1), (1, 2), (2, 0), (2, 1), (2, 2)],
    "Blinker": [(0, 0), (0, 1), (0, 2)],
    "Block": [(0, 0), (0, 1), (1, 0), (1, 1)],
    "Gosper glider gun": [
        (5, 1), (5, 2), (6, 1), (6, 2),
        (5, 11), (6, 11), (7, 11), (4, 12), (8, 12), (3, 13), (9, 13),
        (3, 14), (9, 14), (6, 15), (4, 16), (8, 16), (5, 17), (6, 17),
        (7, 17), (6, 18), (3, 21), (4, 21), (5, 21), (3, 22), (4, 22),
        (5, 22), (2, 23), (6, 23), (1, 25), (2, 25), (6, 25), (7, 25),
        (3, 35), (4, 35), (3, 36), (4, 36),
    ],
}

# Allowed input ranges (also shown in the manual)
SIZE_MIN, SIZE_MAX = 10, 100
DENSITY_MIN, DENSITY_MAX = 0.0, 100.0
SEED_MIN, SEED_MAX = 0, 2_147_483_647
MAXGEN_MIN, MAXGEN_MAX = 1, 10_000
GUN_MIN_SIZE = 40


class ParamError(ValueError):
    """Raised when a user-supplied parameter is invalid. The text is shown to the user."""


# ----------------------------------------------------------------------------
# Input validation (used by the GUI, tested in test_engine.py)
# ----------------------------------------------------------------------------
def _to_int(text, label, lo, hi, example):
    text = (text or "").strip()
    if text == "":
        raise ParamError(f"{label} is empty. Enter a whole number from {lo} to {hi} (e.g. {example}).")
    try:
        value = int(text)
    except ValueError:
        raise ParamError(f"{label} must be a whole number, but you entered '{text}'.")
    if not lo <= value <= hi:
        raise ParamError(f"{label} must be between {lo} and {hi}, but you entered {value}.")
    return value


def _to_float(text, label, lo, hi, example):
    text = (text or "").strip()
    if text == "":
        raise ParamError(f"{label} is empty. Enter a number from {lo:g} to {hi:g} (e.g. {example}).")
    try:
        value = float(text)
    except ValueError:
        raise ParamError(f"{label} must be a number, but you entered '{text}'.")
    if value != value or not lo <= value <= hi:  # value != value catches NaN
        raise ParamError(f"{label} must be between {lo:g} and {hi:g}, but you entered '{text}'.")
    return value


def parse_params(size_text, density_text, seed_text, maxgen_text):
    """Validate the four typed inputs. Returns a dict or raises ParamError."""
    return {
        "size": _to_int(size_text, "Grid size", SIZE_MIN, SIZE_MAX, 40),
        "density": _to_float(density_text, "Initial density (%)", DENSITY_MIN, DENSITY_MAX, 30) / 100.0,
        "seed": _to_int(seed_text, "Random seed", SEED_MIN, SEED_MAX, 42),
        "max_gen": _to_int(maxgen_text, "Max generations", MAXGEN_MIN, MAXGEN_MAX, 500),
    }


# ----------------------------------------------------------------------------
# The model
# ----------------------------------------------------------------------------
class LifeModel:
    def __init__(self, size=40, rule=DEFAULT_RULE, wrap=True):
        self.size = size
        self.wrap = wrap
        self.set_rule(rule)
        self.clear()

    # --- configuration -----------------------------------------------------
    def set_rule(self, rule_name):
        self.rule_name = rule_name
        self.birth, self.survive = RULES[rule_name]

    def clear(self):
        """Empty grid, generation 0, counters and history reset."""
        n = self.size
        self.cells = [[0] * n for _ in range(n)]
        self.generation = 0
        self.births = 0
        self.deaths = 0
        self.history = [0]

    def _restart_history(self):
        self.generation = 0
        self.births = 0
        self.deaths = 0
        self.history = [self.population]

    # --- initial conditions --------------------------------------------------
    def randomize(self, density, seed):
        """Each cell is alive with probability `density`, using a seeded generator."""
        rng = random.Random(seed)
        n = self.size
        self.cells = [[1 if rng.random() < density else 0 for _ in range(n)] for _ in range(n)]
        self._restart_history()

    def load_pattern(self, name):
        cells = PATTERNS[name]
        if cells is None:
            raise ParamError("'Random' is not a fixed pattern; use randomize().")
        if name == "Gosper glider gun" and self.size < GUN_MIN_SIZE:
            raise ParamError(f"The Gosper glider gun needs a grid size of at least {GUN_MIN_SIZE}.")
        self.clear()
        if name == "Gosper glider gun":
            off_r, off_c = 2, 2
        else:  # centre small patterns
            h = max(r for r, _ in cells) + 1
            w = max(c for _, c in cells) + 1
            off_r, off_c = (self.size - h) // 2, (self.size - w) // 2
        for r, c in cells:
            self.cells[off_r + r][off_c + c] = 1
        self._restart_history()

    def toggle(self, r, c):
        """Flip one cell by hand (used when the user clicks the grid)."""
        self.cells[r][c] ^= 1
        if self.generation == 0:
            self.history = [self.population]

    # --- measurements --------------------------------------------------------
    @property
    def population(self):
        return sum(sum(row) for row in self.cells)

    def count_neighbors(self, r, c):
        n = self.size
        cells = self.cells
        total = 0
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue
                rr, cc = r + dr, c + dc
                if self.wrap:
                    total += cells[rr % n][cc % n]
                elif 0 <= rr < n and 0 <= cc < n:
                    total += cells[rr][cc]
        return total

    # --- one time step -------------------------------------------------------
    def step(self):
        """Advance one generation. Returns True if the grid changed."""
        n = self.size
        new = [[0] * n for _ in range(n)]
        births = deaths = 0
        for r in range(n):
            for c in range(n):
                k = self.count_neighbors(r, c)
                if self.cells[r][c]:
                    if k in self.survive:
                        new[r][c] = 1
                    else:
                        deaths += 1
                elif k in self.birth:
                    new[r][c] = 1
                    births += 1
        changed = new != self.cells
        self.cells = new
        self.generation += 1
        self.births = births
        self.deaths = deaths
        self.history.append(self.population)
        return changed
