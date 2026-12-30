"""Core database and priority-scoring logic for the Crop Allocation Portal."""

from contextlib import contextmanager
from pathlib import Path
import sqlite3

DB_FILE = Path(__file__).resolve().parent / "crop_allocation.db"

# Master Configuration
SOILS = ["Alluvial", "Black", "Red", "Sandy"]
SEASONS = ["Kharif", "Rabi", "Zaid"]
CONDITIONS = ["Normal", "Pest or disease affected", "Drought or flood affected"]
RESOURCES = ["Fertilizer", "Subsidy"]
FERTILIZERS = ["Urea", "DAP", "Potash"]
SCHEMES = ["Seed", "Equipment", "Irrigation"]
UNITS = ["kg", "units"]

CROPS_INFO = {
    ("Alluvial", "Kharif"): {"crop": "Rice", "icon": "🌾", "tip": "High water requirement. Ideal for rich alluvial floodplains."},
    ("Alluvial", "Rabi"): {"crop": "Wheat", "icon": "🌾", "tip": "Cool vegetative stage with bright sunny ripening weather."},
    ("Alluvial", "Zaid"): {"crop": "Watermelon", "icon": "🍉", "tip": "Quick summer cash crop with high moisture absorption."},
    ("Black", "Kharif"): {"crop": "Cotton", "icon": "🌱", "tip": "Deep moisture-retentive black soil; excellent boll development."},
    ("Black", "Rabi"): {"crop": "Chickpea", "icon": "🧆", "tip": "Nitrogen-fixing pulse; minimal irrigation needed."},
    ("Black", "Zaid"): {"crop": "Sunflower", "icon": "🌻", "tip": "Drought-hardy oilseed suitable for warm summer rotation."},
    ("Red", "Kharif"): {"crop": "Groundnut", "icon": "🥜", "tip": "Porous red soil supports easy peg entry and high pod yield."},
    ("Red", "Rabi"): {"crop": "Lentil", "icon": "🍲", "tip": "Prefers cool climate and well-aerated light soils."},
    ("Red", "Zaid"): {"crop": "Moong", "icon": "🌿", "tip": "Fast 60-day legume that restores soil fertility."},
    ("Sandy", "Kharif"): {"crop": "Pearl Millet (Bajra)", "icon": "🌾", "tip": "Thrives in arid climates with exceptional drought resistance."},
    ("Sandy", "Rabi"): {"crop": "Mustard", "icon": "🌼", "tip": "Low water footprint with high oil percentage."},
    ("Sandy", "Zaid"): {"crop": "Muskmelon", "icon": "🍈", "tip": "Warm sandy tracts produce high-brix sweet melons."},
}


@contextmanager
def connect_db(db_file: Path = DB_FILE):
    """Open a SQLite connection with automatic commit/rollback and close."""
    conn = sqlite3.connect(db_file)
    conn.row_factory = sqlite3.Row
    try:
        with conn:
            yield conn
    finally:
        conn.close()


def init_db(db_file: Path = DB_FILE) -> None:
    """Create the farmers and requests tables if they do not already exist."""
    with connect_db(db_file) as conn:
        conn.execute(
            """CREATE TABLE IF NOT EXISTS farmers (
                farmer_id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                contact TEXT NOT NULL UNIQUE,
                village TEXT NOT NULL
            )"""
        )
        conn.execute(
            """CREATE TABLE IF NOT EXISTS requests (
                request_id INTEGER PRIMARY KEY,
                farmer_id INTEGER NOT NULL,
                resource INTEGER NOT NULL,
                crop TEXT NOT NULL,
                area REAL NOT NULL,
                farm_condition INTEGER NOT NULL,
                quantity INTEGER NOT NULL,
                detail TEXT NOT NULL,
                allocated INTEGER DEFAULT 0,
                status TEXT DEFAULT 'Pending',
                FOREIGN KEY (farmer_id) REFERENCES farmers (farmer_id)
            )"""
        )


def calculate_need_score(area: float, condition_idx: int, resource_idx: int) -> int:
    """Compute a priority score (higher = more urgent) from farm area and condition."""
    if area <= 0:
        raise ValueError("area must be positive")
    if condition_idx not in (1, 2, 3):
        raise ValueError("condition_idx must be 1, 2, or 3")
    if resource_idx not in (0, 1):
        raise ValueError("resource_idx must be 0 (Fertilizer) or 1 (Subsidy)")

    if resource_idx == 0:
        cond_pts = [0, 10, 30, 40]
        land_pts = [20, 15, 10]
    else:
        cond_pts = [0, 10, 35, 50]
        land_pts = [25, 20, 15]
    land_score = land_pts[0] if area <= 2 else land_pts[1] if area <= 5 else land_pts[2]
    return cond_pts[condition_idx] + land_score


def seed_demo_data(db_file: Path = DB_FILE) -> None:
    """Insert synthetic demo farmers and requests idempotently."""
    sample_farmers = [
        (1001, "Ramesh Kumar", "9876543210", "Rampur"),
        (1002, "Sunita Devi", "9812345678", "Kalyanpur"),
        (1003, "Baldev Singh", "9765432109", "Fatehgarh"),
        (1004, "Anoop Sharma", "9923456781", "Bhopalpur"),
    ]
    sample_requests = [
        (1, 1001, 0, "Wheat", 1.8, 3, 200, "Urea", 0, "Pending"),
        (2, 1002, 1, "Mustard", 3.5, 2, 2, "Irrigation", 1, "Partially Allocated"),
        (3, 1003, 0, "Cotton", 6.0, 1, 400, "DAP", 400, "Allocated"),
        (4, 1004, 1, "Rice", 1.5, 2, 5, "Seed", 0, "Pending"),
    ]
    with connect_db(db_file) as conn:
        for f in sample_farmers:
            conn.execute("INSERT OR IGNORE INTO farmers VALUES (?, ?, ?, ?)", f)
        for r in sample_requests:
            conn.execute("INSERT OR IGNORE INTO requests VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", r)


def get_farmer_by_id(farmer_id: int, db_file: Path = DB_FILE):
    """Return farmer row as a dict, or None if not found."""
    with connect_db(db_file) as conn:
        row = conn.execute("SELECT * FROM farmers WHERE farmer_id = ?", (farmer_id,)).fetchone()
        return dict(row) if row else None


def get_farmer_by_contact(contact: str, db_file: Path = DB_FILE):
    """Return farmer row by phone/contact as a dict, or None if not found."""
    with connect_db(db_file) as conn:
        row = conn.execute("SELECT * FROM farmers WHERE contact = ?", (contact,)).fetchone()
        return dict(row) if row else None
