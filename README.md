# 📦 Inventory & BOM Tracker

An entry-level Python CLI project for managing electronic component inventory and Bills of Materials (BOM).

---

## 🚀 Getting Started

### 1. Install dependencies
```bash
pip install rich
```

### 2. Run with demo data (recommended for first time)
```bash
python bom_tracker.py --demo
```

### 3. Run fresh
```bash
python bom_tracker.py
```

---

## ✨ Features

| Feature | Description |
|---|---|
| **Add Components** | Add parts with ID, category, quantity, cost, supplier, location |
| **List Inventory** | View all components with stock status (OK / LOW / OUT) |
| **Low Stock Filter** | Quickly see parts below minimum threshold |
| **Search** | Search by name, part ID, or category |
| **Update Stock** | Add, remove, or set stock quantity |
| **Delete** | Remove a component from inventory |
| **Create BOM** | Build a Bill of Materials for a product assembly |
| **List BOMs** | View all BOMs |
| **Verify BOM** | Check if stock is sufficient to build N units; shows cost estimate |
| **Dashboard** | Overview of inventory health at a glance |
| **Export CSV** | Export full inventory to a timestamped CSV file |

---

## 📁 File Structure

```
bom_tracker/
├── bom_tracker.py     # Main application
├── inventory.json     # Auto-created: stores all data
├── activity_log.csv   # Auto-created: logs every action
└── README.md
```

---

## 💡 Example Workflow

1. Add electronic components (resistors, ICs, capacitors...)
2. Set minimum stock thresholds
3. Create a BOM for your product (e.g. "Rugged Edge Device v1")
4. Run **Verify BOM** to check if you can build 50 units
5. See shortfalls → restock → export CSV for procurement


## 🔧 Extend It Further

- Add a `requirements.txt` and package it properly
- Connect to a SQLite database instead of JSON
- Add a REST API layer using Flask
- Add email alerts when stock goes low
- Build a simple web UI with Flask + Jinja2
