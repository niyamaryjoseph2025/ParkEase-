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
    """
    Convert a list of closed Transactions to a DataFrame.
    
    Filters out active transactions and converts to pandas DataFrame
    with computed columns for analysis.
    
    Args:
        transactions: List of Transaction objects
    
    Returns:
        DataFrame with columns: fee, duration_minutes, entry_time, exit_time, hour_of_day
    """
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
    Generate comprehensive usage statistics from parking transactions.
    
    Analyzes completed (closed) transactions to compute key metrics:
    - Total number of parking sessions
    - Total revenue collected
    - Average and maximum fees charged
    - Average duration of parking sessions
    - Busiest parking slot
    
    Uses NumPy for efficient computation on large datasets.
    
    Args:
        transactions: List of Transaction objects (active and closed)
    
    Returns:
        Dictionary with keys:
            - total_sessions: Number of completed transactions
            - total_revenue: Sum of all fees collected
            - avg_fee: Mean fee per session
            - max_fee: Highest fee charged
            - avg_duration_min: Mean parking duration in minutes
            - busiest_slot: Slot with most usage
        
        Returns message dict if no completed transactions exist.
    """
    df = _to_df(transactions)
    if df.empty:
        return {"message": "No completed transactions yet."}

    fees      = df["fee"].dropna().to_numpy()
    durations = df["duration_minutes"].dropna().to_numpy()

    closed = df[df["exit_time"] != ""]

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
    """
    Display bar chart of total revenue generated per slot.
    
    Creates a horizontal bar chart showing which parking slots
    have generated the most revenue over time.
    
    Chart features:
    - X-axis: Revenue amount in Rupees
    - Y-axis: Slot identifiers
    - Color: Steel blue with white edges
    - Sorted in descending order of revenue
    
    Args:
        transactions: List of Transaction objects
    
    Returns:
        None. Displays chart using matplotlib.
        Prints message if no transactions available.
    """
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
    """
    Display bar chart of parking entries by hour of day.
    
    Creates a histogram showing parking lot usage patterns
    across all 24 hours, helping identify peak parking times.
    
    Chart features:
    - X-axis: Hour of day (0-23)
    - Y-axis: Number of vehicle entries
    - Color: Dark orange with white edges
    - Shows all 24 hours with zero-fill for inactive periods
    
    Args:
        transactions: List of Transaction objects
    
    Returns:
        None. Displays chart using matplotlib.
        Prints message if no transactions available.
    """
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