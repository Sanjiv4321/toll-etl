import pandas as pd
import pdfplumber

MONTHS = pd.date_range("2023-04-01", periods=10, freq="MS").strftime("%Y-%m-%d")


def to_number(value):
    value = value.replace(",", "").strip()
    try:
        return float(value)
    except ValueError:
        return None


rows, skipped = [], []

with pdfplumber.open("data/fastag.pdf") as pdf:
    for page_no, page in enumerate(pdf.pages, start=1):
        before = len(rows)
        for table in page.extract_tables():
            for row in table:
                cells = [(c or "").replace("\n", " ").strip() for c in row]
                if len(cells) != 22 or cells[0] == "Fee Plaza Name" or not any(cells[2:]):
                    skipped.append((page_no, len(cells), cells[:4]))
                    continue
                for i, month in enumerate(MONTHS):
                    rows.append({
                        "plaza": cells[0], "state": cells[1], "month": month,
                        "txn_count": to_number(cells[2 + 2 * i]),
                        "amount": to_number(cells[3 + 2 * i]),
                        "page": page_no,
                    })
        print(f"Page {page_no}: {(len(rows) - before) // 10} plazas")

df = pd.DataFrame(rows)
df.to_csv("data/toll_clean.csv", index=False)

print("\nRows:", len(df))
print("Plazas:", len(df[["plaza", "state"]].drop_duplicates()))
print("States:", sorted(df["state"].unique()))
print("Missing values:\n", df[["txn_count", "amount"]].isna().sum())
print("Duplicate rows:", df.duplicated(["plaza", "state", "month"]).sum())
print("Monthly totals:\n", df.groupby("month")[["txn_count", "amount"]].sum())
print("Skipped rows:", len(skipped))
for item in skipped:
    print(item)