"""Pantry Assistant API: a deployable starter implementation.

This is a fresh reconstruction, not a copy of any previous private repository.
"""
import os
import sqlite3
from contextlib import contextmanager
from datetime import date, timedelta
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

DB_PATH = os.getenv("DB_PATH", "/tmp/pantry.db")
app = FastAPI(title="Pantry Assistant", version="1.0.0")


@contextmanager
def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def initialize():
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    with db() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS pantry (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL COLLATE NOCASE UNIQUE,
            quantity REAL NOT NULL CHECK(quantity >= 0),
            unit TEXT NOT NULL,
            expires_on TEXT,
            daily_use REAL NOT NULL DEFAULT 0 CHECK(daily_use >= 0),
            updated_on TEXT NOT NULL
        )""")


initialize()


class ItemIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    quantity: float = Field(ge=0)
    unit: str = Field(default="units", min_length=1)
    expires_on: Optional[date] = None
    daily_use: float = Field(default=0, ge=0, description="Estimated quantity used each day")


class UseIn(BaseModel):
    quantity: float = Field(gt=0)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/items")
def items():
    with db() as conn:
        return [dict(row) for row in conn.execute("SELECT * FROM pantry ORDER BY name")]


@app.post("/items", status_code=201)
def add_item(item: ItemIn):
    with db() as conn:
        try:
            cur = conn.execute(
                "INSERT INTO pantry (name,quantity,unit,expires_on,daily_use,updated_on) VALUES (?,?,?,?,?,?)",
                (item.name.strip(), item.quantity, item.unit, str(item.expires_on) if item.expires_on else None,
                 item.daily_use, date.today().isoformat()),
            )
        except sqlite3.IntegrityError:
            raise HTTPException(409, "Item already exists; use PUT /items/{name} to update")
        return {"id": cur.lastrowid, **item.model_dump(mode="json")}


@app.put("/items/{name}")
def update_item(name: str, item: ItemIn):
    with db() as conn:
        cur = conn.execute(
            "UPDATE pantry SET name=?,quantity=?,unit=?,expires_on=?,daily_use=?,updated_on=? WHERE name=?",
            (item.name.strip(), item.quantity, item.unit, str(item.expires_on) if item.expires_on else None,
             item.daily_use, date.today().isoformat(), name),
        )
        if not cur.rowcount:
            raise HTTPException(404, "Item not found")
    return {"updated": item.name}


@app.post("/items/{name}/use")
def use_item(name: str, usage: UseIn):
    with db() as conn:
        row = conn.execute("SELECT quantity FROM pantry WHERE name=?", (name,)).fetchone()
        if not row:
            raise HTTPException(404, "Item not found")
        remaining = max(0, row["quantity"] - usage.quantity)
        conn.execute("UPDATE pantry SET quantity=?, updated_on=? WHERE name=?",
                     (remaining, date.today().isoformat(), name))
    return {"name": name, "remaining": remaining}


@app.delete("/items/{name}")
def delete_item(name: str):
    with db() as conn:
        cur = conn.execute("DELETE FROM pantry WHERE name=?", (name,))
        if not cur.rowcount:
            raise HTTPException(404, "Item not found")
    return {"deleted": name}


@app.get("/recommendations")
def recommendations(days_ahead: int = 3):
    """Transparent baseline forecast, NOT a trained machine-learning model."""
    if not 0 <= days_ahead <= 365:
        raise HTTPException(400, "days_ahead must be between 0 and 365")
    today = date.today()
    output = []
    with db() as conn:
        for row in conn.execute("SELECT * FROM pantry"):
            d = dict(row)
            days_left = d["quantity"] / d["daily_use"] if d["daily_use"] > 0 else None
            expiry_days = (date.fromisoformat(d["expires_on"]) - today).days if d["expires_on"] else None
            if d["quantity"] <= 0 or (days_left is not None and days_left <= days_ahead):
                output.append({"item": d["name"], "reason": "low stock", "estimated_days_left": round(days_left, 1) if days_left is not None else None})
            if expiry_days is not None and expiry_days <= days_ahead:
                output.append({"item": d["name"], "reason": "expiring soon", "days_until_expiry": expiry_days})
    return {"days_ahead": days_ahead, "suggestions": output, "method": "rule-based baseline"}
