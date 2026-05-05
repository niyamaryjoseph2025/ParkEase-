"""
parking_system/gui/app.py - Graphical User Interface

Provides Tkinter-based graphical interfaces for parking management:
    - LoginWindow: Authentication with role-based access (admin/user)
    - UserApp: Standard user interface for parking operations
    - AdminApp: Administrator panel for slot management

Credentials (hardcoded for Phase 1):
    User:  username='user', password='1234'
    Admin: username='admin', password='1234'

Features:
    User:
        - Assign parking slot
        - Find parked vehicle
        - Exit vehicle and process fee
        - View slot summary and reports
        - Display revenue and traffic charts
        - View currently active parked vehicles
    
    Admin:
        - Add new parking slots
        - Remove parking slots
        - Prevent deletion of occupied slots
"""

import tkinter as tk
from tkinter import messagebox

from parking_system.core.services import ParkingService, PricingService
from parking_system.data.repository import SlotRepository, TransactionRepository
from parking_system.config import RATE_PER_HOUR, GRACE_MINUTES
from parking_system.utils.messaging import MessagingService
from parking_system.reports import usage_summary, plot_revenue_by_slot, plot_hourly_traffic, plot_duration_distribution, plot_fee_distribution


# ---- LOGIN WINDOW ----

class LoginWindow:
    """
    Authentication window for role-based access control.
    
    Validates credentials and routes to appropriate application:
    - admin/1234 -> AdminApp
    - user/1234 -> UserApp
    - Invalid credentials -> Error message
    
    Attributes:
        root: Tkinter root window
        u: Username entry widget
        p: Password entry widget
    """

    def __init__(self, root):
        """
        Initialize login window with username and password fields.
        
        Args:
            root: Tkinter root window
        """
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
        """
        Authenticate user and launch appropriate application.
        
        Checks credentials and opens:
        - AdminApp for admin user
        - UserApp for regular user
        - Error dialog for invalid credentials
        """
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


# ---- USER APP ----

class UserApp:
    """
    Main user interface for parking operations.
    
    Provides GUI for:
    - Assigning vehicles to parking slots
    - Searching for parked vehicles
    - Exiting vehicles and paying fees
    - Viewing parking summary and reports
    - Displaying usage charts and analytics
    
    Attributes:
        root: Tkinter root window
        ps: ParkingService instance
        avail: Label widget showing available slots
        v: Entry widget for vehicle number
        p: Entry widget for phone number
    """

    def __init__(self, root):
        """
        Initialize user application window and parking service.
        
        Args:
            root: Tkinter root window
        """
        self.root = root
        self.root.title("ParkEase")

        container = tk.Frame(root, padx=20, pady=20)
        container.pack()

        # Initialize parking service with CSV repositories
        self.ps = ParkingService(
            slot_repo=SlotRepository(),
            txn_repo=TransactionRepository(),
            pricing=PricingService(RATE_PER_HOUR, GRACE_MINUTES)
        )

        tk.Label(container, text="🚗 ParkEase", font=("Arial", 16)).grid(row=0, column=0, columnspan=2)

        # Display available slots count
        self.avail = tk.Label(container, fg="green")
        self.avail.grid(row=1, column=0, columnspan=2)
        self.update_available()

        # Vehicle number input
        tk.Label(container, text="Vehicle").grid(row=2, column=0)
        self.v = tk.Entry(container)
        self.v.grid(row=2, column=1)

        # Phone number input
        tk.Label(container, text="Phone").grid(row=3, column=0)
        self.p = tk.Entry(container)
        self.p.grid(row=3, column=1)

        # Action buttons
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
        """Close the application window."""
        self.root.destroy()

    def assign(self):
        """
        Assign a vehicle to an available parking slot.
        
        Validates input and displays confirmation or error message.
        Refreshes available slot count on success.
        """
        r = self.ps.assign_slot(self.v.get(), self.p.get())

        msg = (
            MessagingService.format_assign(r)
            if r.get("status") == "assigned"
            else MessagingService.format_error(r)
        )
        messagebox.showinfo("Result", msg)
        self.refresh()

    def find(self):
        """
        Search for a parked vehicle by vehicle number or phone.
        
        Displays vehicle location, entry time, and estimated fee.
        """
        r = self.ps.find_vehicle(self.v.get())

        msg = (
            MessagingService.format_find(r)
            if r.get("status") == "found"
            else MessagingService.format_error(r)
        )
        messagebox.showinfo("Result", msg)

    def exit(self):
        """
        Exit a vehicle from parking and calculate fee.
        
        Updates transaction with exit time and fee amount.
        Frees the parking slot for new vehicles.
        Refreshes available slot count on success.
        """
        r = self.ps.exit_vehicle(self.v.get())
        msg = (
            MessagingService.format_exit(r)
            if r.get("status") == "exited"
            else MessagingService.format_error(r)
        )
        messagebox.showinfo("Result", msg)
        self.refresh()

    def summary(self):
        """
        Display parking lot occupancy summary.
        
        Shows total slots, active slots, occupied slots, and available slots.
        """
        r = self.ps.get_slot_summary()

        msg = (
            f"Total Slots : {r.get('total')}\n"
            f"Active Slots: {r.get('active')}\n"
            f"Occupied    : {r.get('occupied')}\n"
            f"Available   : {r.get('available')}"
        )
        messagebox.showinfo("Summary", msg)

    def reports(self):
        """
        Display usage statistics and analytics.
        
        Shows total sessions, total revenue, average fee, maximum fee,
        and busiest parking slot.
        """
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
        """
        Display revenue chart by parking slot.
        
        Shows bar chart of total revenue generated by each slot.
        """
        txns = TransactionRepository().all()

        if not txns:
            messagebox.showinfo("Charts", "No data available")
            return
        plot_revenue_by_slot(txns)
        plot_hourly_traffic(txns)
        plot_duration_distribution(txns)
        plot_fee_distribution(txns)

    def active(self):
        """
        Display list of currently parked vehicles.
        
        Shows vehicle number and assigned slot for each active vehicle.
        """
        txns = TransactionRepository().all_active()
        msg = "\n".join([f"{t.vehicle_no} → {t.slot_id}" for t in txns]) or "None"
        messagebox.showinfo("Active", msg)

    def clear(self):
        """Clear input fields (vehicle number and phone)."""
        self.v.delete(0, tk.END)
        self.p.delete(0, tk.END)

    def update_available(self):
        """
        Update available slots display.
        
        Queries parking service for current available slot count.
        """
        s = self.ps.get_slot_summary()
        self.avail.config(text=f"Available: {s.get('available')}")

    def refresh(self):
        """
        Refresh display and clear input fields.
        
        Updates available slot count and clears input fields after operation.
        """
        self.update_available()
        self.clear()


# ---- ADMIN APP ----

class AdminApp:
    """
    Administrator interface for slot management.
    
    Allows admins to:
    - Add new parking slots
    - Remove parking slots
    - Prevent deletion of occupied slots (safety check)
    
    Attributes:
        root: Tkinter root window
        slot: Entry widget for slot ID
        repo: SlotRepository instance
    """

    def __init__(self, root):
        """
        Initialize admin application window.
        
        Args:
            root: Tkinter root window
        """
        self.root = root
        self.root.title("Admin Panel")

        self.repo = SlotRepository()

        tk.Label(root, text="Admin Panel", font=("Arial", 16)).pack(pady=10)

        # Slot ID input
        self.slot = tk.Entry(root)
        self.slot.pack()

        # Action buttons
        tk.Button(root, text="Add Slot", command=self.add).pack(pady=5)
        tk.Button(root, text="Remove Slot", command=self.remove).pack(pady=5)
        tk.Button(root, text="Close", command=self.close).pack(pady=10)

    def close(self):
        """Close the admin window."""
        self.root.destroy()

    def add(self):
        """
        Add a new parking slot.
        
        Validates slot ID and checks for duplicates.
        Displays success or error message.
        """
        s = self.slot.get()

        if self.repo.add_slot(s):
            messagebox.showinfo("OK", "Added")
        else:
            messagebox.showerror("Error", "Exists")

    def remove(self):
        """
        Remove a parking slot.
        
        Safety checks:
        - Prevents removal of occupied slots
        - Validates slot exists before removal
        
        Displays success or specific error message.
        """
        s = self.slot.get()

        r = self.repo.remove_slot(s)

        if r == True:
            messagebox.showinfo("OK", "Removed")
        elif r == "occupied":
            messagebox.showerror("Error", "Slot occupied")
        else:
            messagebox.showerror("Error", "Not found")


# ---- LAUNCH FUNCTIONS ----

def open_user():
    """
    Create and launch user application window.
    
    Initializes Tkinter root window and starts UserApp event loop.
    """
    root = tk.Tk()
    UserApp(root)
    root.mainloop()


def open_admin():
    """
    Create and launch admin application window.
    
    Initializes Tkinter root window and starts AdminApp event loop.
    """
    root = tk.Tk()
    AdminApp(root)
    root.mainloop()


if __name__ == "__main__":
    """Start ParkEase application with login screen."""
    root = tk.Tk()
    LoginWindow(root)
    root.mainloop()
