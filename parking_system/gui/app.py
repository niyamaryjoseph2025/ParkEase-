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

        # -----Available Slots Label----
        self.avail_label = tk.Label(container, text="", font=("Arial", 11, "bold"), fg="green")
        self.avail_label.grid(row=1, column=0, columnspan=2)
        self.update_available()


        # ---- Inputs ----
        tk.Label(container, text="Vehicle No", font=("Arial", 11)).grid(row=2, column=0, pady=8)
        self.vehicle_entry = tk.Entry(container, font=("Arial", 11), width=20)
        self.vehicle_entry.grid(row=2, column=1, pady=8)

        tk.Label(container, text="Phone", font=("Arial", 11)).grid(row=3, column=0, pady=8)
        self.phone_entry = tk.Entry(container, font=("Arial", 11), width=20)
        self.phone_entry.grid(row=3, column=1, pady=8)

        # ---- Buttons ----
        btn_font = ("Arial", 11)

        tk.Button(container, text="Assign Slot", width=18, font=btn_font, command=self.assign)\
            .grid(row=4, column=0, pady=6)

        tk.Button(container, text="Find Vehicle", width=18, font=btn_font, command=self.find)\
            .grid(row=4, column=1, pady=6)

        tk.Button(container, text="Exit Vehicle", width=18, font=btn_font, command=self.exit)\
            .grid(row=5, column=0, pady=6)

        tk.Button(container, text="Summary", width=18, font=btn_font, command=self.summary)\
            .grid(row=5, column=1, pady=6)

        tk.Button(container, text="Reports", width=18, font=btn_font, command=self.show_reports)\
            .grid(row=6, column=0, pady=6)

        tk.Button(container, text="Charts", width=18, font=btn_font, command=self.show_charts)\
            .grid(row=6, column=1, pady=6)
        
        tk.Button(container, text="Active Vehicles", width=18, font=btn_font,
                  command=self.show_active).grid(row=7, column=0, pady=6)
        tk.Button(container, text="Clear Fields", width=18, font=btn_font,
                  command=self.clear_fields).grid(row=7, column=1, pady=6)
        tk.Button(container, text="Close", width=18, font=btn_font, 
                  command=self.close_app).grid(row=8, column=0, columnspan=2, pady=10)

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
        self.update_available()

    def find(self):
        result = self.ps.find_vehicle(self.vehicle_entry.get())

        msg = (
            MessagingService.format_find(result)
            if result.get("status") == "found"
            else MessagingService.format_error(result)
        )

        messagebox.showinfo("Result", msg)
        self.update_available()

    def exit(self):
        result = self.ps.exit_vehicle(self.vehicle_entry.get())

        msg = (
            MessagingService.format_exit(result)
            if result.get("status") == "exited"
            else MessagingService.format_error(result)
        )

        messagebox.showinfo("Result", msg)
        self.update_available()

    def summary(self):
        result = self.ps.get_slot_summary()

        msg = (
            f"Total: {result.get('total')}\n"
            f"Occupied: {result.get('occupied')}\n"
            f"Available: {result.get('available')}"
        )

        messagebox.showinfo("Summary", msg)
        self.update_available()

    # ---------------- Reports ----------------

    def show_reports(self):
        txns = TransactionRepository().all()
        result = usage_summary(txns)

        if "message" in result:
            msg = result["message"]
        else:
            msg = (
                f"Sessions: {result['total_sessions']}\n"
                f"Revenue: ₹{result['total_revenue']}\n"
                f"Avg Fee: ₹{result['avg_fee']}\n"
                f"Max Fee: ₹{result['max_fee']}\n"
                f"Busiest Slot: {result['busiest_slot']}"
            )

        messagebox.showinfo("Report Summary", msg)
        self.update_available()

    def show_charts(self):
        txns = TransactionRepository().all()

        if not txns:
            messagebox.showinfo("No Data", "No transactions available to plot.")
            return
        plot_revenue_by_slot(txns)
        self.update_available()

    #---------------- Active Vehicles ----------------
    def show_active(self):
        txns = TransactionRepository().all_active()

        if not txns:
            messagebox.showinfo("Active Vehicles", "No vehicles currently parked.")
            return

        msg = "Currently Parked:\n\n"

        for t in txns:
            msg += f"{t.vehicle_no} → {t.slot_id} ({t.entry_time.strftime('%H:%M')})\n"

        messagebox.showinfo("Active Vehicles", msg)
        self.update_available()

    #---------------- Clear Inputs ----------------
    def clear_fields(self):
        self.vehicle_entry.delete(0, tk.END)
        self.phone_entry.delete(0, tk.END)
        self.vehicle_entry.focus()
        self.update_available()

    #---------------- Update Available Slots ----------------
    def update_available(self):
        summary = self.ps.get_slot_summary()
        self.avail_label.config(text=f"Available Slots: {summary.get('available')}")

    #---------------- Close App ----------------
    def close_app(self):
        self.root.destroy()


# ---------------- Run ----------------

if __name__ == "__main__":
    root = tk.Tk()
    app = ParkEaseApp(root)
    root.mainloop()