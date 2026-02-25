"""
PP Trainer - Consolidated Application
======================================
Professional psychological reaction testing trainer.
Combines all modules (Reaction, Fitts, Hick, Results) into a single file
with significantly improved visual design.
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import time
import random
import json
import math
import os
from datetime import datetime


# ---------------------------------------------------------------------------
# Shared color palette and utility helpers
# ---------------------------------------------------------------------------

PALETTE = {
    "bg_dark": "#0b0f1a",
    "bg_medium": "#131829",
    "bg_card": "#1a2035",
    "bg_card_hover": "#222b45",
    "accent_cyan": "#00d4ff",
    "accent_purple": "#7c5cfc",
    "accent_orange": "#ff9f43",
    "accent_red": "#ff4d6d",
    "accent_green": "#2dde98",
    "accent_pink": "#e94580",
    "text_primary": "#eaf0ff",
    "text_secondary": "#7a839e",
    "text_dim": "#4a5270",
    "border": "#2a3350",
    "shadow": "#060810",
}

FONT_FAMILY = "Segoe UI"


def interpolate_color(c1: str, c2: str, t: float) -> str:
    """Linearly interpolate between two hex colors. *t* in [0, 1]."""
    r1, g1, b1 = (int(c1[i:i + 2], 16) for i in (1, 3, 5))
    r2, g2, b2 = (int(c2[i:i + 2], 16) for i in (1, 3, 5))
    r = int(r1 + (r2 - r1) * t)
    g = int(g1 + (g2 - g1) * t)
    b = int(b1 + (b2 - b1) * t)
    return f"#{r:02x}{g:02x}{b:02x}"


def draw_rounded_rect(canvas, x1, y1, x2, y2, radius=16, **kwargs):
    """Draw a rounded rectangle on a Canvas."""
    r = radius
    points = [
        x1 + r, y1,
        x2 - r, y1,
        x2, y1,
        x2, y1 + r,
        x2, y2 - r,
        x2, y2,
        x2 - r, y2,
        x1 + r, y2,
        x1, y2,
        x1, y2 - r,
        x1, y1 + r,
        x1, y1,
    ]
    return canvas.create_polygon(points, smooth=True, **kwargs)


def draw_gradient_rect(canvas, x1, y1, x2, y2, color_top, color_bottom, steps=30, tag=""):
    """Draw a vertical gradient rectangle on a Canvas."""
    h = y2 - y1
    for i in range(steps):
        t = i / steps
        c = interpolate_color(color_top, color_bottom, t)
        cy1 = y1 + (h / steps) * i
        cy2 = y1 + (h / steps) * (i + 1)
        canvas.create_rectangle(x1, cy1, x2, cy2, fill=c, outline="", tags=tag)


# ---------------------------------------------------------------------------
# Particle background (shared across screens)
# ---------------------------------------------------------------------------

class ParticleBackground:
    """Lightweight animated particle layer drawn on a Canvas."""

    def __init__(self, canvas, count=40):
        self.canvas = canvas
        self.particles = []
        w = int(canvas["width"])
        h = int(canvas["height"])
        for _ in range(count):
            self.particles.append({
                "x": random.randint(0, w),
                "y": random.randint(0, h),
                "vx": random.uniform(-0.4, 0.4),
                "vy": random.uniform(-0.4, 0.4),
                "size": random.choice([1, 2, 2, 3]),
                "bright": random.randint(40, 120),
            })
        self.w = w
        self.h = h
        self._running = True
        self._tick()

    def _tick(self):
        if not self._running:
            return
        self.canvas.delete("particle")
        for p in self.particles:
            p["x"] += p["vx"]
            p["y"] += p["vy"]
            if p["x"] < 0 or p["x"] > self.w:
                p["vx"] *= -1
            if p["y"] < 0 or p["y"] > self.h:
                p["vy"] *= -1
            v = p["bright"]
            color = f"#{v:02x}{v:02x}{int(v * 1.3) & 0xFF:02x}"
            s = p["size"]
            self.canvas.create_oval(
                p["x"], p["y"], p["x"] + s, p["y"] + s,
                fill=color, outline="", tags="particle",
            )
        self.canvas.after(50, self._tick)

    def stop(self):
        self._running = False


# ---------------------------------------------------------------------------
# Styled button helper (flat, with hover glow)
# ---------------------------------------------------------------------------

def make_button(parent, text, command, color=PALETTE["accent_cyan"],
                width=22, height=2, font_size=12):
    """Create a styled flat button with hover effects."""
    btn = tk.Button(
        parent, text=text, command=command,
        font=(FONT_FAMILY, font_size, "bold"),
        fg="#ffffff", bg=color,
        activebackground=interpolate_color(color, "#ffffff", 0.15),
        activeforeground="#ffffff",
        relief="flat", cursor="hand2",
        width=width, height=height,
        bd=0,
    )

    def on_enter(e):
        btn.config(bg=interpolate_color(color, "#ffffff", 0.12))

    def on_leave(e):
        btn.config(bg=color)

    btn.bind("<Enter>", on_enter)
    btn.bind("<Leave>", on_leave)
    return btn


# ---------------------------------------------------------------------------
# Navigation manager -- switches between screens inside a single Tk window
# ---------------------------------------------------------------------------

class Navigator:
    """Simple frame-based navigation within one Tk root."""

    def __init__(self, root):
        self.root = root
        self.container = tk.Frame(root, bg=PALETTE["bg_dark"])
        self.container.pack(fill="both", expand=True)
        self._current_frame = None
        self._current_cleanup = None

    def show(self, build_fn):
        """Replace current screen with the one created by *build_fn*."""
        if self._current_cleanup:
            try:
                self._current_cleanup()
            except Exception:
                pass
            self._current_cleanup = None
        if self._current_frame:
            self._current_frame.destroy()
        frame = tk.Frame(self.container, bg=PALETTE["bg_dark"])
        frame.pack(fill="both", expand=True)
        self._current_frame = frame
        cleanup = build_fn(frame)
        if callable(cleanup):
            self._current_cleanup = cleanup


# ---------------------------------------------------------------------------
# SCREEN: Main Menu
# ---------------------------------------------------------------------------

def build_main_menu(nav: Navigator):
    """Build the main menu screen."""

    def builder(frame: tk.Frame):
        # -- Background canvas with particles
        canvas = tk.Canvas(frame, width=1100, height=750,
                           bg=PALETTE["bg_dark"], highlightthickness=0)
        canvas.pack()

        particles = ParticleBackground(canvas, count=45)

        # Decorative blurred circles
        canvas.create_oval(-80, -80, 280, 280, fill="", outline=PALETTE["accent_purple"],
                           width=2, stipple="gray25")
        canvas.create_oval(850, 520, 1200, 870, fill="", outline=PALETTE["accent_cyan"],
                           width=2, stipple="gray25")

        # -- Title with glow layers
        cx = 550
        for offset in range(10, 0, -2):
            alpha = max(0, 255 - offset * 25)
            glow = f"#00{alpha:02x}ff"
            canvas.create_text(cx, 55, text="PP TRAINER",
                               font=(FONT_FAMILY, 44, "bold"), fill=glow)
        canvas.create_text(cx, 55, text="PP TRAINER",
                           font=(FONT_FAMILY, 44, "bold"), fill=PALETTE["accent_cyan"])

        canvas.create_text(cx, 105,
                           text="PROFESSIONAL REACTION TESTING SYSTEM",
                           font=(FONT_FAMILY, 11, "bold"),
                           fill=PALETTE["text_secondary"])

        # Gradient separator line
        for i in range(500):
            t = abs(math.sin(i / 80))
            c = interpolate_color(PALETTE["accent_cyan"], PALETTE["accent_purple"], t)
            canvas.create_line(cx - 250 + i, 130, cx - 250 + i, 133, fill=c)

        # -- Module cards
        modules = [
            {
                "icon": "lightning",
                "num": "01",
                "title": "REACTION TEST",
                "subtitle": "Simple & Complex Reaction",
                "desc": "Measure latency period\nand choice reaction time",
                "formula": "T0 = a + b * I",
                "color": PALETTE["accent_cyan"],
                "action": lambda: build_reaction_screen(nav),
            },
            {
                "icon": "target",
                "num": "02",
                "title": "FITTS' LAW",
                "subtitle": "Distance & Size Dependency",
                "desc": "Time depends on distance\nand target size",
                "formula": "t = a + b * log2(S/D+1)",
                "color": PALETTE["accent_purple"],
                "action": lambda: build_fitts_screen(nav),
            },
            {
                "icon": "grid",
                "num": "03",
                "title": "HICK'S LAW",
                "subtitle": "Choice Count Effect",
                "desc": "More choices means\nslower decisions",
                "formula": "t = a + b * log2(n+1)",
                "color": PALETTE["accent_orange"],
                "action": lambda: build_hick_screen(nav),
            },
        ]

        card_w, card_h = 310, 360
        start_x = cx - (len(modules) * card_w + (len(modules) - 1) * 25) // 2
        card_y = 170

        for idx, mod in enumerate(modules):
            x = start_x + idx * (card_w + 25)
            _draw_module_card(canvas, x, card_y, card_w, card_h, mod, nav)

        # -- Results button at bottom
        btn_w, btn_h = 340, 54
        bx = cx - btn_w // 2
        by = card_y + card_h + 40

        # Gradient fill for results button
        for i in range(btn_w):
            t = i / btn_w
            c = interpolate_color(PALETTE["accent_pink"], PALETTE["accent_red"], t)
            canvas.create_line(bx + i, by, bx + i, by + btn_h, fill=c)
        canvas.create_rectangle(bx, by, bx + btn_w, by + btn_h,
                                outline="#ffffff", width=2)
        canvas.create_text(bx + btn_w // 2, by + btn_h // 2,
                           text="VIEW RESULTS",
                           font=(FONT_FAMILY, 14, "bold"), fill="#ffffff")

        # Click binding for results button
        def _results_click(e):
            rx, ry = e.x, e.y
            if bx <= rx <= bx + btn_w and by <= ry <= by + btn_h:
                build_results_screen(nav)

        canvas.bind("<Button-1>", _results_click)

        # Footer text
        canvas.create_text(cx, 735,
                           text="v2.0  --  Consolidated Edition",
                           font=(FONT_FAMILY, 9), fill=PALETTE["text_dim"])

        def cleanup():
            particles.stop()

        return cleanup

    nav.show(builder)


def _draw_module_card(canvas, x, y, w, h, mod, nav):
    """Draw a single module card on the main menu canvas."""
    color = mod["color"]

    # Shadow
    draw_gradient_rect(canvas, x + 6, y + 6, x + w + 6, y + h + 6,
                       "#050810", "#030508", tag="card_shadow")

    # Card background gradient
    draw_gradient_rect(canvas, x, y, x + w, y + h,
                       PALETTE["bg_card"], PALETTE["bg_medium"])

    # Border glow
    canvas.create_rectangle(x, y, x + w, y + h, outline=color, width=2)
    canvas.create_rectangle(x - 1, y - 1, x + w + 1, y + h + 1,
                            outline=color, width=1, stipple="gray50")

    # Top color accent strip
    canvas.create_rectangle(x, y, x + w, y + 4, fill=color, outline="")

    # Number badge
    canvas.create_text(x + w // 2, y + 42,
                       text=mod["num"],
                       font=(FONT_FAMILY, 36, "bold"), fill=color)

    # Title
    canvas.create_text(x + w // 2, y + 95,
                       text=mod["title"],
                       font=(FONT_FAMILY, 16, "bold"), fill=color)

    # Subtitle
    canvas.create_text(x + w // 2, y + 125,
                       text=mod["subtitle"],
                       font=(FONT_FAMILY, 10, "bold"), fill=PALETTE["text_primary"])

    # Description
    canvas.create_text(x + w // 2, y + 175,
                       text=mod["desc"],
                       font=(FONT_FAMILY, 9), fill=PALETTE["text_secondary"],
                       justify="center")

    # Formula
    canvas.create_text(x + w // 2, y + 230,
                       text=mod["formula"],
                       font=("Courier New", 10, "italic"), fill=color)

    # Separator line
    canvas.create_line(x + 30, y + 260, x + w - 30, y + 260,
                       fill=PALETTE["border"], width=1)

    # Start button
    btn_w2, btn_h2 = 200, 48
    bx = x + (w - btn_w2) // 2
    by2 = y + 280
    # button shadow
    canvas.create_rectangle(bx + 3, by2 + 3, bx + btn_w2 + 3, by2 + btn_h2 + 3,
                            fill=PALETTE["shadow"], outline="")
    # button fill
    canvas.create_rectangle(bx, by2, bx + btn_w2, by2 + btn_h2,
                            fill=color, outline="#ffffff", width=2,
                            tags=f"btn_{mod['num']}")
    canvas.create_text(bx + btn_w2 // 2, by2 + btn_h2 // 2,
                       text="START",
                       font=(FONT_FAMILY, 13, "bold"), fill="#ffffff",
                       tags=f"btn_{mod['num']}")

    # Click binding on button area
    def _on_click(e, action=mod["action"], _bx=bx, _by=by2, _bw=btn_w2, _bh=btn_h2):
        if _bx <= e.x <= _bx + _bw and _by <= e.y <= _by + _bh:
            action()

    canvas.tag_bind(f"btn_{mod['num']}", "<Button-1>",
                    lambda e, a=mod["action"]: a())
    canvas.tag_bind(f"btn_{mod['num']}", "<Enter>",
                    lambda e: canvas.config(cursor="hand2"))
    canvas.tag_bind(f"btn_{mod['num']}", "<Leave>",
                    lambda e: canvas.config(cursor=""))


# ---------------------------------------------------------------------------
# SCREEN: Reaction Test
# ---------------------------------------------------------------------------

def build_reaction_screen(nav: Navigator):

    def builder(frame: tk.Frame):
        state = {
            "mode": None,
            "results": [],
            "start_time": None,
            "trial": 0,
            "max_trials": 10,
            "current_color": None,
            "pulse_r": 0,
            "pulse_grow": True,
            "running": True,
        }

        # -- Header
        hdr = tk.Frame(frame, bg=PALETTE["bg_dark"])
        hdr.pack(fill="x")

        back_btn = make_button(hdr, "< BACK", lambda: build_main_menu(nav),
                               color=PALETTE["text_dim"], width=8, height=1, font_size=10)
        back_btn.pack(anchor="nw", padx=10, pady=8)

        title_cv = tk.Canvas(hdr, width=1100, height=70,
                             bg=PALETTE["bg_dark"], highlightthickness=0)
        title_cv.pack()
        for off in range(8, 0, -2):
            a = max(0, 255 - off * 30)
            title_cv.create_text(550, 35, text="REACTION TEST",
                                 font=(FONT_FAMILY, 34, "bold"),
                                 fill=f"#00{a:02x}ff")
        title_cv.create_text(550, 35, text="REACTION TEST",
                             font=(FONT_FAMILY, 34, "bold"),
                             fill=PALETTE["accent_cyan"])

        # -- Mode selection cards
        mode_frame = tk.Frame(frame, bg=PALETTE["bg_dark"])
        mode_frame.pack(pady=10)

        def start_mode(m):
            state["mode"] = m
            state["results"] = []
            state["trial"] = 0
            state["start_time"] = None
            update_progress()
            work_canvas.delete("all")
            work_canvas.config(bg=PALETTE["bg_card"])
            if m == "simple":
                msg = "Get ready...\n\nPress SPACE when you see the signal"
            else:
                msg = "Get ready...\n\nR=Red | G=Green | B=Blue | Y=Yellow"
            work_canvas.create_text(500, 220, text=msg,
                                    font=(FONT_FAMILY, 16), fill=PALETTE["text_primary"])
            frame.winfo_toplevel().bind("<space>", on_key)
            frame.winfo_toplevel().bind("<KeyPress>", on_key)
            frame.winfo_toplevel().after(random.randint(1500, 3000), show_signal)

        for m_type, m_title, m_desc, m_color in [
            ("simple", "SIMPLE REACTION", "Press SPACE on signal", PALETTE["accent_green"]),
            ("complex", "COMPLEX REACTION", "Press key matching color", PALETTE["accent_red"]),
        ]:
            card_cv = tk.Canvas(mode_frame, width=480, height=110,
                                bg=PALETTE["bg_dark"], highlightthickness=0)
            card_cv.pack(side="left", padx=20)
            draw_gradient_rect(card_cv, 0, 0, 480, 110,
                               PALETTE["bg_card"], PALETTE["bg_medium"])
            card_cv.create_rectangle(0, 0, 480, 110, outline=m_color, width=2)
            card_cv.create_rectangle(0, 0, 480, 4, fill=m_color, outline="")
            card_cv.create_text(240, 30, text=m_title,
                                font=(FONT_FAMILY, 14, "bold"), fill=m_color)
            card_cv.create_text(240, 55, text=m_desc,
                                font=(FONT_FAMILY, 10), fill=PALETTE["text_secondary"])
            # button
            card_cv.create_rectangle(170, 72, 310, 100, fill=m_color,
                                     outline="#fff", width=2, tags=f"mbtn_{m_type}")
            card_cv.create_text(240, 86, text="START",
                                font=(FONT_FAMILY, 11, "bold"), fill="#fff",
                                tags=f"mbtn_{m_type}")
            card_cv.tag_bind(f"mbtn_{m_type}", "<Button-1>",
                             lambda e, mt=m_type: start_mode(mt))
            card_cv.tag_bind(f"mbtn_{m_type}", "<Enter>",
                             lambda e, c=card_cv: c.config(cursor="hand2"))
            card_cv.tag_bind(f"mbtn_{m_type}", "<Leave>",
                             lambda e, c=card_cv: c.config(cursor=""))

        # -- Progress bar
        prog_frame = tk.Frame(frame, bg=PALETTE["bg_dark"])
        prog_frame.pack(pady=8)
        prog_label = tk.Label(prog_frame, text="Trial 0/10",
                              font=(FONT_FAMILY, 12, "bold"),
                              fg=PALETTE["text_primary"], bg=PALETTE["bg_dark"])
        prog_label.pack()
        prog_canvas = tk.Canvas(prog_frame, width=700, height=24,
                                bg=PALETTE["bg_dark"], highlightthickness=0)
        prog_canvas.pack(pady=4)

        def update_progress():
            prog_label.config(text=f"Trial {state['trial']}/{state['max_trials']}")
            prog_canvas.delete("all")
            prog_canvas.create_rectangle(0, 0, 700, 24,
                                         fill=PALETTE["bg_card"],
                                         outline=PALETTE["accent_cyan"], width=2)
            if state["trial"] > 0:
                fw = (state["trial"] / state["max_trials"]) * 700
                for i in range(int(fw)):
                    t = i / 700
                    c = interpolate_color(PALETTE["accent_cyan"], PALETTE["accent_green"], t)
                    prog_canvas.create_line(i, 0, i, 24, fill=c)
                prog_canvas.create_rectangle(0, 0, fw, 8,
                                             fill="#ffffff", outline="", stipple="gray25")
            pct = int((state["trial"] / state["max_trials"]) * 100)
            prog_canvas.create_text(350, 12, text=f"{pct}%",
                                    font=(FONT_FAMILY, 10, "bold"), fill="#fff")

        # -- Work area
        work_canvas = tk.Canvas(frame, width=1000, height=440,
                                bg=PALETTE["bg_card"],
                                highlightbackground=PALETTE["accent_cyan"],
                                highlightthickness=2)
        work_canvas.pack(pady=10)
        work_canvas.create_text(500, 220, text="Select a mode to begin",
                                font=(FONT_FAMILY, 16, "bold"),
                                fill=PALETTE["text_dim"])

        def show_signal():
            if not state["running"]:
                return
            if state["trial"] >= state["max_trials"]:
                finish_test()
                return
            work_canvas.delete("all")
            state["start_time"] = time.time()

            if state["mode"] == "simple":
                work_canvas.config(bg=PALETTE["accent_red"])
                for r in range(200, 40, -30):
                    work_canvas.create_oval(500 - r, 220 - r, 500 + r, 220 + r,
                                            outline="#ffffff", width=2, stipple="gray25")
                work_canvas.create_text(500, 220, text="PRESS SPACE!",
                                        font=(FONT_FAMILY, 36, "bold"), fill="#ffffff")
            else:
                colors = [
                    ("#ff4d6d", "R", "RED"),
                    ("#2dde98", "G", "GREEN"),
                    ("#1e90ff", "B", "BLUE"),
                    ("#ff9f43", "Y", "YELLOW"),
                ]
                state["current_color"] = random.choice(colors)
                cc = state["current_color"]
                work_canvas.config(bg=cc[0])
                for r in range(250, 80, -35):
                    work_canvas.create_oval(500 - r, 220 - r, 500 + r, 220 + r,
                                            outline="#ffffff", width=3, stipple="gray25")
                work_canvas.create_text(500, 190,
                                        text=f"PRESS  {cc[1]}!",
                                        font=(FONT_FAMILY, 34, "bold"), fill="#ffffff")
                work_canvas.create_text(500, 260, text=cc[2],
                                        font=(FONT_FAMILY, 22, "bold"), fill="#ffffff")

        def on_key(event):
            if state["start_time"] is None:
                return
            rt = (time.time() - state["start_time"]) * 1000
            correct = True
            if state["mode"] == "complex":
                kmap = {"r": "#ff4d6d", "g": "#2dde98", "b": "#1e90ff", "y": "#ff9f43"}
                ch = event.char.lower()
                if ch not in kmap or kmap[ch] != state["current_color"][0]:
                    correct = False
            elif state["mode"] == "simple" and event.keysym != "space":
                return

            state["results"].append({"trial": state["trial"] + 1,
                                     "reaction_time": round(rt, 2),
                                     "correct": correct})
            state["trial"] += 1
            state["start_time"] = None

            # Show feedback
            work_canvas.delete("all")
            work_canvas.config(bg=PALETTE["bg_card"])
            rc = PALETTE["accent_green"] if correct else PALETTE["accent_red"]
            rt_text = "CORRECT" if correct else "WRONG"
            for r in range(200, 40, -25):
                work_canvas.create_oval(500 - r, 220 - r, 500 + r, 220 + r,
                                        outline=rc, width=2, stipple="gray25")
            work_canvas.create_text(500, 180, text=rt_text,
                                    font=(FONT_FAMILY, 30, "bold"), fill=rc)
            work_canvas.create_text(500, 250, text=f"{rt:.0f} ms",
                                    font=(FONT_FAMILY, 26, "bold"),
                                    fill=PALETTE["text_primary"])
            update_progress()
            frame.winfo_toplevel().after(1200, show_signal)

        def finish_test():
            frame.winfo_toplevel().unbind("<space>")
            frame.winfo_toplevel().unbind("<KeyPress>")
            work_canvas.delete("all")
            work_canvas.config(bg=PALETTE["bg_card"])
            avg_t = sum(r["reaction_time"] for r in state["results"]) / len(state["results"])
            cc = sum(1 for r in state["results"] if r["correct"])
            acc = (cc / state["max_trials"]) * 100
            rc = PALETTE["accent_green"] if acc >= 80 else PALETTE["accent_orange"]
            for r in range(250, 80, -35):
                work_canvas.create_oval(500 - r, 220 - r, 500 + r, 220 + r,
                                        outline=rc, width=2, stipple="gray25")
            work_canvas.create_text(500, 160, text="TEST COMPLETE!",
                                    font=(FONT_FAMILY, 28, "bold"), fill=rc)
            work_canvas.create_text(500, 220,
                                    text=f"Avg time: {avg_t:.0f} ms",
                                    font=(FONT_FAMILY, 20, "bold"),
                                    fill=PALETTE["text_primary"])
            work_canvas.create_text(500, 270,
                                    text=f"Accuracy: {cc}/{state['max_trials']} ({acc:.0f}%)",
                                    font=(FONT_FAMILY, 18, "bold"),
                                    fill=PALETTE["text_primary"])
            update_progress()
            _save_reaction_results(state)

        def cleanup():
            state["running"] = False
            try:
                frame.winfo_toplevel().unbind("<space>")
                frame.winfo_toplevel().unbind("<KeyPress>")
            except Exception:
                pass

        return cleanup

    nav.show(builder)


def _save_reaction_results(state):
    mode_name = "Simple reaction" if state["mode"] == "simple" else "Complex reaction"
    avg_t = sum(r["reaction_time"] for r in state["results"]) / len(state["results"])
    cc = sum(1 for r in state["results"] if r["correct"])
    data = {
        "timestamp": datetime.now().isoformat(),
        "mode": mode_name,
        "avg_reaction_time": round(avg_t, 2),
        "correct_count": cc,
        "total_trials": state["max_trials"],
        "details": state["results"],
    }
    try:
        with open("results_reaction.json", "a", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)
            f.write("\n")
    except Exception as e:
        print(f"Save error: {e}")


# ---------------------------------------------------------------------------
# SCREEN: Fitts' Law
# ---------------------------------------------------------------------------

def build_fitts_screen(nav: Navigator):

    def builder(frame: tk.Frame):
        state = {
            "results": [],
            "trial": 0,
            "max_trials": 15,
            "start_time": None,
            "dist": 0,
            "size": 0,
            "running": True,
        }
        distances = [100, 200, 300, 400]
        sizes = [30, 50, 70, 90]

        # Header
        hdr = tk.Frame(frame, bg=PALETTE["bg_dark"])
        hdr.pack(fill="x")
        back_btn = make_button(hdr, "< BACK", lambda: build_main_menu(nav),
                               color=PALETTE["text_dim"], width=8, height=1, font_size=10)
        back_btn.pack(anchor="nw", padx=10, pady=8)

        title_cv = tk.Canvas(hdr, width=1100, height=90,
                             bg=PALETTE["bg_dark"], highlightthickness=0)
        title_cv.pack()
        for off in range(8, 0, -2):
            a = max(0, 255 - off * 30)
            title_cv.create_text(550, 30, text="FITTS' LAW",
                                 font=(FONT_FAMILY, 32, "bold"),
                                 fill=f"#{a:02x}{int(a*0.45):02x}fc")
        title_cv.create_text(550, 30, text="FITTS' LAW",
                             font=(FONT_FAMILY, 32, "bold"),
                             fill=PALETTE["accent_purple"])
        title_cv.create_text(550, 65, text="t = a + b * log2(S/D + 1)",
                             font=("Courier New", 13, "italic"),
                             fill=PALETTE["text_secondary"])

        # Status
        status_label = tk.Label(frame, text="Trial 0/15",
                                font=(FONT_FAMILY, 13, "bold"),
                                fg=PALETTE["text_primary"], bg=PALETTE["bg_dark"])
        status_label.pack(pady=4)

        # Canvas
        canvas = tk.Canvas(frame, width=1000, height=500, bg=PALETTE["bg_card"],
                           highlightbackground=PALETTE["accent_purple"],
                           highlightthickness=3)
        canvas.pack(pady=8)

        start_btn = make_button(frame, "START TEST", lambda: start_test(),
                                color=PALETTE["accent_purple"], width=20, height=2)
        start_btn.pack(pady=10)

        def start_test():
            start_btn.config(state="disabled")
            state["results"] = []
            state["trial"] = 0
            show_target()

        def show_target():
            if not state["running"]:
                return
            if state["trial"] >= state["max_trials"]:
                finish_test()
                return
            canvas.delete("all")
            dist = random.choice(distances)
            sz = random.choice(sizes)
            state["dist"] = dist
            state["size"] = sz
            cx, cy = 500, 250
            angle = random.uniform(0, 2 * math.pi)
            tx = cx + dist * math.cos(angle)
            ty = cy + dist * math.sin(angle)

            # Start point
            canvas.create_oval(cx - 10, cy - 10, cx + 10, cy + 10,
                               fill=PALETTE["accent_purple"], outline=PALETTE["accent_purple"], width=2)
            canvas.create_oval(cx - 3, cy - 3, cx + 3, cy + 3, fill="#fff", outline="#fff")

            # Dashed guide line
            canvas.create_line(cx, cy, tx, ty, fill="#333", dash=(3, 5), width=1)

            # Target glow rings
            for i in range(4, 0, -1):
                r = sz / 2 + i * 4
                alpha_v = 80 + i * 20
                gc = f"#{alpha_v:02x}3050"
                canvas.create_oval(tx - r, ty - r, tx + r, ty + r, fill=gc, outline="")

            # Target
            target = canvas.create_oval(tx - sz / 2, ty - sz / 2, tx + sz / 2, ty + sz / 2,
                                        fill=PALETTE["accent_red"], outline="#fff", width=3,
                                        tags="target")
            canvas.create_oval(tx - 4, ty - 4, tx + 4, ty + 4, fill="#fff", outline="#fff",
                               tags="target")

            state["start_time"] = time.time()
            canvas.tag_bind("target", "<Button-1>", on_click)
            status_label.config(
                text=f"Trial {state['trial'] + 1}/{state['max_trials']}  |  "
                     f"Distance: {dist}px  |  Size: {sz}px")

        def on_click(event):
            if state["start_time"] is None:
                return
            rt = (time.time() - state["start_time"]) * 1000
            a_c, b_c = 50, 150
            predicted = a_c + b_c * math.log2(state["dist"] / state["size"] + 1)
            state["results"].append({
                "trial": state["trial"] + 1,
                "distance": state["dist"],
                "size": state["size"],
                "reaction_time": round(rt, 2),
                "predicted_time": round(predicted, 2),
            })
            state["trial"] += 1
            state["start_time"] = None
            frame.winfo_toplevel().after(400, show_target)

        def finish_test():
            canvas.delete("all")
            start_btn.config(state="normal")
            avg_t = sum(r["reaction_time"] for r in state["results"]) / len(state["results"])
            avg_p = sum(r["predicted_time"] for r in state["results"]) / len(state["results"])
            dev = abs(avg_t - avg_p)

            # Results display
            draw_gradient_rect(canvas, 250, 50, 750, 450,
                               PALETTE["bg_card"], PALETTE["bg_medium"])
            canvas.create_rectangle(250, 50, 750, 450,
                                    outline=PALETTE["accent_purple"], width=2)
            canvas.create_text(500, 110, text="TEST COMPLETE!",
                               font=(FONT_FAMILY, 26, "bold"),
                               fill=PALETTE["accent_purple"])
            canvas.create_text(500, 180,
                               text=f"Avg reaction time: {avg_t:.1f} ms",
                               font=(FONT_FAMILY, 16, "bold"),
                               fill=PALETTE["text_primary"])
            canvas.create_text(500, 220,
                               text=f"Predicted time: {avg_p:.1f} ms",
                               font=(FONT_FAMILY, 16),
                               fill=PALETTE["text_secondary"])
            canvas.create_text(500, 260,
                               text=f"Deviation: {dev:.1f} ms",
                               font=(FONT_FAMILY, 16),
                               fill=PALETTE["accent_orange"])

            # Mini bar chart of trial times
            canvas.create_text(500, 310, text="Trial times:",
                               font=(FONT_FAMILY, 11), fill=PALETTE["text_secondary"])
            max_rt = max(r["reaction_time"] for r in state["results"])
            bar_w = 400 / len(state["results"])
            for i, r in enumerate(state["results"]):
                bh = (r["reaction_time"] / max_rt) * 100
                bx = 300 + i * bar_w
                canvas.create_rectangle(bx, 420 - bh, bx + bar_w - 2, 420,
                                        fill=PALETTE["accent_purple"], outline="")

            status_label.config(text="Test finished")
            _save_fitts_results(state, avg_t, avg_p)

        def cleanup():
            state["running"] = False

        return cleanup

    nav.show(builder)


def _save_fitts_results(state, avg_t, avg_p):
    data = {
        "timestamp": datetime.now().isoformat(),
        "module": "Fitts' Law",
        "avg_reaction_time": round(avg_t, 2),
        "avg_predicted_time": round(avg_p, 2),
        "details": state["results"],
    }
    try:
        with open("results_fitts.json", "a", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)
            f.write("\n")
    except Exception as e:
        print(f"Save error: {e}")


# ---------------------------------------------------------------------------
# SCREEN: Hick's Law
# ---------------------------------------------------------------------------

def build_hick_screen(nav: Navigator):

    def builder(frame: tk.Frame):
        state = {
            "results": [],
            "trial": 0,
            "max_trials": 20,
            "start_time": None,
            "target_num": 0,
            "n_choices": 0,
            "running": True,
        }
        choice_counts = [2, 4, 6, 8]

        # Header
        hdr = tk.Frame(frame, bg=PALETTE["bg_dark"])
        hdr.pack(fill="x")
        back_btn = make_button(hdr, "< BACK", lambda: build_main_menu(nav),
                               color=PALETTE["text_dim"], width=8, height=1, font_size=10)
        back_btn.pack(anchor="nw", padx=10, pady=8)

        title_cv = tk.Canvas(hdr, width=1100, height=90,
                             bg=PALETTE["bg_dark"], highlightthickness=0)
        title_cv.pack()
        for off in range(8, 0, -2):
            a = max(0, 255 - off * 30)
            title_cv.create_text(550, 30, text="HICK'S LAW",
                                 font=(FONT_FAMILY, 32, "bold"),
                                 fill=f"#{a:02x}{int(a*0.62):02x}2b")
        title_cv.create_text(550, 30, text="HICK'S LAW",
                             font=(FONT_FAMILY, 32, "bold"),
                             fill=PALETTE["accent_orange"])
        title_cv.create_text(550, 65, text="t = a + b * log2(n + 1)",
                             font=("Courier New", 13, "italic"),
                             fill=PALETTE["text_secondary"])

        # Status
        status_label = tk.Label(frame, text="Trial 0/20",
                                font=(FONT_FAMILY, 13, "bold"),
                                fg=PALETTE["text_primary"], bg=PALETTE["bg_dark"])
        status_label.pack(pady=4)

        # Target display
        target_cv = tk.Canvas(frame, width=600, height=90,
                              bg=PALETTE["bg_dark"], highlightthickness=0)
        target_cv.pack(pady=6)
        draw_gradient_rect(target_cv, 0, 0, 600, 90,
                           PALETTE["accent_orange"],
                           interpolate_color(PALETTE["accent_orange"], "#000000", 0.3))
        target_cv.create_rectangle(0, 0, 600, 90, outline="#fff", width=2)
        target_cv.create_text(300, 20, text="FIND NUMBER:",
                              font=(FONT_FAMILY, 11, "bold"), fill="#ffffff")
        target_text = target_cv.create_text(300, 60, text="--",
                                            font=(FONT_FAMILY, 36, "bold"), fill="#ffffff")

        # Buttons area
        btn_area = tk.Frame(frame, bg=PALETTE["bg_dark"])
        btn_area.pack(pady=10)

        start_btn = make_button(frame, "START TEST", lambda: start_test(),
                                color=PALETTE["accent_orange"], width=20, height=2)
        start_btn.pack(pady=8)

        button_colors = [
            "#e74c3c", "#3498db", "#2ecc71", "#f39c12",
            "#9b59b6", "#1abc9c", "#e67e22", "#34495e",
        ]

        def start_test():
            start_btn.config(state="disabled")
            state["results"] = []
            state["trial"] = 0
            show_choice()

        def show_choice():
            if not state["running"]:
                return
            if state["trial"] >= state["max_trials"]:
                finish_test()
                return
            for w in btn_area.winfo_children():
                w.destroy()

            n = random.choice(choice_counts)
            state["n_choices"] = n
            state["target_num"] = random.randint(1, n)
            target_cv.itemconfigure(target_text, text=str(state["target_num"]))

            numbers = list(range(1, n + 1))
            random.shuffle(numbers)
            cols = min(4, n)

            for i, num in enumerate(numbers):
                r = i // cols
                c = i % cols
                bc = button_colors[i % len(button_colors)]
                btn = tk.Button(
                    btn_area, text=str(num),
                    font=(FONT_FAMILY, 22, "bold"),
                    width=7, height=3,
                    bg=bc, fg="#ffffff",
                    relief="flat", cursor="hand2",
                    activebackground=interpolate_color(bc, "#ffffff", 0.15),
                    activeforeground="#ffffff",
                    command=lambda nn=num: on_click(nn),
                )
                btn.grid(row=r, column=c, padx=12, pady=12)

                def _enter(e, _bc=bc):
                    e.widget.config(highlightbackground="#ffffff", highlightthickness=3)

                def _leave(e):
                    e.widget.config(highlightthickness=0)

                btn.bind("<Enter>", _enter)
                btn.bind("<Leave>", _leave)

            state["start_time"] = time.time()
            status_label.config(
                text=f"Trial {state['trial'] + 1}/{state['max_trials']}  |  Choices: {n}")

        def on_click(chosen):
            if state["start_time"] is None:
                return
            rt = (time.time() - state["start_time"]) * 1000
            correct = (chosen == state["target_num"])
            a_c, b_c = 50, 150
            predicted = a_c + b_c * math.log2(state["n_choices"] + 1)
            state["results"].append({
                "trial": state["trial"] + 1,
                "n_choices": state["n_choices"],
                "target": state["target_num"],
                "chosen": chosen,
                "correct": correct,
                "reaction_time": round(rt, 2),
                "predicted_time": round(predicted, 2),
            })
            state["trial"] += 1
            state["start_time"] = None
            frame.winfo_toplevel().after(400, show_choice)

        def finish_test():
            for w in btn_area.winfo_children():
                w.destroy()
            start_btn.config(state="normal")
            target_cv.itemconfigure(target_text, text="DONE")

            avg_t = sum(r["reaction_time"] for r in state["results"]) / len(state["results"])
            avg_p = sum(r["predicted_time"] for r in state["results"]) / len(state["results"])
            cc = sum(1 for r in state["results"] if r["correct"])
            acc = (cc / state["max_trials"]) * 100

            result_frame = tk.Frame(btn_area, bg=PALETTE["bg_dark"])
            result_frame.pack(pady=20)

            rc = PALETTE["accent_green"] if acc >= 80 else PALETTE["accent_orange"]
            lines = [
                ("TEST COMPLETE!", rc, 24),
                (f"Avg time: {avg_t:.0f} ms", PALETTE["text_primary"], 18),
                (f"Predicted: {avg_p:.0f} ms", PALETTE["text_secondary"], 16),
                (f"Correct: {cc}/{state['max_trials']} ({acc:.0f}%)", rc, 18),
            ]
            for txt, clr, fs in lines:
                tk.Label(result_frame, text=txt,
                         font=(FONT_FAMILY, fs, "bold"),
                         fg=clr, bg=PALETTE["bg_dark"]).pack(pady=3)

            status_label.config(text="Test finished")
            _save_hick_results(state, avg_t, avg_p, cc)

        def cleanup():
            state["running"] = False

        return cleanup

    nav.show(builder)


def _save_hick_results(state, avg_t, avg_p, correct_count):
    data = {
        "timestamp": datetime.now().isoformat(),
        "module": "Hick's Law",
        "avg_reaction_time": round(avg_t, 2),
        "avg_predicted_time": round(avg_p, 2),
        "correct_count": correct_count,
        "total_trials": state["max_trials"],
        "details": state["results"],
    }
    try:
        with open("results_hick.json", "a", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)
            f.write("\n")
    except Exception as e:
        print(f"Save error: {e}")


# ---------------------------------------------------------------------------
# SCREEN: Results Analyzer
# ---------------------------------------------------------------------------

def build_results_screen(nav: Navigator):

    def builder(frame: tk.Frame):
        # Header
        hdr = tk.Frame(frame, bg=PALETTE["bg_dark"])
        hdr.pack(fill="x")
        back_btn = make_button(hdr, "< BACK", lambda: build_main_menu(nav),
                               color=PALETTE["text_dim"], width=8, height=1, font_size=10)
        back_btn.pack(anchor="nw", padx=10, pady=8)

        title_cv = tk.Canvas(hdr, width=1100, height=60,
                             bg=PALETTE["bg_dark"], highlightthickness=0)
        title_cv.pack()
        title_cv.create_text(550, 30, text="EXPERIMENT RESULTS",
                             font=(FONT_FAMILY, 28, "bold"),
                             fill=PALETTE["accent_pink"])

        # Table container
        table_frame = tk.Frame(frame, bg=PALETTE["bg_card"],
                               highlightbackground=PALETTE["accent_pink"],
                               highlightthickness=2)
        table_frame.pack(pady=10, padx=30, fill="both", expand=True)

        # Style
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("PP.Treeview",
                        background=PALETTE["bg_card"],
                        foreground=PALETTE["text_primary"],
                        fieldbackground=PALETTE["bg_card"],
                        borderwidth=0,
                        font=(FONT_FAMILY, 10))
        style.configure("PP.Treeview.Heading",
                        background=PALETTE["accent_pink"],
                        foreground="#ffffff",
                        borderwidth=0,
                        font=(FONT_FAMILY, 11, "bold"))
        style.map("PP.Treeview",
                  background=[("selected", PALETTE["accent_purple"])])

        columns = ("Date", "Module", "Avg Time (ms)", "Accuracy (%)")
        tree = ttk.Treeview(table_frame, columns=columns, show="headings",
                            height=18, style="PP.Treeview")
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=230, anchor="center")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        tree.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        scrollbar.pack(side="right", fill="y", pady=10)

        def load_results():
            tree.delete(*tree.get_children())
            files = ["results_reaction.json", "results_fitts.json", "results_hick.json"]
            for fn in files:
                if not os.path.exists(fn):
                    continue
                try:
                    with open(fn, "r", encoding="utf-8") as f:
                        for line in f:
                            if not line.strip():
                                continue
                            d = json.loads(line)
                            date = datetime.fromisoformat(d["timestamp"]).strftime("%Y-%m-%d %H:%M")
                            module = d.get("mode") or d.get("module", "")
                            avg_t = d.get("avg_reaction_time", 0)
                            acc = ""
                            if "correct_count" in d and "total_trials" in d:
                                acc = f"{(d['correct_count'] / d['total_trials']) * 100:.1f}"
                            tree.insert("", "end", values=(date, module, f"{avg_t:.2f}", acc))
                except Exception as e:
                    print(f"Error reading {fn}: {e}")

        def export_excel():
            try:
                from openpyxl import Workbook
                wb = Workbook()
                ws = wb.active
                ws.title = "Results"
                ws.append(list(columns))
                for item in tree.get_children():
                    ws.append(list(tree.item(item)["values"]))
                fn = filedialog.asksaveasfilename(
                    defaultextension=".xlsx",
                    filetypes=[("Excel files", "*.xlsx")],
                    initialfile=f"results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                )
                if fn:
                    wb.save(fn)
                    messagebox.showinfo("Success", f"Exported to:\n{fn}")
            except ImportError:
                messagebox.showerror("Error", "openpyxl not installed.\nRun: pip install openpyxl")
            except Exception as e:
                messagebox.showerror("Error", str(e))

        def clear_results():
            if messagebox.askyesno("Confirm", "Delete all results?"):
                for fn in ["results_reaction.json", "results_fitts.json", "results_hick.json"]:
                    if os.path.exists(fn):
                        os.remove(fn)
                load_results()

        # Buttons
        btn_frame = tk.Frame(frame, bg=PALETTE["bg_dark"])
        btn_frame.pack(pady=10)
        for text, cmd, color in [
            ("Export Excel", export_excel, PALETTE["accent_green"]),
            ("Refresh", load_results, PALETTE["accent_cyan"]),
            ("Clear All", clear_results, PALETTE["accent_red"]),
        ]:
            make_button(btn_frame, text, cmd, color=color, width=16, height=2, font_size=11) \
                .pack(side="left", padx=8)

        load_results()
        return None

    nav.show(builder)


# ---------------------------------------------------------------------------
# Application entry point
# ---------------------------------------------------------------------------

def main():
    root = tk.Tk()
    root.title("PP Trainer v2.0")
    root.geometry("1100x750")
    root.resizable(False, False)
    root.configure(bg=PALETTE["bg_dark"])

    # Center window on screen
    root.update_idletasks()
    sw = root.winfo_screenwidth()
    sh = root.winfo_screenheight()
    x = (sw - 1100) // 2
    y = (sh - 750) // 2
    root.geometry(f"1100x750+{x}+{y}")

    nav = Navigator(root)
    build_main_menu(nav)

    root.mainloop()


if __name__ == "__main__":
    main()
