<div align="center">

# 🚗 ParkEase

**Smart Parking Slot Management System**

A modular, testable parking system built with clean layered architecture.
Core logic is fully decoupled from UI — test via CLI first, plug in Tkinter at the end.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-2.x-150458?style=flat-square&logo=pandas&logoColor=white)
![Tkinter](https://img.shields.io/badge/GUI-Tkinter-FF6F00?style=flat-square)
![Status](https://img.shields.io/badge/Status-In%20Development-22c55e?style=flat-square)
![License](https://img.shields.io/badge/License-Academic-8b5cf6?style=flat-square)

</div>

---

## 📌 Overview

ParkEase uses a **layered MVC-inspired architecture** where every component has a single, clearly defined responsibility. The GUI is the last thing built — not the first.

```
User Input → Tkinter (thin wrapper)
                  ↓
           ParkingService
           PricingService
           ValidationService
                  ↓
         SlotRepository
         TransactionRepository
                  ↓
           slots.csv / transactions.csv
```

---

## 🧩 Architecture

| Layer | Responsibility | Components |
|---|---|---|
| **Domain** | Core entities — no I/O, no UI | `Slot`, `Transaction`, `VehicleRecord` |
| **Service** | All business logic | `ParkingService`, `PricingService`, `ValidationService` |
| **Data** | CSV persistence via pandas | `SlotRepository`, `TransactionRepository` |
| **Utils** | Helpers & logging | `TimeUtils`, `MessagingService` |

---

## 📁 Project Structure

```
parking_system/
│
├── core/
│   ├── models.py          # Slot, Transaction, VehicleRecord
│   ├── services.py        # ParkingService, PricingService
│   └── validators.py      # ValidationService
│
├── data/
│   ├── slots.csv
│   ├── transactions.csv
│   └── repository.py      # SlotRepository, TransactionRepository
│
├── utils/
│   ├── time_utils.py      # TimeUtils
│   └── messaging.py       # MessagingService
│
├── gui/
│   └── app.py             # Tkinter UI (Phase 9 only)
│
├── config.py
└── main.py
```

---

## 👥 Team

| Role | Owner | Scope |
|---|---|---|
| **Team Lead** | You | Architecture, domain models, `ParkingService`, API contracts, integration, code reviews |
| **Developer 1** | — | `SlotRepository`, `TransactionRepository`, CSV schema, data consistency |
| **Developer 2** | — | `ValidationService`, `TimeUtils`, `MessagingService`, logging |
| **Developer 3** | — | `PricingService`, `find_vehicle()`, admin features, reports |

> **Rule:** No developer touches another developer's layer without the lead's approval.

---

## 🗺️ Roadmap

### Phase 1 — Core Logic _(Lead only)_
- [ ] Implement `Slot` and `Transaction` models
- [ ] `ParkingService.assign_slot()` and `exit_vehicle()`
- [ ] In-memory storage (no pandas yet)

### Phase 2 — Persistence _(Dev 1)_
- [ ] Integrate pandas
- [ ] `SlotRepository` and `TransactionRepository`
- [ ] Replace in-memory storage with CSV reads/writes

### Phase 3 — Validation _(Dev 2)_
- [ ] `validate_phone()` with regex
- [ ] `validate_vehicle()` with regex
- [ ] Wire `ValidationService` into `ParkingService`

### Phase 4 — Pricing Engine _(Dev 3)_
- [ ] `TimeUtils.now()` and `hours_between()`
- [ ] `PricingService` with configurable rate and grace period
- [ ] `calculate_fee()` hooked into exit flow

### Phase 5 — Search & Recall _(Dev 3)_
- [ ] `find_vehicle(query)` by phone or plate
- [ ] Return slot ID, entry time, estimated fee

### Phase 6 — Messaging & Logs _(Dev 2)_
- [ ] `MessagingService.format_message()`
- [ ] `save_log()` to local file

### Phase 7 — Admin Features _(Dev 3, optional)_
- [ ] Add / deactivate slots dynamically
- [ ] Update pricing configuration
- [ ] Pandas-based usage reports

### Phase 8 — Refactor & Harden _(All)_
- [ ] Remove all `print()` and `input()` from services
- [ ] Ensure all service methods return structured dicts
- [ ] Layer independence audit

### Phase 9 — GUI Integration _(All)_
- [ ] Tkinter forms and slot display
- [ ] Connect UI actions to `ParkingService`
- [ ] Display results via `MessagingService`
- [ ] Zero business logic inside GUI layer

---

## ⚙️ Feature Map

| Feature | Method |
|---|---|
| Assign slot | `ParkingService.assign_slot(vehicle_no, phone)` |
| Exit vehicle | `ParkingService.exit_vehicle(vehicle_no)` |
| Find vehicle | `ParkingService.find_vehicle(query)` |
| Fee calculation | `PricingService.calculate_fee(entry_time, exit_time)` |
| Input validation | `ValidationService.validate_phone/vehicle()` |
| Data storage | `SlotRepository`, `TransactionRepository` |
| Messaging | `MessagingService.format_message()` |

---

## 🧪 CLI Testing

Test all core flows before building any UI:

```python
from core.services import ParkingService

ps = ParkingService()

# Assign a slot
result = ps.assign_slot("KL01AB1234", "9876543210")
print(result)  # { "slot_id": "A1", "status": "assigned", ... }

# Find a vehicle
result = ps.find_vehicle("KL01AB1234")
print(result)  # { "slot_id": "A1", "entry_time": ..., ... }

# Exit and calculate fee
result = ps.exit_vehicle("KL01AB1234")
print(result)  # { "fee": 40.0, "duration": "2h", ... }
```

---

## 🔒 Design Principles

```
✅  Return structured dicts/objects from all service methods
✅  Strict layer separation — no cross-layer imports
✅  Repository handles only data, never logic
✅  Services handle only logic, never I/O
✅  GUI is a thin, replaceable wrapper

❌  No input() inside core logic
❌  No print() inside services
❌  No direct data access from GUI (must go through services)
```

---

## ⚠️ Contributor Rules

1. Do not modify method signatures defined by the lead
2. Do not mix responsibilities across layers
3. Every module must be independently testable
4. Document all public methods with docstrings
5. Sync frequently — resolve conflicts before pushing

---

## 🚀 Future Enhancements

- [ ] Web UI with Flask or FastAPI
- [ ] SQLite / PostgreSQL migration
- [ ] Real-time slot availability visualization
- [ ] SMS/email notifications via external API

---

## 📄 License

This project is for academic and learning purposes.