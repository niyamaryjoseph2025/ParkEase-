# parking_system/gui/app.py

import tkinter as tk
from tkinter import messagebox

from parking_system.core.services import ParkingService, PricingService
from parking_system.data.repository import SlotRepository, TransactionRepository
from parking_system.config import RATE_PER_HOUR, GRACE_MINUTES
from parking_system.utils.messaging import MessagingService
from parking_system.reports import usage_summary, plot_revenue_by_slot


# ---------------- LOGIN ----------------

class LoginWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Login")

        tk.Label(root, text="Login", font=("Arial", 16)).pack(pady=10)

        tk.Label(root, text="Username").pack()
        self.u = tk.Entry(root)
        self.u.pack()

        tk.Label(root, text="Password").pack()
        self.p = tk.Entry(root, show="*")
        self.p.pack()

        tk.Button(root, text="Login", command=self.login).pack(pady=10)
        

    def login(self):
        user = self.u.get()
        pwd = self.p.get()

        if user == "admin" and pwd == "1234":
            self.root.destroy()
            open_admin()

        elif user == "user" and pwd == "1234":
            self.root.destroy()
            open_user()

        else:
            messagebox.showerror("Error", "Invalid credentials")


# ---------------- USER APP ----------------

class UserApp:
    def __init__(self, root):
        self.root = root
        self.root.title("ParkEase")

        container = tk.Frame(root, padx=20, pady=20)
        container.pack()

        self.ps = ParkingService(
            slot_repo=SlotRepository(),
            txn_repo=TransactionRepository(),
            pricing=PricingService(RATE_PER_HOUR, GRACE_MINUTES)
        )

        tk.Label(container, text="🚗 ParkEase", font=("Arial", 16)).grid(row=0, column=0, columnspan=2)

        self.avail = tk.Label(container, fg="green")
        self.avail.grid(row=1, column=0, columnspan=2)
        self.update_available()

        tk.Label(container, text="Vehicle").grid(row=2, column=0)
        self.v = tk.Entry(container)
        self.v.grid(row=2, column=1)

        tk.Label(container, text="Phone").grid(row=3, column=0)
        self.p = tk.Entry(container)
        self.p.grid(row=3, column=1)

        tk.Button(container, text="Assign Slot", command=self.assign).grid(row=4, column=0)
        tk.Button(container, text="Find", command=self.find).grid(row=4, column=1)
        tk.Button(container, text="Unassign Slot", command=self.exit).grid(row=5, column=0)
        tk.Button(container, text="Summary", command=self.summary).grid(row=5, column=1)
        tk.Button(container, text="Reports", command=self.reports).grid(row=6, column=0)
        tk.Button(container, text="Charts", command=self.charts).grid(row=6, column=1)

        tk.Button(container, text="Active", command=self.active).grid(row=7, column=0)
        tk.Button(container, text="Clear", command=self.clear).grid(row=7, column=1)
        tk.Button(container, text="Close", command=self.close).grid(row=8, column=0, columnspan=2, pady=10)

    def close(self):
        self.root.destroy()

    def assign(self):
        r = self.ps.assign_slot(self.v.get(), self.p.get())

        msg = (
            MessagingService.format_assign(r)
            if r.get("status") == "assigned"
            else MessagingService.format_error(r)
        )
        messagebox.showinfo("Result", msg)
        self.refresh()

    def find(self):
        r = self.ps.find_vehicle(self.v.get())

        msg = (
            MessagingService.format_find(r)
            if r.get("status") == "found"
            else MessagingService.format_error(r)
            )
        messagebox.showinfo("Result", msg)

    def exit(self):
        r = self.ps.exit_vehicle(self.v.get())
        msg = (
             MessagingService.format_exit(r)
             if r.get("status") == "exited"
             else MessagingService.format_error(r)
             )
        messagebox.showinfo("Result", msg)
        self.refresh()

    def summary(self):
        r = self.ps.get_slot_summary()

        msg = (
        f"Total Slots : {r.get('total')}\n"
        f"Active Slots: {r.get('active')}\n"
        f"Occupied    : {r.get('occupied')}\n"
        f"Available   : {r.get('available')}"
        )
        messagebox.showinfo("Summary", msg)

    def reports(self):
        txns = TransactionRepository().all()
        r = usage_summary(txns)

        msg = (
            f"Sessions: {r.get('total_sessions')}\n"
            f"Revenue: ₹{r.get('total_revenue')}\n"
            f"Average Fee    : ₹{r.get('avg_fee')}\n"
            f"Max Fee        : ₹{r.get('max_fee')}\n"
            f"Busiest Slot: {r.get('busiest_slot')}"
        )

        messagebox.showinfo("Reports", msg)

    def charts(self):
        plot_revenue_by_slot(TransactionRepository().all())

    def active(self):
        txns = TransactionRepository().all_active()
        msg = "\n".join([f"{t.vehicle_no} → {t.slot_id}" for t in txns]) or "None"
        messagebox.showinfo("Active", msg)

    def clear(self):
        self.v.delete(0, tk.END)
        self.p.delete(0, tk.END)

    def update_available(self):
        s = self.ps.get_slot_summary()
        self.avail.config(text=f"Available: {s.get('available')}")

    def refresh(self):
        self.update_available()
        self.clear()


# ---------------- ADMIN APP ----------------

class AdminApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Admin Panel")

        self.repo = SlotRepository()

        tk.Label(root, text="Admin Panel", font=("Arial", 16)).pack(pady=10)

        self.slot = tk.Entry(root)
        self.slot.pack()

        tk.Button(root, text="Add Slot", command=self.add).pack(pady=5)
        tk.Button(root, text="Remove Slot", command=self.remove).pack(pady=5)
        tk.Button(root, text="Close", command=self.close).pack(pady=10)

    def close(self):
        self.root.destroy()

    def add(self):
        s = self.slot.get()

        if self.repo.add_slot(s):
            messagebox.showinfo("OK", "Added")
        else:
            messagebox.showerror("Error", "Exists")

    def remove(self):
        s = self.slot.get()

        r = self.repo.remove_slot(s)

        if r == True:
            messagebox.showinfo("OK", "Removed")
        elif r == "occupied":
            messagebox.showerror("Error", "Slot occupied")
        else:
            messagebox.showerror("Error", "Not found")


# ---------------- LAUNCH ----------------

def open_user():
    root = tk.Tk()
    UserApp(root)
    root.mainloop()


def open_admin():
    root = tk.Tk()
    AdminApp(root)
    root.mainloop()


if __name__ == "__main__":
    root = tk.Tk()
    LoginWindow(root)
    root.mainloop()