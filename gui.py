
import tkinter as tk
from pathlib import Path

import customtkinter as ctk
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from PIL import Image, ImageDraw, ImageTk

from graph import plot_graph
from optimizer import optimize

CREAM, CARD, WOOD, DARK = "#FFF4D6", "#FFFBEF", "#A8662B", "#5A3214"
GREEN, GREEN_H, ORANGE, ORANGE_H, RED = "#4F9D2D", "#3C7D20", "#F29A1F", "#D27F0C", "#C0392B"
FONT = "Trebuchet MS"
BASE = Path(__file__).resolve().parent

FILES = {
    "bg": "background.png",
    "greg": "Greg.webp",
    "cow": "Cow.webp",
    "feed": "Cow_Feed.webp",
    "corn": "Corn_HayDay.webp",
    "soy": "Soybean_HayDay.webp",
    "wheat": "Wheat_HayDay.webp"
}

INGREDIENTS = [
    ("corn", "Corn", "X1"),
    ("soy", "Soybean", "X2"),
    ("wheat", "Bran", "X3")
]

# Default problem (our project)
DEFAULT_PRICES = (17.285, 29.647, 16.092)
DEFAULT_TOTAL = 1000

DEFAULT_LIMITS = (
    (0.407, 0.085, ">=", 32),
    (0.407, 0.085, "<=", 52),
    (0.3, 2.5, "<=", 1500),
    (0, 1, "<=", 250)
)


def load(name):
    for folder in (BASE / "assets", BASE):
        path = folder / FILES[name]
        if path.exists():
            return Image.open(path).convert("RGBA")
    raise FileNotFoundError(
        f"Missing image: {FILES[name]} (put it in ./assets or next to gui.py)"
    )


def font(size, bold=True):
    return ctk.CTkFont(FONT, size, "bold" if bold else "normal")


def button(master, text, command, color=GREEN, hover=GREEN_H,
           width=150, height=40, size=15):
    return ctk.CTkButton(
        master,
        text=text,
        command=command,
        fg_color=color,
        hover_color=hover,
        width=width,
        height=height,
        corner_radius=14,
        font=font(size)
    )


def label(master, text, size=14, color=DARK, bold=True, **kw):
    return ctk.CTkLabel(
        master,
        text=text,
        font=font(size, bold),
        text_color=color,
        **kw
    )


def entry(master, width=90, hint=""):
    return ctk.CTkEntry(
        master,
        width=width,
        height=32,
        placeholder_text=hint,
        justify="center",
        fg_color="white",
        text_color=DARK,
        border_color=WOOD,
        font=font(14, False)
    )


class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        ctk.set_appearance_mode("light")
        self.title("Feed & Save")
        self.geometry("1280x740")
        self.minsize(1100, 700)

        self.images = {name: load(name) for name in FILES}
        self.icons = {
            k: self.icon(k, 64)
            for k in ("corn", "soy", "wheat", "feed", "cow")
        }
        self.avatar = self.icon("greg", 82)

        self.canvas = tk.Canvas(self, highlightthickness=0, bd=0)
        self.canvas.pack(fill="both", expand=True)

        self.screen, self.refs, self.job, self.plot = "home", [], None, None
        self.rows = []

        self.build_home()
        self.build_inputs()
        self.example()
        self.build_results()

        self.canvas.bind("<Configure>", self.schedule)
        self.bind("<Return>", lambda e: self.screen == "input" and self.solve())

    # ---------- images and canvas ----------

    def icon(self, name, size):
        img = self.images[name]
        scale = size / max(img.size)
        return ctk.CTkImage(
            img,
            size=(int(img.width * scale), int(img.height * scale))
        )

    def paint(self, img, x, y, anchor="center"):
        photo = ImageTk.PhotoImage(img)
        self.refs.append(photo)
        self.canvas.create_image(x, y, image=photo, anchor=anchor)

    def sprite(self, name, height, x, y):
        img = self.images[name]
        width = int(img.width * height / img.height)
        self.paint(
            img.resize((width, int(height)), Image.LANCZOS),
            x,
            y,
            "s"
        )

    def panel(self, x, y, w, h):
        img = Image.new("RGBA", (w + 8, h + 10), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)

        d.rounded_rectangle(
            (8, 10, w + 7, h + 9),
            30,
            fill=(40, 30, 10, 80)
        )
        d.rounded_rectangle(
            (0, 0, w, h),
            30,
            fill=WOOD,
            outline=DARK,
            width=3
        )
        d.rounded_rectangle(
            (10, 10, w - 10, h - 10),
            22,
            fill=CREAM
        )

        self.paint(img, x, y, "nw")

    def place(self, widget, x, y, w, h):
        self.canvas.create_window(
            x + 24,
            y + 24,
            window=widget,
            anchor="nw",
            width=w - 48,
            height=h - 48
        )

    def schedule(self, _event=None):
        if self.job:
            self.after_cancel(self.job)
        self.job = self.after(60, self.render)

    def show(self, screen):
        self.screen = screen
        self.render()

    def render(self):
        self.job = None
        w, h = self.canvas.winfo_width(), self.canvas.winfo_height()

        if w < 100:
            return

        self.canvas.delete("all")
        self.refs = []

        bg = self.images["bg"]
        scale = max(w / bg.width, h / bg.height)

        self.paint(
            bg.resize(
                (int(bg.width * scale) + 1, int(bg.height * scale) + 1),
                Image.LANCZOS
            ),
            w // 2,
            h // 2
        )

        if self.screen == "home":
            pw, ph = 560, 440
            x, y = (w - pw) // 2, (h - ph) // 2

            self.panel(x, y, pw, ph)
            self.place(self.home, x, y, pw, ph)

            self.sprite("greg", h * 0.55, x / 2, h - 30)
            self.sprite("cow", h * 0.38, w - x / 2, h - 40)

        elif self.screen == "input":
            left = 250

            self.panel(left, 20, w - left - 24, h - 40)
            self.place(self.inputs, left, 20, w - left - 24, h - 40)

            self.panel(14, 70, 222, 210)
            self.place(self.bubble, 14, 70, 222, 210)

            self.sprite("greg", min(h - 330, 410), 125, h - 16)

        else:
            self.panel(24, 20, w - 48, h - 40)
            self.place(self.results, 24, 20, w - 48, h - 40)

    # ---------- screens ----------

    def frame(self):
        return ctk.CTkFrame(
            self.canvas,
            fg_color=CREAM,
            bg_color=CREAM,
            corner_radius=0
        )

    def build_home(self):
        self.home = self.frame()

        label(
            self.home,
            "",
            image=self.icon("feed", 110)
        ).pack()

        label(
            self.home,
            "Feed & Save",
            36
        ).pack(pady=4)

        label(
            self.home,
            "Howdy, farmer! I'm Greg. Let me help you find the best feed mix!",
            15,
            WOOD,
            False,
            wraplength=460,
            justify="center"
        ).pack(pady=6)

        crops = ctk.CTkFrame(
            self.home,
            fg_color="transparent"
        )
        crops.pack(pady=8)

        for key, name, _ in INGREDIENTS:
            label(
                crops,
                name,
                13,
                image=self.icons[key],
                compound="top"
            ).pack(side="left", padx=22)

        button(
            self.home,
            "Let's Get Mixin'!",
            lambda: self.show("input"),
            ORANGE,
            ORANGE_H,
            240,
            50,
            19
        ).pack(pady=(8, 0))

    def build_inputs(self):
        self.bubble = self.frame()

        self.speech = label(
            self.bubble,
            "",
            14,
            wraplength=160,
            justify="center"
        )
        self.speech.pack(expand=True)

        self.say(
            "Enter prices, the total batch, and your limits. Then press Solve!"
        )

        f = self.inputs = self.frame()

        top = ctk.CTkFrame(f, fg_color="transparent")
        top.pack(fill="x")

        label(top, "Build your feed mix", 24).pack(side="left")

        button(
            top,
            "Home",
            lambda: self.show("home"),
            WOOD,
            DARK,
            80,
            32,
            13
        ).pack(side="right")

        cards = ctk.CTkFrame(f, fg_color="transparent")
        cards.pack(fill="x", pady=8)

        self.prices = []

        for i, (key, name, var) in enumerate(INGREDIENTS):
            cards.columnconfigure(i, weight=1, uniform="c")

            card = ctk.CTkFrame(
                cards,
                fg_color=CARD,
                border_width=2,
                border_color=ORANGE,
                corner_radius=16
            )
            card.grid(row=0, column=i, sticky="ew", padx=6)

            label(card, "", image=self.icons[key]).pack(pady=(8, 0))
            label(card, f"{name} ({var})", 16).pack()
            label(card, "Price per kg", 12, WOOD, False).pack()

            e = entry(card, 120)
            e.pack(pady=(0, 10))
            self.prices.append(e)

        total = ctk.CTkFrame(f, fg_color="transparent")
        total.pack(fill="x", pady=2)

        label(total, "Total batch (kg)").pack(side="left", padx=6)

        self.total = entry(total, 120)
        self.total.pack(side="left")

        label(
            total,
            "X1 (Corn) = total - X2 - X3",
            12,
            WOOD,
            False
        ).pack(side="right", padx=6)

        label(
            f,
            "Limits on Soybean (X2) and Bran (X3)",
            16
        ).pack(anchor="w", padx=6, pady=(8, 2))

        bottom = ctk.CTkFrame(f, fg_color="transparent")
        bottom.pack(side="bottom", fill="x", pady=(8, 0))

        button(
            bottom, "+ Add limit", self.add_row,
            WOOD, DARK, 120
        ).pack(side="left", padx=4)

        button(
            bottom, "Load example", self.example,
            ORANGE, ORANGE_H, 130
        ).pack(side="left", padx=4)

        button(
            bottom, "Clear", self.clear,
            WOOD, DARK, 90
        ).pack(side="left", padx=4)

        button(
            bottom, "Solve", self.solve,
            width=200, height=46, size=19
        ).pack(side="right", padx=4)

        self.table = ctk.CTkScrollableFrame(
            f,
            fg_color=CARD,
            corner_radius=12,
            height=80
        )
        self.table.pack(fill="both", expand=True)

        for _ in range(3):
            self.add_row()

    def add_row(self, values=("", "", "<=", "")):
        line = ctk.CTkFrame(
            self.table,
            fg_color="transparent"
        )
        line.pack(pady=3)

        a, b, rhs = entry(line), entry(line), entry(line, 110)

        op = ctk.CTkOptionMenu(
            line,
            values=["<=", ">=", "="],
            width=80,
            fg_color=ORANGE,
            button_color=ORANGE_H,
            font=font(15)
        )

        a.pack(side="left")
        label(line, " × X2   +   ").pack(side="left")
        b.pack(side="left")
        label(line, " × X3   ").pack(side="left")
        op.pack(side="left", padx=8)
        rhs.pack(side="left")

        row = (a, b, op, rhs, line)

        button(
            line,
            "✕",
            lambda: self.remove_row(row),
            RED,
            "#962D22",
            32,
            30,
            13
        ).pack(side="left", padx=8)

        for widget, value in zip((a, b, None, rhs), values):
            if widget and value != "":
                widget.insert(0, str(value))

        op.set(values[2])
        self.rows.append(row)

    def remove_row(self, row):
        self.rows.remove(row)
        row[4].destroy()

    def clear(self):
        for e in self.prices + [self.total]:
            e.delete(0, "end")

        for row in self.rows[:]:
            self.remove_row(row)

        for _ in range(3):
            self.add_row()

        self.say("All clean! Start a new mix.")

    def example(self):
        self.clear()

        for e, value in zip(
            self.prices + [self.total],
            DEFAULT_PRICES + (DEFAULT_TOTAL,)
        ):
            e.insert(0, str(value))

        for row in self.rows[:]:
            self.remove_row(row)

        for values in DEFAULT_LIMITS:
            self.add_row(values)

        self.say("Our cattle feed problem is loaded. Press Solve!")

    def say(self, text, color=DARK):
        self.speech.configure(text=text, text_color=color)

    def number(self, widget, name):
        try:
            value = float(widget.get().strip())
        except ValueError:
            raise ValueError(f"Enter a number for {name}.") from None

        if value != value or abs(value) == float("inf"):
            raise ValueError(f"{name} must be a finite number.")

        return value

    # ---------- solving ----------

    def solve(self):
        try:
            prices = [
                self.number(e, f"{n} price")
                for e, (_, n, _) in zip(self.prices, INGREDIENTS)
            ]

            total = self.number(self.total, "total batch")

            coefficients, operators, rhs = [], [], []

            for i, (a, b, op, r, _) in enumerate(self.rows, 1):
                if not any(e.get().strip() for e in (a, b, r)):
                    continue

                coefficients.append([
                    self.number(a, f"limit {i}, X2"),
                    self.number(b, f"limit {i}, X3")
                ])

                operators.append(op.get())
                rhs.append(self.number(r, f"limit {i}, right side"))

            result = optimize(
                prices,
                coefficients,
                operators,
                rhs,
                total
            )

        except ValueError as error:
            self.say(str(error), RED)
            return

        self.say("Want to tweak something? Change it and solve again.")
        self.fill_results(result)
        self.show("results")

    def build_results(self):
        f = self.results = self.frame()

        head = ctk.CTkFrame(f, fg_color="transparent")
        head.pack(fill="x")

        label(head, "", image=self.avatar).pack(side="left")

        self.verdict = label(
            head,
            "",
            19,
            wraplength=600,
            justify="left"
        )
        self.verdict.pack(side="left", padx=12)

        button(
            head,
            "Edit inputs",
            lambda: self.show("input"),
            ORANGE,
            ORANGE_H,
            130
        ).pack(side="right")

        body = ctk.CTkFrame(f, fg_color="transparent")
        body.pack(fill="both", expand=True, pady=(8, 0))

        self.summary = ctk.CTkScrollableFrame(
            body,
            width=330,
            fg_color="transparent"
        )
        self.summary.pack(side="left", fill="y")

        self.graph_box = ctk.CTkFrame(
            body,
            fg_color="white",
            corner_radius=12
        )
        self.graph_box.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(10, 0)
        )

    def card(self, title, value, image=None, color=DARK):
        box = ctk.CTkFrame(
            self.summary,
            fg_color=CARD,
            border_width=2,
            border_color=ORANGE,
            corner_radius=14
        )
        box.pack(fill="x", pady=4, padx=4)

        if image:
            label(box, "", image=image).pack(side="left", padx=10, pady=6)

        label(
            box,
            title,
            13,
            WOOD,
            False
        ).pack(anchor="w", padx=10, pady=(6, 0))

        label(
            box,
            value,
            20,
            color,
            justify="left"
        ).pack(anchor="w", padx=10, pady=(0, 6))

    def fill_results(self, result):
        for widget in self.summary.winfo_children() + self.graph_box.winfo_children():
            widget.destroy()

        self.plot = None

        if result["status"] != "Optimal":
            self.verdict.configure(
                text=(
                    f"{result['status']}: {result['message']} "
                    "Check your limits and try again."
                ),
                text_color=RED
            )

            self.card("Status", result["status"], self.icons["cow"], RED)

            label(
                self.graph_box,
                "No graph for this result",
                18,
                WOOD
            ).pack(expand=True)

            return

        self.verdict.configure(
            text="Yee-haw! Here is your cheapest feed mix.",
            text_color=DARK
        )

        best = result["optimal_solution"]

        self.card(
            "Minimum total cost",
            f"{result['minimum_cost']:,.3f}",
            self.icons["feed"],
            GREEN
        )

        for (key, name, var), amount in zip(
            INGREDIENTS,
            (best["x1"], best["x2"], best["x3"])
        ):
            self.card(
                f"{name} ({var})",
                f"{amount + 0:,.3f} kg",
                self.icons[key]
            )

        obj = result["objective_function"]

        label(
            self.summary,
            f"Z = {obj['constant']:g} {obj['x2_coefficient']:+g} X2 "
            f"{obj['x3_coefficient']:+g} X3",
            13
        ).pack(pady=6)

        label(
            self.summary,
            "Corner points",
            16
        ).pack(anchor="w", padx=6)

        for i, p in enumerate(result["corner_points"], 1):
            chosen = p == best

            label(
                self.summary,
                f"{'★' if chosen else '•'} X1={p['x1']:.2f}  X2={p['x2']:.2f}  "
                f"X3={p['x3']:.2f}  Z={p['z']:.2f}",
                12,
                GREEN if chosen else DARK,
                chosen
            ).pack(anchor="w", padx=6)

        self.draw_graph(result)

    def draw_graph(self, result):
        # Reuse plot_graph as is: hold back its pop-up window and embed the figure.
        original_show = plt.show
        plt.show = lambda *args, **kwargs: None

        try:
            plot_graph(result)
            figure = plt.gcf()
        finally:
            plt.show = original_show

        axis = figure.axes[0]
        axis.legend(fontsize=8, loc="upper right")
        plt.close(figure)

        self.plot = FigureCanvasTkAgg(
            figure,
            master=self.graph_box
        )
        self.plot.get_tk_widget().pack(
            fill="both",
            expand=True,
            padx=8,
            pady=8
        )
        self.plot.draw()


if __name__ == "__main__":
    ctk.deactivate_automatic_dpi_awareness()
    App().mainloop()
