"""
Chemical Inventory Management System
Flask web application for tracking lab chemicals,
quantities, locations, and expiration dates.
"""

from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from models import db, Chemical
from datetime import date, timedelta
import os

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///chemical_inventory.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = os.urandom(24)

db.init_app(app)


# ─── Initialize DB ──────────────────────────────────────────────────────────

with app.app_context():
    db.create_all()


# ─── Routes ─────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    """Main inventory view with search and filter support."""
    query = Chemical.query

    # Search
    search = request.args.get("search", "").strip()
    if search:
        query = query.filter(
            db.or_(
                Chemical.name.ilike(f"%{search}%"),
                Chemical.cas_number.ilike(f"%{search}%"),
                Chemical.formula.ilike(f"%{search}%"),
                Chemical.location.ilike(f"%{search}%"),
                Chemical.supplier.ilike(f"%{search}%"),
            )
        )

    # Filter by hazard class
    hazard_filter = request.args.get("hazard", "")
    if hazard_filter:
        query = query.filter(Chemical.hazard_class == hazard_filter)

    # Filter by location
    location_filter = request.args.get("location", "")
    if location_filter:
        query = query.filter(Chemical.location == location_filter)

    # Sort
    sort_by = request.args.get("sort", "name")
    direction = request.args.get("dir", "asc")
    sort_col = getattr(Chemical, sort_by, Chemical.name)
    query = query.order_by(sort_col.desc() if direction == "desc" else sort_col.asc())

    chemicals = query.all()

    # Stats for dashboard cards
    total = Chemical.query.count()
    low_stock = sum(1 for c in Chemical.query.all() if c.is_low_stock)
    today = date.today()
    expiring_soon = Chemical.query.filter(
        Chemical.expiration_date != None,
        Chemical.expiration_date <= today + timedelta(days=30),
        Chemical.expiration_date >= today,
    ).count()
    expired = Chemical.query.filter(
        Chemical.expiration_date != None,
        Chemical.expiration_date < today,
    ).count()

    # Unique locations and hazard classes for filter dropdowns
    locations = sorted(
        set(c.location for c in Chemical.query.all() if c.location)
    )
    hazard_classes = [
        "Flammable", "Toxic", "Corrosive", "Oxidizer",
        "Explosive", "Irritant", "Radioactive", "None"
    ]

    return render_template(
        "index.html",
        chemicals=chemicals,
        search=search,
        sort_by=sort_by,
        direction=direction,
        hazard_filter=hazard_filter,
        location_filter=location_filter,
        locations=locations,
        hazard_classes=hazard_classes,
        stats={"total": total, "low_stock": low_stock,
               "expiring_soon": expiring_soon, "expired": expired},
    )


@app.route("/add", methods=["GET", "POST"])
def add_chemical():
    """Add a new chemical to inventory."""
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        if not name:
            flash("Chemical name is required.", "error")
            return redirect(url_for("add_chemical"))

        exp_raw = request.form.get("expiration_date", "").strip()
        exp_date = None
        if exp_raw:
            try:
                exp_date = date.fromisoformat(exp_raw)
            except ValueError:
                flash("Invalid expiration date format.", "error")
                return redirect(url_for("add_chemical"))

        chemical = Chemical(
            name=name,
            cas_number=request.form.get("cas_number", "").strip(),
            formula=request.form.get("formula", "").strip(),
            quantity=float(request.form.get("quantity") or 0),
            unit=request.form.get("unit", "g"),
            location=request.form.get("location", "").strip(),
            expiration_date=exp_date,
            minimum_quantity=float(request.form.get("minimum_quantity") or 0),
            supplier=request.form.get("supplier", "").strip(),
            hazard_class=request.form.get("hazard_class", "None"),
            notes=request.form.get("notes", "").strip(),
        )
        db.session.add(chemical)
        db.session.commit()
        flash(f'"{name}" added to inventory.', "success")
        return redirect(url_for("index"))

    return render_template("add.html")


@app.route("/edit/<int:chem_id>", methods=["GET", "POST"])
def edit_chemical(chem_id):
    """Edit an existing chemical record."""
    chemical = Chemical.query.get_or_404(chem_id)

    if request.method == "POST":
        chemical.name = request.form.get("name", "").strip()
        chemical.cas_number = request.form.get("cas_number", "").strip()
        chemical.formula = request.form.get("formula", "").strip()
        chemical.quantity = float(request.form.get("quantity") or 0)
        chemical.unit = request.form.get("unit", "g")
        chemical.location = request.form.get("location", "").strip()
        chemical.supplier = request.form.get("supplier", "").strip()
        chemical.hazard_class = request.form.get("hazard_class", "None")
        chemical.notes = request.form.get("notes", "").strip()
        chemical.minimum_quantity = float(request.form.get("minimum_quantity") or 0)

        exp_raw = request.form.get("expiration_date", "").strip()
        if exp_raw:
            try:
                chemical.expiration_date = date.fromisoformat(exp_raw)
            except ValueError:
                flash("Invalid expiration date format.", "error")
                return redirect(url_for("edit_chemical", chem_id=chem_id))
        else:
            chemical.expiration_date = None

        db.session.commit()
        flash(f'"{chemical.name}" updated successfully.', "success")
        return redirect(url_for("index"))

    return render_template("edit.html", chemical=chemical)


@app.route("/delete/<int:chem_id>", methods=["POST"])
def delete_chemical(chem_id):
    """Delete a chemical record."""
    chemical = Chemical.query.get_or_404(chem_id)
    name = chemical.name
    db.session.delete(chemical)
    db.session.commit()
    flash(f'"{name}" removed from inventory.', "success")
    return redirect(url_for("index"))


@app.route("/alerts")
def alerts():
    """View low-stock and expiration alerts."""
    today = date.today()
    soon = today + timedelta(days=30)

    low_stock_chems = [c for c in Chemical.query.all() if c.is_low_stock]

    expiring_soon = Chemical.query.filter(
        Chemical.expiration_date != None,
        Chemical.expiration_date > today,
        Chemical.expiration_date <= soon,
    ).order_by(Chemical.expiration_date.asc()).all()

    expired = Chemical.query.filter(
        Chemical.expiration_date != None,
        Chemical.expiration_date < today,
    ).order_by(Chemical.expiration_date.asc()).all()

    return render_template(
        "alerts.html",
        low_stock=low_stock_chems,
        expiring_soon=expiring_soon,
        expired=expired,
        today=today,
    )


@app.route("/api/chemicals")
def api_chemicals():
    """JSON API endpoint — returns full inventory."""
    chemicals = Chemical.query.order_by(Chemical.name).all()
    return jsonify([c.to_dict() for c in chemicals])


@app.route("/api/chemicals/<int:chem_id>")
def api_chemical(chem_id):
    """JSON API endpoint — returns a single chemical."""
    chemical = Chemical.query.get_or_404(chem_id)
    return jsonify(chemical.to_dict())


# ─── Run ────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    app.run(debug=True)
