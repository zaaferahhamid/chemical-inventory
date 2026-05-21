# ChemTrack — Chemical Inventory Management System

A full-stack web application for managing laboratory chemical inventories. Built with Python, Flask, and SQLite.

---

## Features

- **Full CRUD** — Add, edit, and delete chemical records
- **Real-time Search** — Instant filtering by name, CAS number, formula, location, or supplier
- **Expiration Tracking** — Visual badges for expired, expiring-soon (≤30 days), and valid chemicals
- **Low-Stock Alerts** — Set per-chemical minimums; get notified when quantities drop below threshold
- **Hazard Classification** — GHS-aligned categories (Flammable, Toxic, Corrosive, Oxidizer, etc.)
- **Alerts Dashboard** — Centralized view of all expired, expiring, and low-stock chemicals
- **Sort & Filter** — Sort any column ascending/descending; filter by hazard class or location
- **REST JSON API** — `/api/chemicals` endpoint for programmatic access
- **Dashboard Stats** — At-a-glance counts for total chemicals, low stock, expiring soon, and expired

---

## Tech Stack

| Layer    | Technology           |
|----------|----------------------|
| Backend  | Python 3.10+, Flask  |
| Database | SQLite + SQLAlchemy  |
| Frontend | Jinja2, HTML/CSS     |
| API      | Flask JSON responses |

---

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/chemical-inventory.git
cd chemical-inventory
```

### 2. Create a virtual environment

```bash
python -m venv venv
source venv/bin/activate        # macOS/Linux
venv\Scripts\activate           # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the application

```bash
python app.py
```

Open your browser to **http://127.0.0.1:5000**

### 5. (Optional) Seed with sample data

```bash
python seed_data.py
```

This adds 8 sample chemicals including expired and low-stock entries to demo the alert system.

---

## Project Structure

```
chemical_inventory/
├── app.py              # Flask application — routes and logic
├── models.py           # SQLAlchemy models (Chemical)
├── seed_data.py        # Sample data loader
├── requirements.txt
├── README.md
└── templates/
    ├── base.html       # Shared layout, nav, styles
    ├── index.html      # Inventory table with search/filter
    ├── add.html        # Add new chemical form
    ├── edit.html       # Edit chemical form
    └── alerts.html     # Low-stock and expiration alerts
```

---

## API Endpoints

| Method | Endpoint                  | Description               |
|--------|---------------------------|---------------------------|
| GET    | `/api/chemicals`          | Returns all chemicals (JSON) |
| GET    | `/api/chemicals/<id>`     | Returns a single chemical (JSON) |

### Example Response

```json
{
  "id": 1,
  "name": "Sodium Chloride",
  "cas_number": "7647-14-5",
  "formula": "NaCl",
  "quantity": 500.0,
  "unit": "g",
  "minimum_quantity": 50.0,
  "location": "Cabinet A, Shelf 1",
  "expiration_date": "2026-05-01",
  "days_until_expiry": 120,
  "expiry_status": "ok",
  "hazard_class": "None",
  "is_low_stock": false,
  "is_expired": false,
  "supplier": "Sigma-Aldrich",
  "notes": "Reagent grade. Keep dry.",
  "date_added": "2025-01-15T10:30:00",
  "last_updated": "2025-01-15T10:30:00"
}
```

---

## Chemical Data Model

| Field              | Type    | Description                          |
|--------------------|---------|--------------------------------------|
| `name`             | String  | Chemical name (required)             |
| `cas_number`       | String  | CAS Registry Number                  |
| `formula`          | String  | Chemical formula (e.g. NaCl)         |
| `quantity`         | Float   | Current quantity on hand             |
| `unit`             | String  | Unit of measure (g, mL, mol, etc.)   |
| `minimum_quantity` | Float   | Low-stock alert threshold            |
| `location`         | String  | Physical storage location            |
| `expiration_date`  | Date    | Expiration date                      |
| `hazard_class`     | String  | GHS hazard classification            |
| `supplier`         | String  | Vendor/manufacturer name             |
| `notes`            | Text    | Free-form notes                      |

---

## Potential Extensions

- Export inventory to CSV/Excel
- User authentication and role-based access (admin vs. read-only)
- Email/SMS notifications for expiring chemicals
- Barcode/QR code scanning for quick lookup
- Audit log of all inventory changes
- Docker containerization for easy deployment
- PostgreSQL migration for production use

---

## License

MIT
