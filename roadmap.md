# 🚗 ParkEase: Smart Parking Slot Management System

> Modular, testable Python architecture for a parking slot management system.
> Core logic is **GUI-independent** — Tkinter is a thin wrapper added at the very end.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-CSV%20Storage-150458?style=flat-square&logo=pandas&logoColor=white)
![Status](https://img.shields.io/badge/Status-In%20Development-22c55e?style=flat-square)
![Architecture](https://img.shields.io/badge/Architecture-Layered%20MVC-8b5cf6?style=flat-square)

---

## 🧩 Architecture Overview

The system is split into four independent layers:

| Layer | Responsibility | Key Classes |
|---|---|---|
| **Domain** | Real-world entities, no I/O | `Slot`, `VehicleRecord`, `Transaction` |
| **Service** | Business logic | `ParkingService`, `PricingService`, `ValidationService` |
| **Data** | CSV persistence via pandas | `SlotRepository`, `TransactionRepository` |
| **Utils** | Helpers & logging | `TimeUtils`, `MessagingService` |

---

## 📁 Project Structure

```
parking_system/
│
├── core/
│   ├── models.py          # Domain entities
│   ├── services.py        # Business logic
│   └── validators.py      # Input validation
│
├── data/
│   ├── slots.csv
│   ├── transactions.csv
│   └── repository.py      # CSV read/write
│
├── utils/
│   ├── time_utils.py
│   └── messaging.py
│
├── config.py
└── main.py
```

---

## 🗺️ Development Roadmap

### Phase 1 — Core Logic `foundation`

> Build domain models with in-memory storage. No external dependencies yet.

- [ ] Implement `Slot` and `Transaction` models
- [ ] `assign_slot()` and `exit_vehicle()` in `ParkingService`
- [ ] In-memory dict/list storage

---

### Phase 2 — Persistence `data layer`

> Introduce pandas for CSV-backed load/save operations.

- [ ] Integrate `pandas`
- [ ] Implement `SlotRepository` and `TransactionRepository`
- [ ] Replace in-memory storage with CSV reads/writes

---

### Phase 3 — Validation `feature`

> Regex-based input validation for phones and vehicle numbers.

- [ ] `validate_phone()` with regex
- [ ] `validate_vehicle()` with regex
- [ ] Wire `ValidationService` into `ParkingService`

---

### Phase 4 — Pricing Engine `feature`

> Time-aware fee calculation with grace period support.

- [ ] `TimeUtils.now()` and `hours_between()`
- [ ] `PricingService` with configurable `rate_per_hour` and `grace_minutes`
- [ ] `calculate_fee()` integration with exit flow

---

### Phase 5 — Search & Recall `feature`

> Vehicle lookup by phone or vehicle number, returning full slot context.

- [ ] `find_vehicle(query)` — search by phone or plate
- [ ] Return slot ID, entry time, and fee estimate

---

### Phase 6 — Messaging & Logs `feature`

> Human-readable confirmation messages and local log storage.

- [ ] `MessagingService.format_message(slot_id, time)`
- [ ] `save_log()` to local file

---

### Phase 7 — Admin Features `optional`

> Back-office tooling — slot management, pricing config, pandas reports.

- [ ] Add / deactivate slots dynamically
- [ ] Update pricing configuration
- [ ] Generate usage reports with pandas

---

### Phase 8 — Refactor & Harden `cleanup`

> Final polish — clean interfaces, no UI coupling, ready for Tkinter wrapper.

- [ ] Remove any `print()` or `input()` from services
- [ ] Return structured dicts from all service methods
- [ ] Layer independence audit

---

## ⚙️ Feature → Code Mapping

| Feature | Implementation |
|---|---|
| Assign slot | `ParkingService.assign_slot()` |
| Find vehicle | `ParkingService.find_vehicle()` |
| Exit vehicle | `ParkingService.exit_vehicle()` |
| Fee calculation | `PricingService.calculate_fee()` |
| Validation | `ValidationService` |
| Data storage | `SlotRepository`, `TransactionRepository` |
| Messaging & logs | `MessagingService` |

---

## 🧪 CLI Testing (Before GUI)

```python
from core.services import ParkingService

ps = ParkingService()

ps.assign_slot("KL01AB1234", "9876543210")
ps.find_vehicle("KL01AB1234")
ps.exit_vehicle("KL01AB1234")
```

---

## 🔒 Design Principles

- **No `input()`** inside core logic — keeps everything unit-testable
- **No `print()`** inside services — return structured dicts/objects instead
- **Layers are independent** — domain knows nothing about data or UI
- **Consistent CSV schema** — never break the data contract mid-project
- **GUI is a thin wrapper** — all logic lives in the core, Tkinter just renders it

---

## 🎯 Outcome

By following this roadmap, the system achieves:

- ✅ Clean separation of concerns
- ✅ Easy CLI testing before any GUI is built
- ✅ Tkinter (or any UI) plugs in without changing core logic
- ✅ Strong architecture for evaluation / viva demonstration

---
