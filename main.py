"""
main.py - Desktop GUI for the CS 212 Cellular Automata Simulation App.

Run with:   python main.py
Needs only Python 3.9+ with Tkinter (included with the standard python.org installer).
"""

import os
import sys
import tkinter as tk
from tkinter import ttk, messagebox

import life_engine as eng

# When packaged with PyInstaller, bundled files are unpacked under sys._MEIPASS
BASE_DIR = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
ASSET_DIR = os.path.join(BASE_DIR, "assets")
MANUAL_PATH = os.path.join(BASE_DIR, "docs", "USER_MANUAL.txt")

MAROON = "#7A1F2B"
ALIVE = "#1F3FA8"
DEAD = "#F4F6FB"
GRIDLINE = "#D5DAE6"
CANVAS_PX = 560


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Cellular Automata Simulator - CS 212 | Sorsogon State University")
        self.configure(bg="white")
        self.minsize(1000, 700)

        self.model = eng.LifeModel()
        self.running = False      # True while the timer loop is active
        self.job = None           # id of the pending after() call
        self.cell_px = 14
        self.logo_refs = []       # keep PhotoImage objects alive

        self._build_header()
        self._build_body()
        self._build_status()
        self.reset()              # builds the first grid from the default inputs

    # ------------------------------------------------------------------ layout
    def _load_logo(self, filename, target=96):
        path = os.path.join(ASSET_DIR, filename)
        try:
            img = tk.PhotoImage(file=path)
            # subsample by an integer factor on both axes -> proportions preserved
            factor = max(1, round(max(img.width(), img.height()) / target))
            img = img.subsample(factor, factor)
            self.logo_refs.append(img)
            return img
        except tk.TclError:
            return None

    def _build_header(self):
        bar = tk.Frame(self, bg="white")
        bar.pack(fill="x", padx=12, pady=(8, 0))
        for side, fname, fallback in (("left", "sorsu_logo.png", "SorSU"),
                                      ("right", "cict_logo.png", "CICT")):
            img = self._load_logo(fname)
            lbl = tk.Label(bar, image=img, bg="white") if img else tk.Label(bar, text=fallback, bg="white")
            lbl.pack(side=side, padx=6)
        mid = tk.Frame(bar, bg="white")
        mid.pack(side="left", expand=True, fill="x")
        tk.Label(mid, text="Sorsogon State University", font=("Segoe UI", 11, "bold"), bg="white").pack()
        tk.Label(mid, text="College of Information and Communications Technology",
                 font=("Segoe UI", 10), bg="white").pack()
        tk.Label(mid, text="Cellular Automata Simulator (Game of Life)",
                 font=("Segoe UI", 16, "bold"), fg=MAROON, bg="white").pack()
        tk.Label(mid, text="CS 212 - Introduction to Computational Science",
                 font=("Segoe UI", 9, "italic"), bg="white").pack()
        tk.Frame(self, height=3, bg=MAROON).pack(fill="x", padx=12, pady=6)

    def _build_body(self):
        body = tk.Frame(self, bg="white")
        body.pack(fill="both", expand=True, padx=12)

        # ---------- left: controls ----------
        left = ttk.Frame(body)
        left.pack(side="left", fill="y", padx=(0, 10))

        box = ttk.LabelFrame(left, text="Inputs")
        box.pack(fill="x", pady=4)
        self.var_size = tk.StringVar(value="40")
        self.var_density = tk.StringVar(value="30")
        self.var_seed = tk.StringVar(value="42")
        self.var_maxgen = tk.StringVar(value="500")
        self.var_rule = tk.StringVar(value=eng.DEFAULT_RULE)
        self.var_pattern = tk.StringVar(value="Random")
        self.var_wrap = tk.BooleanVar(value=True)
        self.var_speed = tk.IntVar(value=8)

        self.entries = []
        rows = (("Grid size (10-100):", self.var_size),
                ("Initial density % (0-100):", self.var_density),
                ("Random seed (0-2147483647):", self.var_seed),
                ("Max generations (1-10000):", self.var_maxgen))
        for i, (text, var) in enumerate(rows):
            ttk.Label(box, text=text).grid(row=i, column=0, sticky="w", padx=6, pady=3)
            e = ttk.Entry(box, textvariable=var, width=11)
            e.grid(row=i, column=1, padx=6, pady=3)
            self.entries.append(e)

        ttk.Label(box, text="Rule:").grid(row=4, column=0, sticky="w", padx=6, pady=3)
        self.cb_rule = ttk.Combobox(box, textvariable=self.var_rule, values=list(eng.RULES),
                                    state="readonly", width=26)
        self.cb_rule.grid(row=4, column=1, padx=6, pady=3)
        ttk.Label(box, text="Starting pattern:").grid(row=5, column=0, sticky="w", padx=6, pady=3)
        self.cb_pattern = ttk.Combobox(box, textvariable=self.var_pattern, values=list(eng.PATTERNS),
                                       state="readonly", width=26)
        self.cb_pattern.grid(row=5, column=1, padx=6, pady=3)
        self.chk_wrap = ttk.Checkbutton(box, text="Wrap edges (torus)", variable=self.var_wrap,
                                        command=self.on_wrap_change)
        self.chk_wrap.grid(row=6, column=0, columnspan=2, sticky="w", padx=6, pady=3)
        self.controls_while_idle = self.entries + [self.cb_rule, self.cb_pattern, self.chk_wrap]

        sp = ttk.LabelFrame(left, text="Speed (generations / second)")
        sp.pack(fill="x", pady=4)
        ttk.Scale(sp, from_=1, to=30, variable=self.var_speed, orient="horizontal",
                  command=lambda v: self.var_speed.set(round(float(v)))).pack(side="left", fill="x",
                                                                             expand=True, padx=6)
        ttk.Label(sp, textvariable=self.var_speed, width=3).pack(side="left")

        ctl = ttk.LabelFrame(left, text="Controls")
        ctl.pack(fill="x", pady=4)
        self.btn_start = ttk.Button(ctl, text="Start", command=self.start)
        self.btn_pause = ttk.Button(ctl, text="Pause", command=self.toggle_pause, state="disabled")
        self.btn_step = ttk.Button(ctl, text="Step", command=self.single_step)
        self.btn_reset = ttk.Button(ctl, text="Reset", command=self.reset)
        self.btn_help = ttk.Button(ctl, text="Help / User Manual", command=self.show_manual)
        for i, b in enumerate((self.btn_start, self.btn_pause, self.btn_step, self.btn_reset)):
            b.grid(row=i // 2, column=i % 2, padx=4, pady=4, sticky="ew")
        self.btn_help.grid(row=2, column=0, columnspan=2, padx=4, pady=4, sticky="ew")
        ctl.columnconfigure((0, 1), weight=1)

        res = ttk.LabelFrame(left, text="Results")
        res.pack(fill="x", pady=4)
        self.lbl_gen = tk.StringVar()
        self.lbl_pop = tk.StringVar()
        self.lbl_den = tk.StringVar()
        self.lbl_bd = tk.StringVar()
        for var in (self.lbl_gen, self.lbl_pop, self.lbl_den, self.lbl_bd):
            ttk.Label(res, textvariable=var, font=("Consolas", 10)).pack(anchor="w", padx=6, pady=1)

        # ---------- right: visuals ----------
        right = ttk.Frame(body)
        right.pack(side="left", fill="both", expand=True)
        self.canvas = tk.Canvas(right, width=CANVAS_PX, height=CANVAS_PX, bg=DEAD,
                                highlightthickness=1, highlightbackground=GRIDLINE)
        self.canvas.pack()
        self.canvas.bind("<Button-1>", self.on_canvas_click)
        ttk.Label(right, text="Tip: click a cell to toggle it (only before pressing Start).",
                  font=("Segoe UI", 8, "italic")).pack()
        self.graph = tk.Canvas(right, width=CANVAS_PX, height=130, bg="white",
                               highlightthickness=1, highlightbackground=GRIDLINE)
        self.graph.pack(pady=(6, 4))

    def _build_status(self):
        self.status = tk.StringVar(value="Ready.")
        tk.Label(self, textvariable=self.status, anchor="w", bg="#EEF0F6",
                 font=("Segoe UI", 9)).pack(fill="x", side="bottom")

    # ------------------------------------------------------------------ helpers
    def set_idle_controls(self, enabled):
        state = "normal" if enabled else "disabled"
        for e in self.entries:
            e.configure(state=state)
        ro = "readonly" if enabled else "disabled"
        self.cb_rule.configure(state=ro)
        self.cb_pattern.configure(state=ro)
        self.chk_wrap.configure(state=state)

    def read_inputs(self):
        """Validate typed inputs. Shows a message box and returns None when invalid."""
        try:
            return eng.parse_params(self.var_size.get(), self.var_density.get(),
                                    self.var_seed.get(), self.var_maxgen.get())
        except eng.ParamError as err:
            messagebox.showwarning("Invalid input", str(err), parent=self)
            self.status.set("Invalid input: " + str(err))
            return None

    def on_wrap_change(self):
        self.model.wrap = self.var_wrap.get()

    # ------------------------------------------------------------------ controls
    def reset(self):
        """Stop any run and rebuild the starting state from the current inputs."""
        self.stop_loop()
        params = self.read_inputs()
        if params is None:
            self.set_idle_controls(True)
            return
        self.params = params
        m = eng.LifeModel(size=params["size"], rule=self.var_rule.get(), wrap=self.var_wrap.get())
        pattern = self.var_pattern.get()
        if pattern == "Random":
            m.randomize(params["density"], params["seed"])
        else:
            try:
                m.load_pattern(pattern)
            except eng.ParamError as err:
                messagebox.showwarning("Pattern problem", str(err), parent=self)
                m.randomize(params["density"], params["seed"])
                self.var_pattern.set("Random")
        self.model = m
        self.cell_px = max(4, CANVAS_PX // m.size)
        side = self.cell_px * m.size
        self.canvas.configure(width=side, height=side)
        self.set_idle_controls(True)
        self.btn_start.configure(state="normal")
        self.btn_step.configure(state="normal")
        self.btn_pause.configure(state="disabled", text="Pause")
        self.paused = False
        self.draw()
        self.status.set("Reset: generation 0, results cleared. Press Start or Step.")

    def start(self):
        if self.running:          # guards against overlapping runs
            return
        params = self.read_inputs()
        if params is None:
            return
        # inputs changed since last reset -> rebuild first so the run matches the inputs
        if (params != self.params or self.var_rule.get() != self.model.rule_name
                or self.var_wrap.get() != self.model.wrap):
            self.reset()
            if self.read_inputs() is None:
                return
        self.model.set_rule(self.var_rule.get())
        self.model.wrap = self.var_wrap.get()
        self.running = True
        self.paused = False
        self.set_idle_controls(False)
        self.btn_start.configure(state="disabled")
        self.btn_step.configure(state="disabled")
        self.btn_pause.configure(state="normal", text="Pause")
        self.status.set("Running...")
        self.tick()

    def toggle_pause(self):
        if not self.running and not self.paused:
            return
        if self.paused:                       # resume
            self.paused = False
            self.running = True
            self.btn_pause.configure(text="Pause")
            self.btn_step.configure(state="disabled")
            self.status.set("Running...")
            self.tick()
        else:                                 # pause
            self.paused = True
            self.stop_loop()
            self.btn_pause.configure(text="Resume")
            self.btn_step.configure(state="normal")
            self.status.set("Paused. You can Step, Resume or Reset.")

    def single_step(self):
        if self.running:
            return
        self.model.set_rule(self.var_rule.get())
        self.model.wrap = self.var_wrap.get()
        self.advance()

    def stop_loop(self):
        self.running = False
        if self.job is not None:
            self.after_cancel(self.job)
            self.job = None

    def tick(self):
        if not self.running:
            return
        self.advance()
        if self.running:
            delay = int(1000 / max(1, self.var_speed.get()))
            self.job = self.after(delay, self.tick)

    def advance(self):
        changed = self.model.step()
        self.draw()
        if self.model.population == 0:
            self.finish("Stopped: every cell is dead (extinction).")
        elif not changed:
            self.finish("Stopped: the pattern is stable (no cell changed).")
        elif self.model.generation >= self.params["max_gen"]:
            self.finish(f"Stopped: reached max generations ({self.params['max_gen']}).")

    def finish(self, message):
        self.stop_loop()
        self.paused = False
        self.btn_start.configure(state="disabled")
        self.btn_step.configure(state="disabled")
        self.btn_pause.configure(state="disabled", text="Pause")
        self.set_idle_controls(True)
        self.status.set(message + " Press Reset to start again.")

    # ------------------------------------------------------------------ interaction
    def on_canvas_click(self, event):
        if self.running or self.model.generation != 0:
            self.status.set("Cells can only be edited at generation 0 while not running. Press Reset first.")
            return
        r, c = event.y // self.cell_px, event.x // self.cell_px
        if 0 <= r < self.model.size and 0 <= c < self.model.size:
            self.model.toggle(r, c)
            self.draw()

    # ------------------------------------------------------------------ drawing
    def draw(self):
        m, px = self.model, self.cell_px
        self.canvas.delete("all")
        for r in range(m.size):
            for c in range(m.size):
                if m.cells[r][c]:
                    self.canvas.create_rectangle(c * px, r * px, (c + 1) * px, (r + 1) * px,
                                                 fill=ALIVE, outline=GRIDLINE if px >= 8 else ALIVE)
        if px >= 8:
            side = px * m.size
            for i in range(m.size + 1):
                self.canvas.create_line(i * px, 0, i * px, side, fill=GRIDLINE)
                self.canvas.create_line(0, i * px, side, i * px, fill=GRIDLINE)
        total = m.size * m.size
        pop = m.population
        self.lbl_gen.set(f"Generation : {m.generation}")
        self.lbl_pop.set(f"Live cells : {pop} of {total}")
        self.lbl_den.set(f"Density    : {100.0 * pop / total:.1f} %")
        self.lbl_bd.set(f"Last step  : +{m.births} born, -{m.deaths} died")
        self.draw_graph()

    def draw_graph(self):
        g = self.graph
        g.delete("all")
        w, h = int(g["width"]), int(g["height"])
        left, right, top, bottom = 46, 10, 18, 24
        g.create_text(w // 2, 8, text="Live cells vs generation", font=("Segoe UI", 8, "bold"))
        g.create_line(left, top, left, h - bottom, fill="#444")
        g.create_line(left, h - bottom, w - right, h - bottom, fill="#444")
        hist = self.model.history
        total = self.model.size ** 2
        ymax = max(max(hist), 1)
        g.create_text(left - 4, top, text=str(ymax), anchor="e", font=("Segoe UI", 8))
        g.create_text(left - 4, h - bottom, text="0", anchor="e", font=("Segoe UI", 8))
        g.create_text(w // 2, h - 8, text="generation", font=("Segoe UI", 8))
        n = len(hist)
        xspan = max(n - 1, 1)
        g.create_text(w - right, h - bottom + 10, text=str(n - 1), anchor="e", font=("Segoe UI", 8))
        pts = []
        for i, v in enumerate(hist):
            x = left + (w - left - right) * i / xspan
            y = (h - bottom) - (h - bottom - top) * v / ymax
            pts.extend((x, y))
        if len(pts) >= 4:
            g.create_line(*pts, fill=MAROON, width=2)
        elif len(pts) == 2:
            g.create_oval(pts[0] - 2, pts[1] - 2, pts[0] + 2, pts[1] + 2, fill=MAROON, outline=MAROON)
        _ = total

    # ------------------------------------------------------------------ manual
    def show_manual(self):
        win = tk.Toplevel(self)
        win.title("User Manual - Cellular Automata Simulator")
        win.geometry("760x600")
        frame = ttk.Frame(win)
        frame.pack(fill="both", expand=True)
        txt = tk.Text(frame, wrap="word", font=("Segoe UI", 10), padx=10, pady=8)
        sb = ttk.Scrollbar(frame, command=txt.yview)
        txt.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        txt.pack(side="left", fill="both", expand=True)
        try:
            with open(MANUAL_PATH, encoding="utf-8") as f:
                txt.insert("1.0", f.read())
        except OSError:
            txt.insert("1.0", "The manual file docs/USER_MANUAL.txt could not be found.\n"
                              "Make sure the 'docs' folder stays next to main.py.")
        txt.configure(state="disabled")


if __name__ == "__main__":
    if "--selftest" in sys.argv:       # opens the window, runs a few steps, closes (for testing)
        app = App()
        app.after(200, app.start)
        app.after(900, app.toggle_pause)
        app.after(1200, app.toggle_pause)
        app.after(1800, app.reset)
        app.after(2200, app.destroy)
        app.mainloop()
        print("GUI self-test finished without errors.")
    else:
        App().mainloop()
