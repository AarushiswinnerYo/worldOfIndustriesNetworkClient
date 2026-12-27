import customtkinter as ctk
from PIL import Image, ImageDraw, ImageFilter

ctk.set_appearance_mode("dark")


def create_glowing_bg(width, height):
    """Generates a smooth black-to-purple glowing background image."""
    img = Image.new("RGB", (width, height), (0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Bottom linear purple gradient (starts ~50% down the screen)
    start_y = int(height * 0.50)
    for y in range(start_y, height):
        ratio = (y - start_y) / (height - start_y)
        r = int(75 * ratio)
        g = int(0 * ratio)
        b = int(130 * ratio)
        draw.line([(0, y), (width, y)], fill=(r, g, b))

    # Add a soft glowing aura around the bottom center and behind the cards
    glow = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    g_draw = ImageDraw.Draw(glow)

    # Bottom horizon glow
    g_draw.ellipse(
        [-100, height - 220, width + 100, height + 180],
        fill=(138, 43, 226, 130)
    )

    # Subtle purple glow halos behind the 4 card slots
    card_w = (width - 40 - 60) // 4
    for i in range(4):
        x1 = 20 + i * (card_w + 20)
        x2 = x1 + card_w
        g_draw.rounded_rectangle(
            [x1 - 8, 72, x2 + 8, 468],
            radius=22,
            fill=(138, 43, 226, 110)
        )

    glow = glow.filter(ImageFilter.GaussianBlur(radius=22))
    img = Image.alpha_composite(img.convert("RGBA"), glow)
    return img.convert("RGB")


class DashboardApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Fixed 720p borderless window
        self.W, self.H = 1280, 720
        self.geometry(f"{self.W}x{self.H}")
        self.resizable(False, False)
        self.overrideredirect(True)  # Borderless / no OS title bar

        # Drag state
        self._drag_x = 0
        self._drag_y = 0

        # --- Glowing Background Layer ---
        bg_pil = create_glowing_bg(self.W, self.H)
        self.bg_image = ctk.CTkImage(light_image=bg_pil, dark_image=bg_pil, size=(self.W, self.H))
        bg_label = ctk.CTkLabel(self, image=self.bg_image, text="")
        bg_label.place(x=0, y=0, relwidth=1, relheight=1)

        # --- Top Title Bar (borderless, draggable) ---
        self.title_bar = ctk.CTkFrame(self, fg_color="#000000", width=self.W, height=56, corner_radius=0)
        self.title_bar.place(x=0, y=0)
        self.title_bar.bind("<Button-1>", self.start_drag)
        self.title_bar.bind("<B1-Motion>", self.do_drag)

        logo = ctk.CTkLabel(
            self.title_bar, text="", width=34, height=34,
            fg_color="white", corner_radius=4
        )
        logo.place(x=20, y=11)

        title = ctk.CTkLabel(
            self.title_bar, text="Hello, Winner",
            font=("Segoe UI", 16), text_color="white"
        )
        title.place(x=68, y=14)
        title.bind("<Button-1>", self.start_drag)
        title.bind("<B1-Motion>", self.do_drag)

        btn_close = ctk.CTkButton(
            self.title_bar, text="✕", width=40, height=36,
            fg_color="transparent", hover_color="#330066",
            font=("Segoe UI", 16), command=self.destroy
        )
        btn_close.place(x=self.W - 50, y=10)

        btn_min = ctk.CTkButton(
            self.title_bar, text="—", width=40, height=36,
            fg_color="transparent", hover_color="#330066",
            font=("Segoe UI", 16), command=self.minimize_window
        )
        btn_min.place(x=self.W - 95, y=10)

        # --- 4-Column Cards (placed directly over the glowing halos) ---
        card_w = (self.W - 40 - 60) // 4
        card_h = 380
        card_y = 80

        # Card 1: Raw Materials
        card1 = self.create_card(20, card_y, card_w, card_h)
        self.add_header(card1, "Raw Materials:")
        self.add_scroll_list(card1, [
            ("Wood: 75", False),
            ("Steel:", False),
            ("Type1: 349", True),
            ("Type2: 163", True),
            ("Type3: 25", True),
            ("Consumables:", False),
            ("Cotton: 50", True),
            ("Wool: 20", True),
        ])

        # Card 2: Recipes
        card2 = self.create_card(20 + (card_w + 20), card_y, card_w, card_h)
        self.add_header(card2, "Recipes:")
        self.add_scroll_list(card2, [
            ("Logs: 10", False),
            ("Utensils: 14", False),
            ("Sheets", False),
            ("Steel1: 10", True),
            ("Steel2: 4", True),
            ("Steel3: 0", True),
        ])

        # Card 3: Stats
        card3 = self.create_card(20 + 2 * (card_w + 20), card_y, card_w, card_h)
        stats_box = ctk.CTkLabel(
            card3,
            text="Money: 75685\n\nGroup: Winner\n\nCurrent Valuation: 10000",
            fg_color="#4b009b",
            corner_radius=10,
            font=("Segoe UI", 17),
            text_color="white",
            justify="center",
            pady=18
        )
        stats_box.pack(fill="x", padx=14, pady=14)

        # Card 4: Workers
        card4 = self.create_card(20 + 3 * (card_w + 20), card_y, card_w, card_h)
        workers_box = ctk.CTkLabel(
            card4,
            text="Workers: 0",
            fg_color="#4b009b",
            corner_radius=10,
            font=("Segoe UI", 18),
            text_color="white",
            anchor="w",
            padx=16,
            pady=12
        )
        workers_box.pack(fill="x", padx=14, pady=14)

    def create_card(self, x, y, w, h):
        card = ctk.CTkFrame(
            self,
            width=w,
            height=h,
            fg_color="#202020",
            corner_radius=16,
            border_width=1,
            border_color="#8a2be2"
        )
        card.place(x=x, y=y)
        card.pack_propagate(False)
        return card

    def add_header(self, parent, text):
        header = ctk.CTkLabel(
            parent,
            text=text,
            fg_color="#4b009b",
            corner_radius=10,
            font=("Segoe UI", 22),
            text_color="white",
            padx=16,
            pady=10
        )
        header.pack(anchor="w", padx=14, pady=(14, 10))

    def add_scroll_list(self, parent, items):
        scroll = ctk.CTkScrollableFrame(
            parent,
            fg_color="transparent",
            scrollbar_button_color="#4b009b",
            scrollbar_button_hover_color="#6a0dad"
        )
        scroll.pack(fill="both", expand=True, padx=10, pady=(0, 12))

        for text, indent in items:
            lbl = ctk.CTkLabel(
                scroll,
                text=text,
                font=("Segoe UI", 14),
                text_color="white",
                anchor="w"
            )
            lbl.pack(fill="x", padx=(24 if indent else 8, 0), pady=4)

    # --- Window Dragging & Minimize ---
    def start_drag(self, event):
        self._drag_x = event.x
        self._drag_y = event.y

    def do_drag(self, event):
        x = self.winfo_x() + (event.x - self._drag_x)
        y = self.winfo_y() + (event.y - self._drag_y)
        self.geometry(f"+{x}+{y}")

    def minimize_window(self):
        self.overrideredirect(False)
        self.iconify()
        self.bind("", self._restore_frameless)

    def _restore_frameless(self, event):
        if self.state() == "normal":
            self.overrideredirect(True)
            self.unbind("")


if __name__ == "__main__":
    app = DashboardApp()
    app.mainloop()