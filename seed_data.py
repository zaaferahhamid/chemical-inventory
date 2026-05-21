"""
seed_data.py — Populate the inventory with sample chemicals for demo/testing.
Run once: python seed_data.py
"""

from app import app
from models import db, Chemical
from datetime import date, timedelta

SAMPLE_CHEMICALS = [
    {
        "name": "Sodium Chloride",
        "cas_number": "7647-14-5",
        "formula": "NaCl",
        "quantity": 500,
        "unit": "g",
        "minimum_quantity": 50,
        "location": "Cabinet A, Shelf 1",
        "hazard_class": "None",
        "supplier": "Sigma-Aldrich",
        "expiration_date": date.today() + timedelta(days=365),
        "notes": "Reagent grade. Keep dry.",
    },
    {
        "name": "Ethanol",
        "cas_number": "64-17-5",
        "formula": "C₂H₅OH",
        "quantity": 2.5,
        "unit": "L",
        "minimum_quantity": 0.5,
        "location": "Flammables Cabinet",
        "hazard_class": "Flammable",
        "supplier": "Fisher Scientific",
        "expiration_date": date.today() + timedelta(days=18),  # expiring soon
        "notes": "200 proof. Store away from heat sources.",
    },
    {
        "name": "Hydrochloric Acid",
        "cas_number": "7647-01-0",
        "formula": "HCl",
        "quantity": 0.8,
        "unit": "L",
        "minimum_quantity": 1.0,  # below minimum → low stock
        "location": "Acid Cabinet, Shelf 2",
        "hazard_class": "Corrosive",
        "supplier": "VWR International",
        "expiration_date": date.today() + timedelta(days=90),
        "notes": "37% solution. Use fume hood.",
    },
    {
        "name": "Acetone",
        "cas_number": "67-64-1",
        "formula": "C₃H₆O",
        "quantity": 1.2,
        "unit": "L",
        "minimum_quantity": 0.25,
        "location": "Flammables Cabinet",
        "hazard_class": "Flammable",
        "supplier": "Sigma-Aldrich",
        "expiration_date": date.today() - timedelta(days=15),  # expired
        "notes": "HPLC grade.",
    },
    {
        "name": "Sodium Hydroxide",
        "cas_number": "1310-73-2",
        "formula": "NaOH",
        "quantity": 250,
        "unit": "g",
        "minimum_quantity": 30,
        "location": "Base Cabinet",
        "hazard_class": "Corrosive",
        "supplier": "Alfa Aesar",
        "expiration_date": date.today() + timedelta(days=400),
        "notes": "Pellets, 97%. Highly hygroscopic — keep sealed.",
    },
    {
        "name": "Sulfuric Acid",
        "cas_number": "7664-93-9",
        "formula": "H₂SO₄",
        "quantity": 500,
        "unit": "mL",
        "minimum_quantity": 100,
        "location": "Acid Cabinet, Shelf 1",
        "hazard_class": "Corrosive",
        "supplier": "Fisher Scientific",
        "expiration_date": None,
        "notes": "96% concentration. Extreme caution — add acid to water, never the reverse.",
    },
    {
        "name": "Glucose",
        "cas_number": "50-99-7",
        "formula": "C₆H₁₂O₆",
        "quantity": 100,
        "unit": "g",
        "minimum_quantity": 10,
        "location": "Cabinet B, Shelf 3",
        "hazard_class": "None",
        "supplier": "Sigma-Aldrich",
        "expiration_date": date.today() + timedelta(days=730),
        "notes": "Anhydrous, ACS grade.",
    },
    {
        "name": "Methanol",
        "cas_number": "67-56-1",
        "formula": "CH₃OH",
        "quantity": 0.3,
        "unit": "L",
        "minimum_quantity": 0.5,  # low stock
        "location": "Flammables Cabinet",
        "hazard_class": "Toxic",
        "supplier": "VWR International",
        "expiration_date": date.today() + timedelta(days=200),
        "notes": "TOXIC — causes blindness. Use gloves and fume hood.",
    },
]


def seed():
    with app.app_context():
        existing = Chemical.query.count()
        if existing > 0:
            print(f"Database already has {existing} chemicals. Skipping seed.")
            return

        for data in SAMPLE_CHEMICALS:
            c = Chemical(**data)
            db.session.add(c)

        db.session.commit()
        print(f"Seeded {len(SAMPLE_CHEMICALS)} sample chemicals.")


if __name__ == "__main__":
    seed()
