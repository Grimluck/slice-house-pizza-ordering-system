import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

PIZZA_PRICES = {
    "Classic Cheese": 199,
    "Pepperoni": 249,
    "Hawaiian": 239,
    "BBQ Chicken": 279,
    "Garden Veggie": 229,
}
SIZE_EXTRA = {"Personal": 0, "Regular": 50, "Family": 120}
TOPPING_PRICES = {
    "Extra Cheese": 35,
    "Mushrooms": 25,
    "Black Olives": 20,
    "Bacon": 45,
    "Jalapeños": 20,
}

BG, CARD, DARK = "#eef5f0", "#ffffff", "#173f35"
ACCENT, MUTED, BORDER = "#2e8b57", "#61756a", "#d5e4d9"


class PizzaOrderingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Slice House | Pizza Ordering")
        self.root.geometry("1000x780")
        self.root.minsize(680, 600)
        self.root.resizable(True, True)  # Allow both width and height resizing.
        self.root.configure(bg=BG)

        self.pizza_var = tk.StringVar(value="Classic Cheese")
        self.size_var = tk.StringVar(value="Personal")
        self.quantity_var = tk.StringVar(value="1")
        self.topping_vars = {
            name: tk.BooleanVar(value=False) for name in TOPPING_PRICES
        }

        self.build_interface()

    def build_interface(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TCombobox", padding=7)
        self.scroll_shell = tk.Frame(self.root, bg=BG)
        self.scroll_shell.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(
            self.scroll_shell, bg=BG, highlightthickness=0, borderwidth=0
        )
        self.vertical_scrollbar = ttk.Scrollbar(
            self.scroll_shell, orient="vertical", command=self.canvas.yview
        )
        self.canvas.configure(yscrollcommand=self.vertical_scrollbar.set)

        self.vertical_scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        self.page = tk.Frame(self.canvas, bg=BG)
        self.page_window = self.canvas.create_window(
            (0, 0), window=self.page, anchor="nw"
        )
        self.page.bind("<Configure>", self.update_scroll_region)
        self.canvas.bind("<Configure>", self.resize_page_width)
        self.canvas.bind_all("<MouseWheel>", self.on_mousewheel)
        self.canvas.bind_all("<Button-4>", self.on_mousewheel_linux)
        self.canvas.bind_all("<Button-5>", self.on_mousewheel_linux)

        header = tk.Frame(self.page, bg=DARK, padx=28, pady=18)
        header.pack(fill="x")
        tk.Label(header, text="SLICE HOUSE", bg=DARK, fg="#a8e6bd",
                 font=("Arial", 12, "bold")).pack(anchor="w")
        tk.Label(header, text="Build your perfect pizza.", bg=DARK, fg="white",
                 font=("Arial", 23, "bold")).pack(anchor="w", pady=(5, 2))
        tk.Label(header, text="Choose your flavor, customize it, and place your order.",
                 bg=DARK, fg="#d8e9dd", font=("Arial", 10)).pack(anchor="w")

        self.content = tk.Frame(self.page, bg=BG, padx=18, pady=18)
        self.content.pack(fill="both", expand=True)
        self.content.grid_rowconfigure(0, weight=1)
        self.content.grid_columnconfigure(0, weight=1, uniform="panels")
        self.content.grid_columnconfigure(1, weight=1, uniform="panels")

        self.order_card = tk.Frame(self.content, bg=CARD, padx=20, pady=18,
                                   highlightbackground=BORDER, highlightthickness=1)
        self.receipt_card = tk.Frame(self.content, bg=CARD, padx=20, pady=18,
                                     highlightbackground=BORDER, highlightthickness=1)

        self.build_order_panel()
        self.build_receipt_panel()
        self.arrange_panels(self.root.winfo_width())

        tk.Label(self.page, text="SLICE HOUSE  •  Freshly made, just for you",
                 bg=BG, fg=MUTED, font=("Arial", 9)).pack(pady=(0, 10))

    def update_scroll_region(self, _event=None):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def resize_page_width(self, event):
        self.canvas.itemconfigure(self.page_window, width=event.width)
        self.arrange_panels(event.width)
        self.update_scroll_region()

    def on_mousewheel(self, event):
        if event.delta:
            self.canvas.yview_scroll(int(-event.delta / 120) or
                                     (-1 if event.delta > 0 else 1), "units")

    def on_mousewheel_linux(self, event):
        self.canvas.yview_scroll(-1 if event.num == 4 else 1, "units")

    def arrange_panels(self, width):
        layout = "stacked" if width < 920 else "columns"
        if getattr(self, "_current_layout", None) == layout:
            return
        self._current_layout = layout
        for widget in (self.order_card, self.receipt_card):
            widget.grid_forget()
        if layout == "stacked":
            self.content.grid_columnconfigure(0, weight=1)
            self.content.grid_columnconfigure(1, weight=0)
            self.content.grid_rowconfigure(0, weight=0)
            self.content.grid_rowconfigure(1, weight=1)
            self.order_card.grid(row=0, column=0, sticky="nsew", pady=(0, 10))
            self.receipt_card.grid(row=1, column=0, sticky="nsew")
        else:
            self.content.grid_columnconfigure(0, weight=1, uniform="panels")
            self.content.grid_columnconfigure(1, weight=1, uniform="panels")
            self.content.grid_rowconfigure(0, weight=1)
            self.content.grid_rowconfigure(1, weight=0)
            self.order_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
            self.receipt_card.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

    def section_title(self, parent, title, subtitle):
        tk.Label(parent, text=title, bg=CARD, fg=DARK,
                 font=("Arial", 16, "bold")).pack(anchor="w")
        subtitle_label = tk.Label(
            parent, text=subtitle, bg=CARD, fg=MUTED,
            font=("Arial", 9), wraplength=360, justify="left"
        )
        subtitle_label.pack(anchor="w", pady=(4, 12))

        def fit_subtitle(event):
            subtitle_label.configure(wraplength=max(220, event.width - 44))

        parent.bind("<Configure>", fit_subtitle)

    def field_label(self, parent, text):
        tk.Label(parent, text=text, bg=CARD, fg=DARK,
                 font=("Arial", 10, "bold")).pack(anchor="w", pady=(8, 5))

    def build_order_panel(self):
        self.section_title(self.order_card, "Create your order",
                           "Select your pizza, size, toppings, and quantity.")

        self.field_label(self.order_card, "1. CHOOSE YOUR PIZZA")
        ttk.Combobox(self.order_card, textvariable=self.pizza_var,
                     values=list(PIZZA_PRICES), state="readonly").pack(fill="x")

        self.field_label(self.order_card, "2. SELECT A SIZE")
        for size, extra in SIZE_EXTRA.items():
            tk.Radiobutton(
                self.order_card, text=f"{size}  (+₱{extra})",
                variable=self.size_var, value=size, bg=CARD, fg=DARK,
                activebackground=CARD, selectcolor="#dff2e5",
                font=("Arial", 9), cursor="hand2"
            ).pack(anchor="w", pady=1)

        self.field_label(self.order_card, "3. ADD EXTRA TOPPINGS")
        for topping, price in TOPPING_PRICES.items():
            tk.Checkbutton(
                self.order_card, text=f"{topping}  (+₱{price})",
                variable=self.topping_vars[topping], bg=CARD, fg=DARK,
                activebackground=CARD, selectcolor="#dff2e5",
                font=("Arial", 9), cursor="hand2"
            ).pack(anchor="w", pady=0)

        self.field_label(self.order_card, "4. QUANTITY")
        qty_row = tk.Frame(self.order_card, bg=CARD)
        qty_row.pack(fill="x")
        self.quantity_spin = tk.Spinbox(
            qty_row, from_=1, to=50, width=8, textvariable=self.quantity_var,
            font=("Arial", 11), relief="solid", bd=1
        )
        self.quantity_spin.pack(side="left")
        tk.Label(qty_row, text="  (1 to 50 pizzas)", bg=CARD,
                 fg=MUTED, font=("Arial", 9)).pack(side="left")

        buttons = tk.Frame(self.order_card, bg=CARD)
        buttons.pack(fill="x", pady=(16, 0))
        tk.Button(buttons, text="PLACE ORDER", command=self.calculate_total,
                  bg=ACCENT, fg="white", activebackground="#216b43",
                  activeforeground="white", font=("Arial", 10, "bold"),
                  relief="flat", padx=14, pady=10, cursor="hand2").pack(
                      side="left", fill="x", expand=True, padx=(0, 5))
        tk.Button(buttons, text="RESET", command=self.reset_order,
                  bg="#e7f0e9", fg=DARK, activebackground="#d5e4d9",
                  font=("Arial", 10, "bold"), relief="flat",
                  padx=14, pady=10, cursor="hand2").pack(side="left", padx=(5, 0))

    def build_receipt_panel(self):
        self.section_title(self.receipt_card, "Order summary",
                           "Your itemized receipt appears here after confirmation.")
        self.receipt_text = tk.Text(
            self.receipt_card, height=22, wrap="word",
            font=("Consolas", 10), bg="#f5faf6", fg=DARK,
            relief="flat", padx=12, pady=12
        )
        self.receipt_text.pack(fill="both", expand=True)
        self.show_placeholder()

    def write_receipt(self, text):
        self.receipt_text.config(state="normal")
        self.receipt_text.delete("1.0", tk.END)
        self.receipt_text.insert(tk.END, text)
        self.receipt_text.config(state="disabled")

    def show_placeholder(self):
        self.write_receipt(
            "  YOUR ORDER IS WAITING\n\n"
            "  Select your pizza and options,\n"
            "  then click PLACE ORDER.\n\n"
            "  --------------------------------\n"
            "  Your itemized receipt and total\n"
            "  will appear in this area."
        )

    def calculate_total(self):
        try:
            quantity = int(self.quantity_var.get().strip())
            if not 1 <= quantity <= 50:
                raise ValueError
        except (ValueError, tk.TclError):
            messagebox.showerror("Invalid quantity",
                                 "Enter a whole number from 1 to 50.")
            self.quantity_spin.focus_set()
            return

        pizza = self.pizza_var.get()
        size = self.size_var.get()
        toppings = [t for t, var in self.topping_vars.items() if var.get()]
        base = PIZZA_PRICES[pizza]
        size_extra = SIZE_EXTRA[size]
        toppings_total = sum(TOPPING_PRICES[t] for t in toppings)
        per_pizza = base + size_extra + toppings_total
        total = per_pizza * quantity

        if not messagebox.askyesno(
            "Confirm your order",
            f"Place {quantity} {size.lower()} {pizza} pizza(s)?\n\n"
            f"Total: ₱{total:,.2f}"
        ):
            return

        order_no = datetime.now().strftime("SH-%Y%m%d-%H%M%S")
        lines = [
            "================================",
            "          SLICE HOUSE",
            "          ORDER RECEIPT",
            "================================",
            f"Order No.: {order_no}",
            datetime.now().strftime("Date: %B %d, %Y  %I:%M %p"),
            "--------------------------------",
            f"Pizza:       {pizza}",
            f"Base price:  ₱{base:,.2f}",
            f"Size:        {size}",
            f"Size extra:  ₱{size_extra:,.2f}",
            "", "EXTRA TOPPINGS"
        ]
        if toppings:
            lines.extend(f"{t:<20} ₱{TOPPING_PRICES[t]:,.2f}" for t in toppings)
        else:
            lines.append("No extra toppings")
        lines.extend([
            "--------------------------------",
            f"Price per pizza: ₱{per_pizza:,.2f}",
            f"Quantity:        {quantity}",
            "--------------------------------",
            f"TOTAL AMOUNT:    ₱{total:,.2f}",
            "================================",
            "       THANK YOU FOR ORDERING!",
            "       Enjoy every slice."
        ])
        self.write_receipt("\n".join(lines))
        messagebox.showinfo("Order placed",
                            f"Order placed successfully!\n{order_no}\n"
                            f"Total: ₱{total:,.2f}")

    def reset_order(self):
        self.pizza_var.set("Classic Cheese")
        self.size_var.set("Personal")
        self.quantity_var.set("1")
        for var in self.topping_vars.values():
            var.set(False)
        self.show_placeholder()


if __name__ == "__main__":
    root = tk.Tk()
    PizzaOrderingApp(root)
    root.mainloop()