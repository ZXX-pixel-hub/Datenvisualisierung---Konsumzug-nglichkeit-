import pandas as pd
import matplotlib.pyplot as plt

def read_inkar_csv(path):
    df = pd.read_csv(path, sep=";", encoding="utf-8-sig")  # INKAR often uses ; and BOM
    df.columns = df.columns.str.strip()                    # removes spaces
    return df

nah = pd.read_csv(r"C:\Users\Mary-Joyce\Downloads\Tabelle Nahversorgung.csv", sep=None, engine="python")
area = pd.read_csv(r"C:\Users\Mary-Joyce\Downloads\Tabelle Bodenfläche Bayern.csv", sep=None, engine="python")
pop = pd.read_csv(r"C:\Users\Mary-Joyce\Downloads\Tabelle Bevölkerung Bayern.csv", sep=None, engine="python")
kauf = pd.read_csv(r"C:\Users\Mary-Joyce\Downloads\Einzelhandelsrelevante Kaufkraft.csv", sep=None, engine="python")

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

df["typ"] = df["Raumeinheit"].apply(
    lambda x: "Urban" if x in kreisfreie_staedte else "Rural"
)

# =========================
# 5. Nordbayern
# =========================
nordbayern_codes = {
    9161, 9162, 9163, 9164, 9165, 9166, 9167, 9168, 9169,
    9561, 9562, 9563, 9564, 9565, 9566, 9567,
    9761, 9762, 9763, 9764, 9765, 9766
}

df = df[df["Kennziffer"].astype(int).isin(nordbayern_codes)]

# =========================
# 6. Grafiken
# =========================

# 1️⃣ Accès aux commerces (graphique clé)
plt.figure()
df.boxplot(column="nahversorgung", by="typ")
plt.title("Accès aux supermarchés / discounters\nUrbain vs rural (Nordbayern)")
plt.suptitle("")
plt.ylabel("Nahversorgung")
plt.show()

# 2️⃣ Densité pop vs accès
plt.figure()
for t, sub in df.groupby("typ"):
    plt.scatter(sub["bevoelkerungsdichte"], sub["nahversorgung"], label=t)

plt.xlabel("Densité de population (hab/km²)")
plt.ylabel("Accès aux commerces")
plt.title("Densité de population et accès aux commerces")
plt.legend()
plt.show()

# 3️⃣ Pouvoir d’achat (contexte)
plt.figure()
df.groupby("typ")["kaufkraft"].median().plot(kind="bar")
plt.title("Pouvoir d’achat – médiane\nUrbain vs rural")
plt.ylabel("Kaufkraft")
plt.show()

