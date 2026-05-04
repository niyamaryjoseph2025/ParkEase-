# parking_system/main.py

from parking_system.core.services import ParkingService, PricingService
from parking_system.data.repository import SlotRepository, TransactionRepository
from parking_system.config import RATE_PER_HOUR, GRACE_MINUTES


def main():
    ps = ParkingService(SlotRepository(), TransactionRepository(),
                        PricingService(RATE_PER_HOUR, GRACE_MINUTES))

    while True:
        print("\n1.Assign 2.Find 3.Exit 4.Summary 0.Exit")
        c = input("> ")

        if c == "1":
            print(ps.assign_slot(input("V:"), input("P:")))
        elif c == "2":
            print(ps.find_vehicle(input("Search:")))
        elif c == "3":
            print(ps.exit_vehicle(input("V:")))
        elif c == "4":
            print(ps.get_slot_summary())
        elif c == "0":
            break


if __name__ == "__main__":
    main()