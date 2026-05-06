"""
parking_system/main.py - CLI Entry Point

Command-line interface for parking management operations.
Provides interactive menu for vehicle assignment, search, exit, and reporting.

Usage:
    python -m parking_system.main

Features:
    1. Assign slot to a vehicle
    2. Find a parked vehicle
    3. Exit a vehicle and calculate fee
    4. View slot summary
    0. Exit the application
"""

from parking_system.core.services import ParkingService, PricingService
from parking_system.data.repository import SlotRepository, TransactionRepository
from parking_system.config import RATE_PER_HOUR, GRACE_MINUTES


def main():
    """
    Initialize ParkingService with CSV repositories and start interactive CLI.
    
    Displays menu and processes user commands until exit (0) is selected.
    All operations are performed through ParkingService which handles
    validation, persistence, and transaction tracking.
    """
    ps = ParkingService(SlotRepository(), TransactionRepository(),
                        PricingService(RATE_PER_HOUR, GRACE_MINUTES))

    while True:
        print("\n1.Assign 2.Find 3.Exit 4.Summary 0.Exit")
        c = input("> ")

        if c == "1":
            # Assign a new vehicle to an available slot
            vehicle_no = input("Vehicle Number: ")
            phone = input("Phone: ")
            result = ps.assign_slot(vehicle_no, phone)
            print(result)
        elif c == "2":
            # Find an active parking record by vehicle number or phone
            query = input("Search by vehicle or phone: ")
            result = ps.find_vehicle(query)
            print(result)
        elif c == "3":
            # Exit a vehicle and calculate parking fee
            vehicle_no = input("Vehicle Number: ")
            result = ps.exit_vehicle(vehicle_no)
            print(result)
        elif c == "4":
            # Display current slot occupancy summary
            result = ps.get_slot_summary()
            print(result)
        elif c == "0":
            # Exit application
            break


if __name__ == "__main__":
    main()