# parking_system/main.py

from parking_system.core.services import ParkingService, PricingService
from parking_system.data.repository import SlotRepository, TransactionRepository
from parking_system.config import RATE_PER_HOUR, GRACE_MINUTES
from parking_system.reports import (
    usage_summary,
    plot_revenue_by_slot,
    plot_hourly_traffic,
    plot_duration_distribution,
    plot_fee_distribution,
)


def main():
    ps = ParkingService(
        slot_repo=SlotRepository(),
        txn_repo=TransactionRepository(),
        pricing=PricingService(RATE_PER_HOUR, GRACE_MINUTES)
    )

    while True:
        print("\n--- ParkEase CLI ---")
        print("1. Assign Slot")
        print("2. Find Vehicle")
        print("3. Exit Vehicle")
        print("4. Slot Summary")
        print("5. Reports")
        print("0. Exit")

        choice = input("Enter choice: ").strip()

        if choice == "1":
            v = input("Vehicle No: ")
            p = input("Phone: ")
            print(ps.assign_slot(v, p))

        elif choice == "2":
            q = input("Search (vehicle/phone): ")
            print(ps.find_vehicle(q))

        elif choice == "3":
            v = input("Vehicle No: ")
            print(ps.exit_vehicle(v))

        elif choice == "4":
            print(ps.get_slot_summary())

        elif choice == "5":
            txns = TransactionRepository().all()

            print("\n--- Reports ---")
            print("1. Summary")
            print("2. Revenue by Slot")
            print("3. Hourly Traffic")
            print("4. Duration Distribution")
            print("5. Fee Distribution")

            sub = input("Choose: ").strip()

            if sub == "1":
                print(usage_summary(txns))

            elif sub == "2":
                plot_revenue_by_slot(txns)

            elif sub == "3":
                plot_hourly_traffic(txns)

            elif sub == "4":
                plot_duration_distribution(txns)

            elif sub == "5":
                plot_fee_distribution(txns)

            else:
                print("Invalid report option")

        elif choice == "0":
            print("Exiting...")
            break

        else:
            print("Invalid choice")


if __name__ == "__main__":
    main()