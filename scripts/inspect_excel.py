"""Quick script to inspect the 3 O*NET Excel files."""
import openpyxl
import sys

ROOT = "C:/HCMUS/CAREER_PROJECT/agentic-career-recommendation-system"

for fname in ["Occupation Data.xlsx", "Interests.xlsx", "Work Styles.xlsx"]:
    path = f"{ROOT}/{fname}"
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        print(f"\n=== {fname} :: Sheet='{sheet_name}' ===")
        print(f"  Dimensions: {ws.max_row} rows x {ws.max_column} cols")
        for i, row in enumerate(ws.iter_rows(max_row=min(10, ws.max_row), values_only=True)):
            print(f"  Row {i}: {row}")
    wb.close()
    print()
