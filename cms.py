import csv
import sqlite3
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

DB_NAME = "shop_cms.db"

# Colour palette: change these to re-theme the whole app
SIDE, SIDE_HOVER = "#14343B", "#1F4A53"
BG, CARD, LINE = "#EEF2F3", "#FFFFFF", "#D5DEE0"
INK, MUTED = "#17262B", "#5D6F75"
ACCENT, ACCENT_DARK, TINT = "#0F7B6C", "#0A5D52", "#D9EFEA"
DANGER, DANGER_TINT, STRIPE = "#B42318", "#FDECEA", "#F6F9F9"
FONT = "Segoe UI"


class Database:
    """Handles all SQLite database operations."""

    def __init__(self, db_name=DB_NAME):
        self.db_name = db_name
        self.init_db()

    def get_connection(self):
        conn = sqlite3.connect(self.db_name)
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def init_db(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS customers (
                    customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    address TEXT NOT NULL,
                    phone TEXT UNIQUE NOT NULL
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS purchases (
                    purchase_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    customer_id INTEGER NOT NULL,
                    item_name TEXT NOT NULL,
                    quantity INTEGER NOT NULL,
                    unit_price REAL NOT NULL,
                    purchase_date TEXT NOT NULL,
                    FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE CASCADE
                )
            """)
            conn.commit()


class CMSApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Customer Management System")
        self.geometry("1100x720")
        self.minsize(980, 680)

        self.db = Database()
        self.selected_customer_id = None

        self._configure_styles()
        self._build_ui()
        self.load_customers()
        self.load_sales_report()

    def _configure_styles(self):
        self.configure(bg=BG)
        s = ttk.Style(self)
        s.theme_use("clam")
        s.configure(".", font=(FONT, 10), background=CARD, foreground=INK)
        s.configure("Page.TFrame", background=BG)
        s.configure("Side.TFrame", background=SIDE)
        s.configure("Title.TLabel", background=BG, font=(FONT, 20, "bold"))
        s.configure("Section.TLabel", font=(FONT, 12, "bold"))
        s.configure("Field.TLabel", foreground=MUTED, font=(FONT, 9))
        s.configure("Stat.TLabel", foreground=ACCENT_DARK, font=(FONT, 11, "bold"))
        s.configure("Big.TLabel", foreground=ACCENT_DARK, font=(FONT, 28, "bold"))
        s.configure("Brand.TLabel", background=SIDE, foreground="white", font=(FONT, 15, "bold"))

        for name in ("TEntry", "TCombobox"):
            s.configure(name, padding=7, fieldbackground=CARD, bordercolor=LINE,
                        lightcolor=LINE, darkcolor=LINE, arrowsize=14)
            s.map(name, bordercolor=[("focus", ACCENT)], lightcolor=[("focus", ACCENT)])
        s.map("TCombobox", fieldbackground=[("readonly", CARD)])

        def button(name, bg, fg, hover, border=None):
            s.configure(name, background=bg, foreground=fg, padding=(16, 8), relief="flat",
                        bordercolor=border or bg, lightcolor=bg, darkcolor=bg,
                        focuscolor=fg, font=(FONT, 10, "bold"))
            s.map(name, background=[("active", hover)], lightcolor=[("active", hover)],
                  darkcolor=[("active", hover)])

        button("TButton", CARD, INK, BG, LINE)
        button("Accent.TButton", ACCENT, "white", ACCENT_DARK)
        button("Danger.TButton", CARD, DANGER, DANGER_TINT, LINE)
        button("Nav.TButton", SIDE, "#C5D8DB", SIDE_HOVER)
        button("Active.Nav.TButton", ACCENT, "white", ACCENT)
        s.configure("Nav.TButton", anchor="w", padding=(14, 11))

        s.configure("Treeview", rowheight=34, borderwidth=0, fieldbackground=CARD)
        s.layout("Treeview", [("Treeview.treearea", {"sticky": "nswe"})])
        s.configure("Treeview.Heading", background=BG, foreground=MUTED, relief="flat",
                    padding=(8, 8), font=(FONT, 9, "bold"))
        s.map("Treeview.Heading", background=[("active", LINE)])
        s.map("Treeview", background=[("selected", TINT)], foreground=[("selected", INK)])
        s.configure("Vertical.TScrollbar", background=LINE, troughcolor=CARD,
                    bordercolor=CARD, lightcolor=LINE, darkcolor=LINE, arrowcolor=MUTED)

    def _build_ui(self):
        side = ttk.Frame(self, style="Side.TFrame", padding=(14, 24))
        side.pack(side=tk.LEFT, fill=tk.Y)
        ttk.Label(side, text="Shop CMS", style="Brand.TLabel").pack(anchor=tk.W, padx=8, pady=(0, 28))

        main = ttk.Frame(self, style="Page.TFrame", padding=24)
        main.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.pages, self.nav = {}, {}
        for name in ("Customers", "Purchases", "Sales report"):
            self.pages[name] = ttk.Frame(main, style="Page.TFrame")
            ttk.Label(self.pages[name], text=name, style="Title.TLabel").pack(anchor=tk.W, pady=(0, 16))
            self.nav[name] = ttk.Button(side, text=name, width=16, command=lambda n=name: self.show_page(n))
            self.nav[name].pack(fill=tk.X, pady=3)

        self.tab_customers, self.tab_purchases, self.tab_reports = self.pages.values()
        self._build_customers_tab()
        self._build_purchases_tab()
        self._build_reports_tab()
        self.show_page("Customers")

    def show_page(self, name):
        for key, page in self.pages.items():
            page.pack_forget()
            self.nav[key].configure(style="Active.Nav.TButton" if key == name else "Nav.TButton")
        self.pages[name].pack(fill=tk.BOTH, expand=True)
        if name == "Sales report" and hasattr(self, "tree_top"):
            self.load_sales_report()
        elif name == "Purchases":
            self._refresh_customer_dropdown()

    def _card(self, parent, title=None, expand=False, **pack):
        border = tk.Frame(parent, bg=LINE, padx=1, pady=1)
        opts = {"fill": tk.BOTH if expand else tk.X, "expand": expand, "pady": (0, 14)}
        opts.update(pack)
        border.pack(**opts)
        card = ttk.Frame(border, padding=16)
        card.pack(fill=tk.BOTH, expand=True)
        if title:
            ttk.Label(card, text=title, style="Section.TLabel").pack(anchor=tk.W, pady=(0, 10))
        return card

    def _field(self, grid, label, row, col, widget=ttk.Entry, span=1, **kw):
        ttk.Label(grid, text=label, style="Field.TLabel").grid(
            row=row, column=col, columnspan=span, sticky="w", padx=(0, 12))
        w = widget(grid, font=(FONT, 10), width=10, **kw)
        w.grid(row=row + 1, column=col, columnspan=span, sticky="ew", padx=(0, 12), pady=(3, 10))
        grid.columnconfigure(col, weight=1)
        return w

    def _table(self, parent, columns, **kw):
        """columns: list of (key, heading, width, anchor)."""
        frame = ttk.Frame(parent)
        frame.pack(fill=tk.BOTH, expand=True)
        tree = ttk.Treeview(frame, columns=[c[0] for c in columns], show="headings",
                            selectmode="browse", **kw)
        for key, heading, width, anchor in columns:
            tree.heading(key, text=heading, anchor=anchor)
            tree.column(key, width=width, minwidth=50, anchor=anchor)
        tree.tag_configure("stripe", background=STRIPE)
        bar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=bar.set)
        bar.pack(side=tk.RIGHT, fill=tk.Y)
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        return tree

    def _stripe(self, tree):
        for row in tree.get_children()[1::2]:
            tree.item(row, tags=("stripe",))

    # ------------------------------------------------------------------
    # TAB 1: CUSTOMERS (Add, Search, Update, Delete)
    # ------------------------------------------------------------------
    def _build_customers_tab(self):
        card = self._card(self.tab_customers, "Customer details")
        g = ttk.Frame(card)
        g.pack(fill=tk.X)
        self.entry_name = self._field(g, "Name", 0, 0)
        self.entry_phone = self._field(g, "Phone", 0, 1)
        self.entry_address = self._field(g, "Address", 2, 0, span=2)
        bar = ttk.Frame(card)
        bar.pack(fill=tk.X)
        for text, cmd, style in (("Add customer", self.add_customer, "Accent.TButton"),
                                 ("Save changes", self.update_customer, "TButton"),
                                 ("Clear form", self.clear_customer_form, "TButton")):
            ttk.Button(bar, text=text, command=cmd, style=style).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(bar, text="Delete customer", command=self.delete_customer,
                   style="Danger.TButton").pack(side=tk.RIGHT)

        card = self._card(self.tab_customers, expand=True, pady=0)
        search = ttk.Frame(card)
        search.pack(fill=tk.X, pady=(0, 12))
        ttk.Label(search, text="Search by ID, name or phone", style="Field.TLabel").pack(side=tk.LEFT, padx=(0, 10))
        self.entry_search = ttk.Entry(search, font=(FONT, 10))
        self.entry_search.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))
        self.entry_search.bind("<Return>", lambda e: self.load_customers(self.entry_search.get()))
        ttk.Button(search, text="Search", command=lambda: self.load_customers(self.entry_search.get())).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(search, text="Show all", command=self._reset_customer_search).pack(side=tk.LEFT)

        self.tree_customers = self._table(card, [
            ("id", "ID", 60, "center"), ("name", "Name", 200, "w"),
            ("phone", "Phone", 150, "w"), ("address", "Address", 320, "w")], height=5)
        self.tree_customers.bind("<<TreeviewSelect>>", self.on_customer_select)

    def _reset_customer_search(self):
        self.entry_search.delete(0, tk.END)
        self.load_customers()

    def load_customers(self, keyword=""):
        for row in self.tree_customers.get_children():
            self.tree_customers.delete(row)

        keyword = keyword.strip()
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            if not keyword:
                cursor.execute("SELECT customer_id, name, phone, address FROM customers ORDER BY customer_id")
            elif keyword.isdigit():
                cursor.execute(
                    "SELECT customer_id, name, phone, address FROM customers WHERE customer_id = ? OR phone LIKE ?",
                    (int(keyword), f"%{keyword}%"),
                )
            else:
                cursor.execute(
                    "SELECT customer_id, name, phone, address FROM customers WHERE name LIKE ? OR phone LIKE ?",
                    (f"%{keyword}%", f"%{keyword}%"),
                )
            for r in cursor.fetchall():
                self.tree_customers.insert("", tk.END, values=r)
        self._stripe(self.tree_customers)

    def on_customer_select(self, event):
        selected = self.tree_customers.selection()
        if not selected:
            return
        values = self.tree_customers.item(selected[0], "values")
        self.selected_customer_id = values[0]

        self.entry_name.delete(0, tk.END)
        self.entry_name.insert(0, values[1])
        self.entry_phone.delete(0, tk.END)
        self.entry_phone.insert(0, values[2])
        self.entry_address.delete(0, tk.END)
        self.entry_address.insert(0, values[3])

    def clear_customer_form(self):
        self.selected_customer_id = None
        self.entry_name.delete(0, tk.END)
        self.entry_phone.delete(0, tk.END)
        self.entry_address.delete(0, tk.END)
        self.tree_customers.selection_remove(self.tree_customers.selection())

    def add_customer(self):
        name = self.entry_name.get().strip()
        phone = self.entry_phone.get().strip()
        address = self.entry_address.get().strip()

        if not name or not phone or not address:
            messagebox.showwarning("Missing Info", "Please fill in Name, Phone, and Address.")
            return

        try:
            with self.db.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO customers (name, address, phone) VALUES (?, ?, ?)",
                    (name, address, phone),
                )
                conn.commit()
            messagebox.showinfo("Success", f"Customer '{name}' added successfully!")
            self.clear_customer_form()
            self.load_customers()
        except sqlite3.IntegrityError:
            messagebox.showerror("Duplicate Phone", "A customer with that phone number already exists.")

    def update_customer(self):
        if not self.selected_customer_id:
            messagebox.showwarning("No Selection", "Please select a customer from the table to update.")
            return

        name = self.entry_name.get().strip()
        phone = self.entry_phone.get().strip()
        address = self.entry_address.get().strip()

        if not name or not phone or not address:
            messagebox.showwarning("Missing Info", "Name, Phone, and Address cannot be empty.")
            return

        try:
            with self.db.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "UPDATE customers SET name = ?, address = ?, phone = ? WHERE customer_id = ?",
                    (name, address, phone, int(self.selected_customer_id)),
                )
                conn.commit()
            messagebox.showinfo("Updated", "Customer details updated successfully!")
            self.clear_customer_form()
            self.load_customers()
        except sqlite3.IntegrityError:
            messagebox.showerror("Duplicate Phone", "That phone number is already used by another customer.")

    def delete_customer(self):
        if not self.selected_customer_id:
            messagebox.showwarning("No Selection", "Please select a customer from the table to delete.")
            return

        name = self.entry_name.get().strip()
        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Are you sure you want to delete '{name}' (ID: {self.selected_customer_id})?\n\nAll of their purchase records will also be permanently deleted.",
        )
        if not confirm:
            return

        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM customers WHERE customer_id = ?", (int(self.selected_customer_id),))
            conn.commit()

        messagebox.showinfo("Deleted", f"Customer '{name}' has been removed.")
        self.clear_customer_form()
        self.load_customers()

    # ------------------------------------------------------------------
    # TAB 2: PURCHASES & HISTORY
    # ------------------------------------------------------------------
    def _build_purchases_tab(self):
        card = self._card(self.tab_purchases, "Record a purchase")
        g = ttk.Frame(card)
        g.pack(fill=tk.X)
        self.combo_customer = self._field(g, "Customer", 0, 0, ttk.Combobox, span=3, state="readonly")
        self.combo_customer.bind("<<ComboboxSelected>>", lambda e: self.load_customer_purchases())
        self.entry_date = self._field(g, "Date (YYYY-MM-DD)", 0, 3)
        self.entry_date.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.entry_item = self._field(g, "Item", 2, 0, span=2)
        self.entry_qty = self._field(g, "Quantity", 2, 2)
        self.entry_price = self._field(g, "Unit price", 2, 3)
        ttk.Button(card, text="Record purchase", style="Accent.TButton",
                   command=self.record_purchase).pack(anchor=tk.W)

        card = self._card(self.tab_purchases, "Purchase history", expand=True, pady=0)
        self.lbl_lifetime_spend = ttk.Label(
            card, text="Select a customer to view their purchase history.", style="Stat.TLabel")
        self.lbl_lifetime_spend.pack(anchor=tk.W, pady=(0, 10))
        self.tree_purchases = self._table(card, [
            ("date", "Date", 120, "w"), ("item", "Item", 300, "w"), ("qty", "Quantity", 90, "center"),
            ("price", "Unit price", 110, "e"), ("total", "Line total", 110, "e")], height=5)
        self._refresh_customer_dropdown()

    def _refresh_customer_dropdown(self):
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT customer_id, name, phone FROM customers ORDER BY name")
            customers = cursor.fetchall()

        self.customer_map = {f"{cid} - {name} ({phone})": cid for cid, name, phone in customers}
        self.combo_customer["values"] = list(self.customer_map.keys())

    def record_purchase(self):
        selected_label = self.combo_customer.get()
        if not selected_label or selected_label not in self.customer_map:
            messagebox.showwarning("No Customer", "Please select a customer from the dropdown.")
            return

        cid = self.customer_map[selected_label]
        item = self.entry_item.get().strip()
        qty_str = self.entry_qty.get().strip()
        price_str = self.entry_price.get().strip()
        date_str = self.entry_date.get().strip()

        if not item or not qty_str or not price_str:
            messagebox.showwarning("Missing Info", "Please fill in Item, Quantity, and Unit Price.")
            return

        try:
            qty = int(qty_str)
            price = float(price_str)
            if qty <= 0 or price < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid Input", "Quantity must be a positive whole number and Price a valid number.")
            return

        try:
            datetime.strptime(date_str, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Invalid Date", "Please use the format YYYY-MM-DD.")
            return

        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO purchases (customer_id, item_name, quantity, unit_price, purchase_date)
                VALUES (?, ?, ?, ?, ?)
                """,
                (cid, item, qty, price, date_str),
            )
            conn.commit()

        messagebox.showinfo("Saved", f"Purchase recorded! Total bill: {qty * price:.2f}")
        self.entry_item.delete(0, tk.END)
        self.entry_qty.delete(0, tk.END)
        self.entry_price.delete(0, tk.END)
        self.load_customer_purchases()

    def load_customer_purchases(self):
        for row in self.tree_purchases.get_children():
            self.tree_purchases.delete(row)

        selected_label = self.combo_customer.get()
        if not selected_label or selected_label not in self.customer_map:
            return

        cid = self.customer_map[selected_label]
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT purchase_date, item_name, quantity, unit_price
                FROM purchases
                WHERE customer_id = ?
                ORDER BY purchase_date DESC, purchase_id DESC
                """,
                (cid,),
            )
            rows = cursor.fetchall()

        total_spent = 0.0
        for p_date, item, qty, price in rows:
            line_total = qty * price
            total_spent += line_total
            self.tree_purchases.insert(
                "", tk.END, values=(p_date, item, qty, f"{price:.2f}", f"{line_total:.2f}")
            )

        self._stripe(self.tree_purchases)
        self.lbl_lifetime_spend.config(
            text=f"Orders: {len(rows)}   |   Lifetime Spend: {total_spent:,.2f}"
        )

    # ------------------------------------------------------------------
    # TAB 3: SALES REPORT & CSV EXPORT
    # ------------------------------------------------------------------
    def _build_reports_tab(self):
        row = ttk.Frame(self.tab_reports, style="Page.TFrame")
        row.pack(fill=tk.X)
        stats = []
        for title, gap in (("Total revenue", (0, 14)), ("Purchases recorded", 0)):
            card = self._card(row, side=tk.LEFT, expand=True, padx=gap)
            ttk.Label(card, text=title, style="Field.TLabel").pack(anchor=tk.W)
            stats.append(ttk.Label(card, text="0", style="Big.TLabel"))
            stats[-1].pack(anchor=tk.W)
        self.lbl_total_revenue, self.lbl_total_orders = stats

        card = self._card(self.tab_reports, "Top 5 customers by lifetime spend", expand=True)
        self.tree_top = self._table(card, [
            ("id", "Customer ID", 110, "center"), ("name", "Name", 280, "w"),
            ("orders", "Orders", 100, "center"), ("spent", "Total spent", 150, "e")], height=5)

        bar = ttk.Frame(self.tab_reports, style="Page.TFrame")
        bar.pack(fill=tk.X)
        ttk.Button(bar, text="Export customers CSV", style="Accent.TButton",
                   command=self.export_customers_csv).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(bar, text="Export sales CSV", style="Accent.TButton",
                   command=self.export_sales_csv).pack(side=tk.LEFT)
        ttk.Button(bar, text="Refresh", command=self.load_sales_report).pack(side=tk.RIGHT)

    def load_sales_report(self):
        for row in self.tree_top.get_children():
            self.tree_top.delete(row)

        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*), COALESCE(SUM(quantity * unit_price), 0) FROM purchases")
            total_orders, total_revenue = cursor.fetchone()

            self.lbl_total_orders.config(text=f"{total_orders:,}")
            self.lbl_total_revenue.config(text=f"{total_revenue:,.2f}")

            cursor.execute("""
                SELECT c.customer_id, c.name, COUNT(p.purchase_id) AS orders, SUM(p.quantity * p.unit_price) AS spent
                FROM customers c
                JOIN purchases p ON c.customer_id = p.customer_id
                GROUP BY c.customer_id
                ORDER BY spent DESC
                LIMIT 5
            """)
            for cid, name, orders, spent in cursor.fetchall():
                self.tree_top.insert("", tk.END, values=(cid, name, orders, f"{spent:,.2f}"))
        self._stripe(self.tree_top)

    def export_customers_csv(self):
        filepath = filedialog.asksaveasfilename(
            defaultextension=".csv",
            initialfile="customers_export.csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
        )
        if not filepath:
            return

        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT customer_id, name, phone, address FROM customers ORDER BY customer_id")
            rows = cursor.fetchall()

        with open(filepath, mode="w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(["Customer ID", "Name", "Phone", "Address"])
            writer.writerows(rows)

        messagebox.showinfo("Export Complete", f"Exported {len(rows)} customers to:\n{filepath}")

    def export_sales_csv(self):
        filepath = filedialog.asksaveasfilename(
            defaultextension=".csv",
            initialfile="sales_history_export.csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
        )
        if not filepath:
            return

        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT
                    p.purchase_id,
                    p.purchase_date,
                    c.customer_id,
                    c.name,
                    c.phone,
                    p.item_name,
                    p.quantity,
                    p.unit_price,
                    ROUND(p.quantity * p.unit_price, 2) AS line_total
                FROM purchases p
                JOIN customers c ON p.customer_id = c.customer_id
                ORDER BY p.purchase_date DESC, p.purchase_id DESC
            """)
            rows = cursor.fetchall()

        with open(filepath, mode="w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow([
                "Purchase ID", "Date", "Customer ID", "Customer Name",
                "Phone", "Item Bought", "Quantity", "Unit Price", "Line Total"
            ])
            writer.writerows(rows)

        messagebox.showinfo("Export Complete", f"Exported {len(rows)} sales records to:\n{filepath}")


if __name__ == "__main__":
    app = CMSApp()
    app.mainloop()