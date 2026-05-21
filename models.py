"""
Database models for the Chemical Inventory Management System.
Uses SQLAlchemy ORM with SQLite backend.
"""

from flask_sqlalchemy import SQLAlchemy
from datetime import date, datetime

db = SQLAlchemy()

HAZARD_CLASSES = [
    "Flammable",
    "Toxic",
    "Corrosive",
    "Oxidizer",
    "Explosive",
    "Irritant",
    "Radioactive",
    "None",
]

UNITS = ["g", "mg", "kg", "mL", "L", "mol", "mmol", "µL", "oz", "lb", "units"]

HAZARD_COLORS = {
    "Flammable":   "#f97316",  # orange
    "Toxic":       "#ef4444",  # red
    "Corrosive":   "#a855f7",  # purple
    "Oxidizer":    "#eab308",  # yellow
    "Explosive":   "#dc2626",  # dark red
    "Irritant":    "#f59e0b",  # amber
    "Radioactive": "#22c55e",  # green
    "None":        "#64748b",  # gray
}


class Chemical(db.Model):
    """Represents a single chemical in the inventory."""

    __tablename__ = "chemicals"

    id = db.Column(db.Integer, primary_key=True)

    # Identification
    name = db.Column(db.String(200), nullable=False)
    cas_number = db.Column(db.String(20), nullable=True)   # e.g. "7732-18-5"
    formula = db.Column(db.String(100), nullable=True)     # e.g. "H₂O"

    # Quantity tracking
    quantity = db.Column(db.Float, default=0.0, nullable=False)
    unit = db.Column(db.String(20), default="g", nullable=False)
    minimum_quantity = db.Column(db.Float, default=0.0, nullable=False)

    # Location
    location = db.Column(db.String(200), nullable=True)

    # Dates
    expiration_date = db.Column(db.Date, nullable=True)
    date_added = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    last_updated = db.Column(
        db.DateTime, default=datetime.utcnow,
        onupdate=datetime.utcnow, nullable=False
    )

    # Metadata
    supplier = db.Column(db.String(200), nullable=True)
    hazard_class = db.Column(db.String(50), default="None", nullable=False)
    notes = db.Column(db.Text, nullable=True)

    # ── Computed properties ───────────────────────────────────────────────

    @property
    def is_low_stock(self):
        """True if quantity is at or below the minimum threshold."""
        return self.minimum_quantity > 0 and self.quantity <= self.minimum_quantity

    @property
    def is_expired(self):
        """True if the expiration date has passed."""
        return self.expiration_date is not None and self.expiration_date < date.today()

    @property
    def days_until_expiry(self):
        """Returns days until expiry (negative if expired)."""
        if self.expiration_date is None:
            return None
        return (self.expiration_date - date.today()).days

    @property
    def expiry_status(self):
        """Returns a status string for display: 'expired', 'soon', or 'ok'."""
        days = self.days_until_expiry
        if days is None:
            return "none"
        if days < 0:
            return "expired"
        if days <= 30:
            return "soon"
        return "ok"

    @property
    def hazard_color(self):
        """Returns the hex color for this chemical's hazard class."""
        return HAZARD_COLORS.get(self.hazard_class, "#64748b")

    # ── Serialization ─────────────────────────────────────────────────────

    def to_dict(self):
        """Serialize this chemical to a JSON-friendly dictionary."""
        return {
            "id": self.id,
            "name": self.name,
            "cas_number": self.cas_number,
            "formula": self.formula,
            "quantity": self.quantity,
            "unit": self.unit,
            "minimum_quantity": self.minimum_quantity,
            "location": self.location,
            "expiration_date": self.expiration_date.isoformat()
            if self.expiration_date
            else None,
            "days_until_expiry": self.days_until_expiry,
            "expiry_status": self.expiry_status,
            "supplier": self.supplier,
            "hazard_class": self.hazard_class,
            "notes": self.notes,
            "is_low_stock": self.is_low_stock,
            "is_expired": self.is_expired,
            "date_added": self.date_added.isoformat(),
            "last_updated": self.last_updated.isoformat(),
        }

    def __repr__(self):
        return f"<Chemical {self.name} ({self.quantity} {self.unit})>"
