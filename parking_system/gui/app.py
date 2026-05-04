# gui/app.py

import tkinter as tk
from tkinter import messagebox

from parking_system.core.services import ParkingService, PricingService
from parking_system.data.repository import SlotRepository, TransactionRepository
from parking_system.config import RATE_PER_HOUR, GRACE_MINUTES

class ParkEaseApp:
    def __init__(self, root):
        self.root = root
        self.root.title("ParkEase")

        self.ps = ParkingService(
            slot_repo=SlotRepository(),
            txn_repo=TransactionRepository(),
            pricing=PricingService(RATE_PER_HOUR, GRACE_MINUTES)
        )

        # --- Inputs ---
        tk.Label(root, text="Vehicle No").grid(row=0, column=0)
        self.vehicle_entry = tk.Entry(root)
        self.vehicle_entry.grid(row=0, column=1)

        tk.Label(root, text="Phone").grid(row=1, column=0)
        self.phone_entry = tk.Entry(root)
        self.phone_entry.grid(row=1, column=1)

        # --- Buttons ---
        tk.Button(root, text="Assign Slot", command=self.assign).grid(row=2, column=0)
        tk.Button(root, text="Find Vehicle", command=self.find).grid(row=2, column=1)
        tk.Button(root, text="Exit Vehicle", command=self.exit).grid(row=3, column=0)
        tk.Button(root, text="Summary", command=self.summary).grid(row=3, column=1)

    def assign(self):
        v = self.vehicle_entry.get()
        p = self.phone_entry.get()
        result = self.ps.assign_slot(v, p)
        messagebox.showinfo("Result", str(result))

    def find(self):
        q = self.vehicle_entry.get()
        result = self.ps.find_vehicle(q)
        messagebox.showinfo("Result", str(result))

    def exit(self):
        v = self.vehicle_entry.get()
        result = self.ps.exit_vehicle(v)
        messagebox.showinfo("Result", str(result))

    def summary(self):
        result = self.ps.get_slot_summary()
        messagebox.showinfo("Summary", str(result))


if __name__ == "__main__":
    root = tk.Tk()
    app = ParkEaseApp(root)
    root.mainloop()