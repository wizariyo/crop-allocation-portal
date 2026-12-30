# Crop Allocation & Advisory Portal

A **Streamlit + SQLite** web application for:
1. **Rule-based Crop Advisory:** Maps 4 soil types (`Alluvial`, `Black`, `Red`, `Sandy`) × 3 Indian cropping seasons (`Kharif`, `Rabi`, `Zaid`) to recommended crops and agronomic tips.
2. **Priority-Scored Resource Allocation:** Farmers submit fertilizer (`Urea`, `DAP`, `Potash`) or subsidy (`Seed`, `Equipment`, `Irrigation`) requests; an allocation officer views requests ranked by a deterministic need score (prioritizing smaller landholdings and pest/drought-affected farms).

> **Data Note:** Demo farmer and request records (`seed_demo_data`) are synthetic sample data stored in a local SQLite database (`crop_allocation.db`).

## Project Structure
- `core.py` — SQLite schema, context-managed DB helpers, crop lookup table, and priority-scoring logic.
- `streamlit_app.py` — Streamlit UI for Farmer and Officer portals.
- `tests/test_core.py` — Unit tests (`unittest`) covering DB idempotency, lookups, crop matrix completeness, and scoring validation.
- `index.html` — Static landing page.

## Run Locally
```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

## Run Tests
```bash
python -m unittest discover -s tests -v
```
