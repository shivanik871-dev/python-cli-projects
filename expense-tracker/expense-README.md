# Expense Tracker CLI

A simple command-line app to track income and expenses.

## Features
- Add income / expense entries (date, category, amount, note)
- Save data in SQLite database (expenses.db)
- View all entries
- Monthly and overall summary with balance
- Expense by category
- Export to CSV / Excel
- Bar chart of expenses by category

## How to Run

### 1. Add Expense
python main.py add --type expense --category Food --amount 250 --note lunch

### 2. Add Income
python main.py add --type income --category Salary --amount 50000 --note "December salary"

### 3. List All Entries
python main.py list

### 4. Summary
python main.py summary

### Monthly Summary
python main.py summary --month 2026-12

### 5. Export
python main.py export --format csv
python main.py export --format excel

### 6. Chart
pip install matplotlib
python main.py chart

## Files Created
- expenses.db - SQLite database
- expenses.csv - Exported CSV
- expenses.xlsx - Exported Excel (if pandas installed)
- expense_chart.png - Bar chart

## Tech Used
- Python, argparse, sqlite3, csv
- matplotlib for charts, pandas for Excel
