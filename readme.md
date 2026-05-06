<div align="center">

# 🚗 ParkEase (Dev Branch)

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

# 📌 Overview

ParkEase is built using a **layered architecture** where each component has a clearly defined role:

```
GUI / CLI
   ↓
ParkingService (Business Logic)
   ↓
Repositories (CSV Persistence)
   ↓
slots.csv / transactions.csv
```

Core logic is completely independent of UI, making the system easy to test and extend.

---

# 🧩 Architecture

| Layer          | Responsibility     | Files                   |
| -------------- | ------------------ | ----------------------- |
| **Domain**     | Data models        | `core/model.py`         |
| **Service**    | Business logic     | `core/services.py`      |
| **Validation** | Input validation   | `core/validators.py`    |
| **Data**       | CSV storage        | `data/repository.py`    |
| **Utils**      | Helpers, messaging | `utils/`                |
| **Interface**  | CLI + GUI          | `main.py`, `gui/app.py` |

---

# 📁 Project Structure

```
parking_system/
│
├── core/
│   ├── model.py
│   ├── services.py
│   └── validators.py
│
├── data/
│   ├── slots.csv
│   ├── transactions.csv
│   └── repository.py
│
├── utils/
│   ├── messaging.py
│   └── time_utils.py
│
├── gui/
│   └── app.py
│
├── config.py
├── main.py
└── reports.py
```

---

# ⚙️ Setup Instructions

## 1️⃣ Clone the Dev branch

```bash
git clone https://github.com/shreyas20097/ParkEase.git #paste access token for password when prompted
git checkout Dev
cd ParkEase
```
or using ssh (far easier)

```bash
git clone git@github.com:shreyas20097/ParkEase.git
git checkout Dev
cd ParkEase
```

---

## 2️⃣ Create & activate virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
```

---

## 3️⃣ Install dependencies

```bash
pip install -r requirements.txt
```

---

# 📂 REQUIRED DATA FILES (IMPORTANT ⚠️)

Your system **will crash without proper CSV setup**.

---

## ✅ `slots.csv` (MUST contain data)

Create:

```
parking_system/data/slots.csv
```

Content:

```csv
slot_id,is_occupied,is_active,vehicle_no
A1,False,True,
A2,False,True,
A3,False,True,
A4,False,True,
A5,False,True,
B1,False,True,
B2,False,True,
B3,False,True,
B4,False,True,
B5,False,True,
```

---

## ✅ `transactions.csv` (MUST contain headers)

Create:

```
parking_system/data/transactions.csv
```

Content:

```csv
transaction_id,vehicle_no,phone,slot_id,entry_time,exit_time,fee
```

---

## 📁 `backups/`

* Auto-created when data is written
* No need to create manually

---

# 🚀 Running the Project

## ▶️ Run CLI (Recommended for testing)

```bash
python -m parking_system.main
```

CLI options:

```
1. Assign Slot
2. Find Vehicle
3. Exit Vehicle
4. Slot Summary
```

---

## 🖥️ Run GUI (Tkinter)

```bash
python -m parking_system.gui.app
```

---

# 🧪 Example Flow

### Assign a vehicle

* Enter: `KL01AB1234`, `9876543210`
* Output: slot assigned

### Find vehicle

* Search by:

  * vehicle number OR
  * phone number

### Exit vehicle

* Calculates fee using:

  * ₹20/hour 
  * 15 min grace period 

---

# 💰 Pricing Logic

From config :

* ₹20 per hour
* First 15 minutes free
* Rounded up to next hour

---

# 📊 Features

* Assign parking slots
* Exit & fee calculation
* Search by vehicle/phone
* Slot availability tracking
* CSV persistence with backup
* Modular architecture
* CLI + GUI support

---

# ⚠️ Common Errors (and fixes)

### ❌ `No columns to parse from file`

👉 `transactions.csv` is empty
✔ Add header row

---

### ❌ `Parking lot is full`

👉 `slots.csv` is empty
✔ Add slot data

---

### ❌ `ModuleNotFoundError`

👉 Wrong run command
✔ Always use:

```bash
python -m parking_system.<module>
```

---

# 🧠 Design Principles

* Services return structured dicts 
* No I/O inside business logic 
* Repository handles only data
* GUI is a thin wrapper

---

# 📈 Reports (Optional)

```bash
python parking_system/reports.py
```

Uses:

* pandas
* numpy
* matplotlib 

---

# 🧾 Logging

Logs saved to:

```
parking_system/data/parkease.log
```

Handled by `MessagingService` 

---

# 🎯 Notes (Dev Branch)

* This branch is **actively developed**
* GUI is basic (not final UI)
* CSV is used instead of DB for simplicity
* Focus is on **architecture + logic**

---

# 🚀 Future Improvements

* Better GUI (dashboard view)
* Database integration
* REST API
* Auto slot generation from config
* Improved error handling

---

# 📄 License

Academic / learning project

---

If you want, I can also:

* make a **short “submission README” (cleaner, less technical)**
* or convert this into a **viva-ready explanation sheet**
