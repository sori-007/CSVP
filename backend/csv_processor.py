import pandas as pd
from rapidfuzz import process as rf_process
import sqlite3
from db import DB_PATH

# ---------------------------------------
# Standard Schema Definition
# ---------------------------------------
STANDARD_SCHEMA = [
    "invoice_id",
    "invoice_date",
    "company_name",
    "account_id",
    "sales_amount",
    "commission_amount",
    "supplier",
    "notes"
]

# ---------------------------------------
# Stub for list_rules
# ---------------------------------------
def list_rules():
    """
    Returns a list of rules for CSV processing.
    Replace with your actual rules logic.
    """
    return [
        {"field": "invoice_id", "rule": "numeric_only"},
        {"field": "invoice_date", "rule": "date_format"},
        {"field": "company_name", "rule": "capitalize"},
    ]

# ---------------------------------------
# Suggest header → standard field mapping
# ---------------------------------------
def suggest_mapping(df: pd.DataFrame):
    suggestions = {}
    headers = list(df.columns)

    for h in headers:
        best = None
        best_score = 0

        for s in STANDARD_SCHEMA:
            score = rf_process.extractOne(h, [s])[1]
            if score > best_score:
                best = s
                best_score = score

        suggestions[h] = {"suggested": best, "score": best_score}

    return suggestions

# ---------------------------------------
# Other CSV processing functions
# ---------------------------------------
def process_upload(df: pd.DataFrame, supplier_name: str = None):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    stored = {}
    if supplier_name:
        for row in c.execute(
            "SELECT original_header, mapped_field FROM mappings WHERE supplier_name=?",
            (supplier_name,)
        ):
            stored[row[0]] = row[1]
    conn.close()

    suggestion = suggest_mapping(df)

    normalized = []
    for _, row in df.iterrows():
        out = {k: None for k in STANDARD_SCHEMA}
        for orig_col in df.columns:
            mapped = stored.get(orig_col) or suggestion[orig_col]["suggested"]
            if mapped:
                out[mapped] = row[orig_col]
        normalized.append(out)

    companies = list({r["company_name"] for r in normalized if r.get("company_name")})

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    canonical = [row[0] for row in c.execute("SELECT DISTINCT canonical_name FROM companies")]
    conn.close()

    fuzzy = {}
    for comp in companies[:50]:
        if not comp:
            continue
        matches = rf_process.extract(comp, canonical, limit=5)
        fuzzy[comp] = matches

    return {
        "suggestions": suggestion,
        "preview": normalized[:10],
        "fuzzy": fuzzy
    }

def get_mappings_for_supplier(supplier_name: str):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    rows = c.execute(
        "SELECT original_header, mapped_field FROM mappings WHERE supplier_name=?",
        (supplier_name,)
    ).fetchall()
    conn.close()
    return {r[0]: r[1] for r in rows}

def save_mapping(supplier_name: str, mapping: dict):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    for orig, mapped in mapping.items():
        c.execute(
            "INSERT INTO mappings (supplier_name, original_header, mapped_field) VALUES (?, ?, ?)",
            (supplier_name, orig, mapped)
        )
    conn.commit()
    conn.close()

def export_standardized(data: list):
    df = pd.DataFrame(data)
    path = "standardized_commissions.csv"
    df.to_csv(path, index=False)
    return path

# ---------------------------------------
# Stub for upsert_rule
# ---------------------------------------
def upsert_rule(rule: dict):
    """
    Adds or updates a rule in the database.
    Currently a stub — implement your logic here.
    """
    import sqlite3
    from db import DB_PATH

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # Example logic (adjust table/columns as needed)
    c.execute(
        """
        INSERT INTO rules (field, rule)
        VALUES (?, ?)
        ON CONFLICT(field) DO UPDATE SET rule=excluded.rule
        """,
        (rule.get("field"), rule.get("rule"))
    )

    conn.commit()
    conn.close()
