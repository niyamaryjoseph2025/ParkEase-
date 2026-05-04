"""
data/reports.py - Admin Reports (Phase 7)
Uses pandas for data analysis and matplotlib for charts.
All functions take a list of Transaction objects and return/display results.

Install: pip install pandas matplotlib numpy
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime

from parking_system.core.model import Transaction


def _to_df(transactions: list[Transaction]) -> pd.DataFrame:
    """Convert a list of closed Transactions to a DataFrame."""
    closed = [t for t in transactions if not t.is_active]
    if not closed:
        return pd.DataFrame()
    df = pd.DataFrame([t.to_dict() for t in closed])
    df["fee"]              = pd.to_numeric(df["fee"], errors="coerce")
    df["duration_minutes"] = [t.duration_minutes() for t in closed]
    df["entry_time"]       = pd.to_datetime(df["entry_time"])
    df["exit_time"]        = pd.to_datetime(df["exit_time"])
    df["hour_of_day"]      = df["entry_time"].dt.hour
    return df


# ── Summary Stats ─────────────────────────────────────────────────────────────

def usage_summary(transactions: list[Transaction]) -> dict:
    """
    Returns a dict of key stats using numpy for the number crunching.
    {total_sessions, total_revenue, avg_duration_min, avg_fee, busiest_slot}
    """
    df = _to_df(transactions)
    if df.empty:
        return {"message": "No completed transactions yet."}

    fees      = df["fee"].dropna().to_numpy()
    durations = df["duration_minutes"].dropna().to_numpy()

    closed = df[df["is_active"] == False]

    if closed.empty:
        busiest = None
    else:
        busiest = closed["slot_id"].value_counts().idxmax()

    return {
        "total_sessions":   len(df),
        "total_revenue":    round(float(np.sum(fees)), 2),
        "avg_fee":          round(float(np.mean(fees)), 2),
        "max_fee":          round(float(np.max(fees)), 2),
        "avg_duration_min": round(float(np.mean(durations)), 1),
        "busiest_slot":     busiest,
    }


# ── Charts ────────────────────────────────────────────────────────────────────

def plot_revenue_by_slot(transactions: list[Transaction]):
    """Bar chart: total revenue per slot."""
    df = _to_df(transactions)
    if df.empty:
        print("No data to plot.")
        return

    revenue = df.groupby("slot_id")["fee"].sum().sort_values(ascending=False)

    plt.figure(figsize=(8, 4))
    plt.bar(revenue.index, revenue.to_numpy(), color="steelblue", edgecolor="white")
    plt.title("Total Revenue by Slot")
    plt.xlabel("Slot")
    plt.ylabel("Revenue (₹)")
    plt.tight_layout()
    plt.show()


def plot_hourly_traffic(transactions: list[Transaction]):
    """Bar chart: number of entries per hour of the day."""
    df = _to_df(transactions)
    if df.empty:
        print("No data to plot.")
        return

    hourly = df.groupby("hour_of_day").size()
    hours  = np.arange(24)
    counts = hourly.reindex(hours, fill_value=0).to_numpy()

    plt.figure(figsize=(10, 4))
    plt.bar(hours, counts, color="darkorange", edgecolor="white")
    plt.title("Parking Traffic by Hour of Day")
    plt.xlabel("Hour")
    plt.ylabel("Number of Vehicles")
    plt.xticks(hours)
    plt.tight_layout()
    plt.show()


def plot_duration_distribution(transactions: list[Transaction]):
    """Histogram of parking durations."""
    df = _to_df(transactions)
    if df.empty:
        print("No data to plot.")
        return

    durations = df["duration_minutes"].dropna().to_numpy()

    plt.figure(figsize=(8, 4))
    plt.hist(durations, bins=15, color="mediumseagreen", edgecolor="white")
    plt.title("Parking Duration Distribution")
    plt.xlabel("Duration (minutes)")
    plt.ylabel("Frequency")
    plt.tight_layout()
    plt.show()


def plot_fee_distribution(transactions: list[Transaction]):
    """Histogram of fees charged."""
    df = _to_df(transactions)
    if df.empty:
        print("No data to plot.")
        return

    fees = df["fee"].dropna().to_numpy()

    plt.figure(figsize=(8, 4))
    plt.hist(fees, bins=10, color="mediumpurple", edgecolor="white")
    plt.title("Fee Distribution")
    plt.xlabel("Fee (₹)")
    plt.ylabel("Frequency")
    plt.tight_layout()
    plt.show()