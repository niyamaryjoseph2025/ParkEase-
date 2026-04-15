```markdown
# 🚗 ParkEase: Smart Parking Slot Management System

> A modular, testable parking management system built with clean architecture principles.  
> Core logic is fully decoupled from UI — enabling easy testing and seamless integration with a Tkinter GUI (implemented in the final phase).

---

## 📌 Project Overview

ParkEase is designed using a **layered architecture (MVC-inspired)** where each component has a clearly defined responsibility.  
The system supports slot assignment, vehicle tracking, fee calculation, and administrative operations.

---

## 🧩 Architecture

| Layer | Responsibility | Components |
|------|--------------|-----------|
| **Domain** | Core entities (no I/O) | `Slot`, `Transaction` |
| **Service** | Business logic | `ParkingService`, `PricingService`, `ValidationService` |
| **Data** | Persistence (CSV via pandas) | `SlotRepository`, `TransactionRepository` |
| **Utils** | Helpers & support | `TimeUtils`, `MessagingService` |

---

## 📁 Project Structure

```

parking_system/
│
├── core/
│   ├── models.py
│   ├── services.py
│   └── validators.py
│
├── data/
│   ├── slots.csv
│   ├── transactions.csv
│   └── repository.py
│
├── utils/
│   ├── time_utils.py
│   └── messaging.py
│
├── config.py
└── main.py

````

---

## 👥 Team Structure

This project is developed by a **4-member team** with clearly defined responsibilities.

### 🔹 Team Lead (You)
- Core architecture & design decisions
- Domain models (`Slot`, `Transaction`)
- `ParkingService` (core flows)
- API contracts between layers
- Final integration of all modules
- Code reviews

---

### 🔹 Developer 1 — Data Layer
- `SlotRepository`, `TransactionRepository`
- CSV handling using pandas
- Data consistency & schema maintenance

> ⚠️ No business logic allowed in this layer

---

### 🔹 Developer 2 — Validation & Utilities
- `ValidationService`
  - Phone validation
  - Vehicle number validation
- `TimeUtils`
- `MessagingService`
- Logging support

---

### 🔹 Developer 3 — Features & Extensions
- `PricingService` implementation (rules defined by lead)
- `find_vehicle()` search feature
- Admin features:
  - Add/remove slots
  - Reports (pandas)

---

## 🗺️ Development Roadmap

### Phase 1 — Core Logic (Lead Only)
- Implement models
- Build `assign_slot()` and `exit_vehicle()`
- Use in-memory storage

---

### Phase 2 — Data Layer
- Integrate pandas
- Implement repositories
- Replace in-memory storage

---

### Phase 3 — Validation
- Add regex validation
- Integrate into service layer

---

### Phase 4 — Pricing Engine
- Time-based fee calculation
- Grace period support

---

### Phase 5 — Search
- Find vehicle by phone or plate
- Return slot + time + estimated fee

---

### Phase 6 — Messaging & Logs
- User-friendly messages
- File-based logging

---

### Phase 7 — Admin Features
- Slot management
- Pricing config updates
- Reports generation

---

### Phase 8 — Refactor & Finalization
- Remove `print()` and `input()`
- Ensure clean return structures
- Enforce layer independence

---

---

### Phase 9 — GUI Integration (Tkinter)

> Thin UI layer that interacts with the core services. No business logic inside GUI.

- Build Tkinter interface (forms, buttons, slot display)
- Connect UI actions to `ParkingService`
- Display results using `MessagingService`
- Ensure zero logic duplication (GUI only calls services)

---

## 🖥️ GUI Layer (Tkinter)

The GUI is implemented as a thin wrapper over the service layer.

Responsibilities:
- Collect user input
- Call service methods
- Display formatted results

Constraints:
- No business logic inside GUI
- No direct data access (must go through services)

This ensures the UI can be replaced without modifying core logic.

## ⚙️ Core Features

| Feature | Method |
|--------|--------|
| Assign slot | `ParkingService.assign_slot()` |
| Exit vehicle | `ParkingService.exit_vehicle()` |
| Find vehicle | `ParkingService.find_vehicle()` |
| Fee calculation | `PricingService.calculate_fee()` |
| Validation | `ValidationService` |
| Data storage | Repository layer |
| Messaging | `MessagingService` |

---

## 🧪 CLI Testing

```python
from core.services import ParkingService

ps = ParkingService()

ps.assign_slot("KL01AB1234", "9876543210")
ps.find_vehicle("KL01AB1234")
ps.exit_vehicle("KL01AB1234")
````

---

## 🔒 Design Principles

* ❌ No `input()` inside core logic
* ❌ No `print()` inside services
* ✅ Return structured data (dicts/objects)
* ✅ Strict layer separation
* ✅ Repository handles only data
* ✅ Services handle only logic
* ✅ ✅ GUI is a thin, replaceable layer (Tkinter implementation required)

---

## ⚠️ Rules for Contributors

1. Do not break method signatures defined by the lead
2. Do not mix responsibilities across layers
3. Keep modules independent and testable
4. Write clean, readable, documented code
5. Sync frequently to avoid integration conflicts

---

## 🎯 Outcome

* Clean, maintainable architecture
* Easy unit testing (no UI dependency)
* Scalable design for future enhancements
* Ready for Tkinter or web-based UI integration

---

## 🚀 Future Enhancements

* Web-based UI (Flask / FastAPI)
* Database migration (SQLite / PostgreSQL)
* Real-time slot visualization

---

## 📄 License

This project is for academic and learning purposes.

```
```
