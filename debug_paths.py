from pathlib import Path   
import pandas as pd

BASE = Path(r"C:\Users\Mary-Joyce\Documents\Datenvisualisierung")

print(">>> BASE:", BASE)
print(">>> BASE exists:", BASE.exists())

files = {
    "kauf": BASE / "Einzelhandelsrelevante Kaufkraft.csv",
    "pop":  BASE / "Tabelle Bevölkerung Bayern.csv",
    "area": BASE / "Tabelle Bodenfläche Bayern.csv",
    "nah":  BASE / "Tabelle Nahversorgung.csv",
}

for k, p in files.items():
    print(f">>> {k}: {p.name} | exists={p.exists()}")

# Read kaufkraft and show exact headers
kauf_path = files["kauf"]
df = pd.read_csv(kauf_path, sep=";", encoding="utf-8-sig")
df.columns = df.columns.str.strip().str.replace("\ufeff", "")

print(">>> kauf columns:", df.columns.tolist())
print(">>> first 3 rows:\n", df.head(3).to_string(index=False))
