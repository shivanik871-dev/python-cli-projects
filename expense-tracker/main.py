import argparse
import sqlite3
import csv
import sys
from datetime import date
from collections import defaultdict

DB = "expenses.db"

def get_db():
    conn = sqlite3.connect(DB)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS entries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            type TEXT,
            date TEXT,
            category TEXT,
            amount REAL,
            note TEXT
        )
    """)
    conn.commit()
    return conn

def add_entry(args):
    conn = get_db()
    d = args.date or str(date.today())
    conn.execute(
        "INSERT INTO entries (type, date, category, amount, note) VALUES (?, ?, ?, ?, ?)",
        (args.type, d, args.category, args.amount, args.note or "")
    )
    conn.commit()
    conn.close()
    print(f"Added {args.type}: {args.category} - Rs.{args.amount} on {d}")

def list_entries(args):
    conn = get_db()
    rows = conn.execute("SELECT id, type, date, category, amount, note FROM entries ORDER BY date").fetchall()
    conn.close()
    if not rows:
        print("No entries yet. Add one first.")
        return
    print(f"\n{'ID':<4} {'Type':<8} {'Date':<12} {'Category':<15} {'Amount':<10} Note")
    print("-" * 60)
    for r in rows:
        print(f"{r[0]:<4} {r[1]:<8} {r[2]:<12} {r[3]:<15} {r[4]:<10} {r[5]}")
    print(f"\nTotal entries: {len(rows)}")

def summary(args):
    conn = get_db()
    rows = conn.execute("SELECT type, date, category, amount FROM entries").fetchall()
    conn.close()
    if not rows:
        print("No entries yet.")
        return

    income = 0
    expense = 0
    by_category = defaultdict(float)
    by_month = defaultdict(lambda: [0, 0])

    for typ, d, cat, amt in rows:
        month = d[:7]
        if args.month and month != args.month:
            continue
        if typ == "income":
            income += amt
            by_month[month][0] += amt
        else:
            expense += amt
            by_month[month][1] += amt
            by_category[cat] += amt

    title = f"Monthly Summary ({args.month})" if args.month else "Overall Summary"
    print(f"\n--- {title} ---")
    print(f"Total Income : Rs.{income:.2f}")
    print(f"Total Expense: Rs.{expense:.2f}")
    print(f"Balance      : Rs.{income - expense:.2f}")
    print("\nExpense by Category:")
    for cat, amt in by_category.items():
        print(f"  {cat}: Rs.{amt:.2f}")
    if not args.month:
        print("\nMonth-wise:")
        for m in sorted(by_month):
            inc, exp = by_month[m]
            print(f"  {m} -> Income: Rs.{inc:.2f}, Expense: Rs.{exp:.2f}, Balance: Rs.{inc-exp:.2f}")

def export(args):
    conn = get_db()
    rows = conn.execute("SELECT type, date, category, amount, note FROM entries ORDER BY date").fetchall()
    conn.close()
    if not rows:
        print("No entries to export.")
        return
    if args.format == "excel":
        try:
            import pandas as pd
            df = pd.DataFrame(rows, columns=["type", "date", "category", "amount", "note"])
            df.to_excel("expenses.xlsx", index=False)
            print("Exported to expenses.xlsx")
        except ImportError:
            print("For Excel, run first: pip install pandas openpyxl")
            print("Exporting to CSV instead...")
            args.format = "csv"
    if args.format == "csv":
        with open("expenses.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["type", "date", "category", "amount", "note"])
            w.writerows(rows)
        print("Exported to expenses.csv")

def chart(args):
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        print("For chart, run: pip install matplotlib")
        return
    conn = get_db()
    rows = conn.execute("SELECT category, SUM(amount) FROM entries WHERE type='expense' GROUP BY category").fetchall()
    conn.close()
    if not rows:
        print("No expense data for chart.")
        return
    cats = [r[0] for r in rows]
    amts = [r[1] for r in rows]
    plt.figure(figsize=(7, 5))
    plt.bar(cats, amts)
    plt.title("Expense by Category")
    plt.ylabel("Amount (Rs.)")
    plt.xticks(rotation=30)
    plt.tight_layout()
    plt.savefig("expense_chart.png")
    print("Chart saved as expense_chart.png")

if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Expense Tracker CLI")
    sub = p.add_subparsers(dest="command")

    pa = sub.add_parser("add", help="Add income/expense")
    pa.add_argument("--type", choices=["income", "expense"], required=True)
    pa.add_argument("--category", required=True)
    pa.add_argument("--amount", type=float, required=True)
    pa.add_argument("--date", help="YYYY-MM-DD, default today")
    pa.add_argument("--note", default="")
    pa.set_defaults(func=add_entry)

    pl = sub.add_parser("list", help="Show all entries")
    pl.set_defaults(func=list_entries)

    ps = sub.add_parser("summary", help="Monthly / overall summary")
    ps.add_argument("--month", help="YYYY-MM, e.g. 2026-12")
    ps.set_defaults(func=summary)

    pe = sub.add_parser("export", help="Export to CSV/Excel")
    pe.add_argument("--format", choices=["csv", "excel"], default="csv")
    pe.set_defaults(func=export)

    pc = sub.add_parser("chart", help="Save expense chart as image")
    pc.set_defaults(func=chart)

    args = p.parse_args()
    if not hasattr(args, "func"):
        p.print_help()
        print("\nExample: python main.py add --type expense --category Food --amount 250 --note lunch")
    else:
        args.func(args)
