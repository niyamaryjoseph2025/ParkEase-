import tkinter as tk
from tkinter import messagebox

from parking_system.core.services import ParkingService, PricingService
from parking_system.data.repository import SlotRepository, TransactionRepository
from parking_system.config import RATE_PER_HOUR, GRACE_MINUTES
from parking_system.utils.messaging import MessagingService
from parking_system.reports import usage_summary, plot_revenue_by_slot


class ParkEaseApp:
    def __init__(self, root):
        self.root = root
        self.root.title("ParkEase")

        # ---- Window Size & Center ----
        window_width = 400
        window_height = 350

        screen_width = root.winfo_screenwidth()
        screen_height = root.winfo_screenheight()

        x = int((screen_width / 2) - (window_width / 2))
        y = int((screen_height / 2) - (window_height / 2))

        root.geometry(f"{window_width}x{window_height}+{x}+{y}")

        # ---- Main Container ----
        container = tk.Frame(root, padx=20, pady=20)
        container.pack(expand=True)

        self.ps = ParkingService(
            slot_repo=SlotRepository(),
            txn_repo=TransactionRepository(),
            pricing=PricingService(RATE_PER_HOUR, GRACE_MINUTES)
        )

        # ---- Title ----
        tk.Label(
            container,
            text="🚗 ParkEase",
            font=("Arial", 18, "bold")
        ).grid(row=0, column=0, columnspan=2, pady=15)

        # ---- Inputs ----
        tk.Label(container, text="Vehicle No", font=("Arial", 11)).grid(row=1, column=0, pady=8)
        self.vehicle_entry = tk.Entry(container, font=("Arial", 11), width=20)
        self.vehicle_entry.grid(row=1, column=1, pady=8)

        tk.Label(container, text="Phone", font=("Arial", 11)).grid(row=2, column=0, pady=8)
        self.phone_entry = tk.Entry(container, font=("Arial", 11), width=20)
        self.phone_entry.grid(row=2, column=1, pady=8)

        # ---- Buttons ----
        btn_font = ("Arial", 11)

        tk.Button(container, text="Assign Slot", width=18, font=btn_font, command=self.assign)\
            .grid(row=3, column=0, pady=6)

        tk.Button(container, text="Find Vehicle", width=18, font=btn_font, command=self.find)\
            .grid(row=3, column=1, pady=6)

        tk.Button(container, text="Exit Vehicle", width=18, font=btn_font, command=self.exit)\
            .grid(row=4, column=0, pady=6)

        tk.Button(container, text="Summary", width=18, font=btn_font, command=self.summary)\
            .grid(row=4, column=1, pady=6)

        tk.Button(container, text="Reports", width=18, font=btn_font, command=self.show_reports)\
            .grid(row=5, column=0, pady=6)

        tk.Button(container, text="Charts", width=18, font=btn_font, command=self.show_charts)\
            .grid(row=5, column=1, pady=6)
        tk.Button(container, text="Close", width=18, font=btn_font, command=self.close_app).grid(row=6, column=0, columnspan=2, pady=10)

    # ---------------- Actions ----------------

    def assign(self):
        result = self.ps.assign_slot(
            self.vehicle_entry.get(),
            self.phone_entry.get()
        )

        msg = (
            MessagingService.format_assign(result)
            if result.get("status") == "assigned"
            else MessagingService.format_error(result)
        )

        messagebox.showinfo("Result", msg)

    def find(self):
        result = self.ps.find_vehicle(self.vehicle_entry.get())

        msg = (
            MessagingService.format_find(result)
            if result.get("status") == "found"
            else MessagingService.format_error(result)
        )

        messagebox.showinfo("Result", msg)

    def exit(self):
        result = self.ps.exit_vehicle(self.vehicle_entry.get())

        msg = (
            MessagingService.format_exit(result)
            if result.get("status") == "exited"
            else MessagingService.format_error(result)
        )

        messagebox.showinfo("Result", msg)

    def summary(self):
        result = self.ps.get_slot_summary()

        msg = (
            f"Total: {result.get('total')}\n"
            f"Occupied: {result.get('occupied')}\n"
            f"Available: {result.get('available')}"
        )

        messagebox.showinfo("Summary", msg)

    # ---------------- Reports ----------------

    def show_reports(self):
        txns = TransactionRepository().all()
        result = usage_summary(txns)

        messagebox.showinfo("Report Summary", str(result))

    def show_charts(self):
        txns = TransactionRepository().all()

        if not txns:
            messagebox.showinfo("No Data", "No transactions available to plot.")
            return
        plot_revenue_by_slot(txns)

    #---------------- Close App ----------------
    def close_app(self):
        self.root.destroy()


# ---------------- Run ----------------

if __name__ == "__main__":
    root = tk.Tk()
    app = ParkEaseApp(root)
    root.mainloop()