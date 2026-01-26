import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

BASE = Path(r"C:\Users\Mary-Joyce\Documents\Datenvisualisierung\Datenvisualisierung---Konsumzug-nglichkeit-")

def read_inkar(name):
    df = pd.read_csv(BASE / name, sep=";", encoding="utf-8-sig", dtype={"Kennziffer": "string"})
    df.columns = df.columns.str.strip().str.replace("\ufeff", "")
    return df

nah  = read_inkar("Tabelle Nahversorgung.csv")
area = read_inkar("Tabelle Bodenfläche Bayern.csv")
pop  = read_inkar("Tabelle Bevölkerung Bayern.csv")
kauf = read_inkar("Einzelhandelsrelevante Kaufkraft.csv")

# =========================
# 1. Bereinigung
# =========================
def clean_value(col):
    return (
        col.astype(str)
        .str.replace(".", "", regex=False)
        .str.replace(",", ".", regex=False)
        .astype(float)
    )

nah["nahversorgung"] = clean_value(nah["Nahversorgung Supermarkt/Discounter"])
area["area_km2"] = clean_value(area["Bodenfläche gesamt qkm"])
pop["population"] = clean_value(pop["Bevölkerung (mit BBSR-Zensuskorrekturen)"])
kauf["kaufkraft"] = clean_value(kauf["Einzelhandelsrelevante Kaufkraft"])


# =========================
# 2. Merge
# =========================
df = (
    kauf[["Kennziffer", "Raumeinheit", "kaufkraft"]]
    .merge(pop[["Kennziffer", "population"]], on="Kennziffer")
    .merge(area[["Kennziffer", "area_km2"]], on="Kennziffer")
    .merge(nah[["Kennziffer", "nahversorgung"]], on="Kennziffer")
)
 
# Clean Kennziffer as identifier
df["Kennziffer_str"] = df["Kennziffer"].astype("string").str.strip().str.replace(r"\.0$", "", regex=True).str.zfill(5)

# Keep only Nordbayern (Oberfranken 094, Mittelfranken 095, Unterfranken 096)
df = df[df["Kennziffer_str"].str.startswith(("094", "095", "096"))].copy()
print(df[["Kennziffer_str", "Raumeinheit"]].head(10).to_string(index=False))

# =========================
# 3. Berechnung Bevoelkerungsdichte
# =========================
df["bevoelkerungsdichte"] = df["population"] / df["area_km2"]

# =========================
# 4. Land vs Stadt
# =========================
kreisfreie_staedte = {
    "Nürnberg", "Fürth", "Erlangen",
    "Würzburg", "Bamberg", "Bayreuth",
    "Aschaffenburg", "Schweinfurt",
    "Coburg", "Hof", "Weiden i.d.OPf",
    "Amberg", "Ansbach"
}

df["typ"] = df["Raumeinheit"].astype(str).apply(lambda x: "Urban" if ", Stadt" in x or "Landeshauptstadt" in x else "Rural")

# =========================
# 5. Grafiken
# =========================
df_nb = df.copy()
# 1️-Access to shops (key graph)
if df_nb.empty:
    raise ValueError("df_nb is empty — something emptied it after filtering (should not happen).")
if df_nb["typ"].nunique() < 2:
    raise ValueError("Only one typ category present; cannot compare Urban vs Rural.")

fig, ax = plt.subplots()
df_nb.boxplot(column="nahversorgung", by="typ", ax=ax)
fig.suptitle("")  # remove automatic grouped title
ax.set_title("Nahversorgung – Urban vs Rural (Nordbayern)")
ax.set_ylabel("Nahversorgung")
plt.show()


# 2️- Bevölkerungsdichte vs Nahversorgung
plt.figure()
for t, sub in df.groupby("typ"):
    plt.scatter(sub["bevoelkerungsdichte"], sub["nahversorgung"], label=t)

plt.xlabel("Bevölkerungsdichte (pop/km²)")
plt.ylabel("Zugang zu Geschäften")
plt.title("Bevölkerungsdichte und Nahversorgung")
plt.legend()
plt.show()

# 3️- Einzelhandelsrelevante Kaufkraft (Kontext)
plt.figure()
df.groupby("typ")["kaufkraft"].median().plot(kind="bar")
plt.title("Einzelhandelsrelevantekaufkraft – Median\nStädtisch vs Ländlich")
plt.ylabel("Kaufkraft")
plt.show()

