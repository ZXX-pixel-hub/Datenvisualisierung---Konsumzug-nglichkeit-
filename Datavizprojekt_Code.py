import matplotlib.pyplot as plt
import pandas as pd
from io import StringIO

# --- 1) Räumliche Erreichbarkeit ---
data = """Bundesland,Supermarkt_Discounter,Hausarzt,Apotheke,Grundschule,OeV_Haltestelle,Einwohner_je_km2
Berlin,98,97,94,95,100,4214
Hamburg,95,96,89,94,100,2506
Bremen,95,94,90,94,100,1631
Nordrhein-Westfalen,83,81,74,81,97,532
Saarland,65,73,66,63,98,386
Baden-Württemberg,77,79,69,84,97,316
Hessen,77,79,71,77,96,303
Sachsen,74,75,66,68,95,221
Rheinland-Pfalz,61,68,57,69,92,210
Bayern,70,72,62,65,84,190
Schleswig-Holstein,71,68,58,65,92,187
Niedersachsen,69,67,58,64,88,171
Thüringen,67,66,58,62,90,131
Sachsen-Anhalt,70,71,61,64,89,107
Brandenburg,66,63,54,57,89,87
Mecklenburg-Vorpommern,67,65,56,57,77,70
Westdeutsche_Bundeslaender,75,76,67,75,93,274
Ostdeutsche_Bundeslaender_inkl_Berlin,76,75,68,70,92,150
Deutschland,76,76,67,74,93,236
"""
raeumliche_erreichbarkeit = pd.read_csv(StringIO(data))

# --- 2) Einkommen ---
data_einkommen = """Bundesland,Euro_pro_Kopf,Kaufkraft_Index,Wachstumsrate_%
Bayern,33402,109.3,2.0
Hamburg,32856,107.5,1.7
Baden-Wuerttemberg,32461,106.2,1.9
Hessen,31348,102.6,1.9
Schleswig-Holstein,30655,100.3,1.9
Rheinland-Pfalz,30103,98.5,1.9
Nordrhein-Westfalen,29774,97.4,1.7
Niedersachsen,29522,96.6,2.0
Brandenburg,29033,95.0,2.0
Berlin,28889,94.5,1.5
Saarland,28095,91.9,1.3
Sachsen,27734,90.8,1.9
Thueringen,27504,90.0,1.8
Sachsen-Anhalt,27390,89.6,1.8
Mecklenburg-Vorpommern,27344,89.5,2.2
Bremen,27076,88.6,1.5
Deutschland,30555,100.0,1.9
"""
Einkommen = pd.read_csv(StringIO(data_einkommen))

# --- 3) Einzelhandelsdichte ---
data_einzelhandelsdichte = """FederalState,NumberOfGroceryStores,StoresPer1000People
Baden-Württemberg,3564,0.32
Bayern,5259,0.40
Berlin,1067,0.29
Brandenburg,1013,0.41
Bremen,225,0.32
Hamburg,537,0.30
Hessen,2268,0.36
Mecklenburg-Vorpommern,794,0.50
Niedersachsen,3093,0.39
Nordrhein-Westfalen,5704,0.32
Rheinland-Pfalz,1427,0.35
Saarland,343,0.34
Sachsen,1598,0.39
Sachsen-Anhalt,1041,0.47
Schleswig-Holstein,1138,0.39
Thüringen,865,0.41
"""
Einzelhandelsdichte = pd.read_csv(StringIO(data_einzelhandelsdichte))
Einzelhandelsdichte = Einzelhandelsdichte.rename(columns={"FederalState": "Bundesland"})

# --- Bundesland-Namen vereinheitlichen ---
name_map = {
    "Baden-Wuerttemberg": "Baden-Württemberg",
    "Thueringen": "Thüringen",
}

def clean_state_names(s: pd.Series) -> pd.Series:
    return s.astype(str).str.strip().replace(name_map)

raeumliche_erreichbarkeit["Bundesland"] = clean_state_names(raeumliche_erreichbarkeit["Bundesland"])
Einkommen["Bundesland"] = clean_state_names(Einkommen["Bundesland"])
Einzelhandelsdichte["Bundesland"] = clean_state_names(Einzelhandelsdichte["Bundesland"])

# Optional: Aggregatzeilen raus (für Bundesländer-Vergleich)
agg_rows = ["Deutschland", "Westdeutsche_Bundeslaender", "Ostdeutsche_Bundeslaender_inkl_Berlin"]
raeumliche_erreichbarkeit_clean = raeumliche_erreichbarkeit[~raeumliche_erreichbarkeit["Bundesland"].isin(agg_rows)].copy()
Einkommen_clean = Einkommen[~Einkommen["Bundesland"].isin(agg_rows)].copy()
Einzelhandelsdichte_clean = Einzelhandelsdichte.copy()

# --- Merge ---
df_gesamt = (raeumliche_erreichbarkeit_clean
             .merge(Einkommen_clean, on="Bundesland", how="left")
             .merge(Einzelhandelsdichte_clean, on="Bundesland", how="left"))

print(df_gesamt.head())
print("Shape:", df_gesamt.shape)

# Speichern
df_gesamt.to_csv("dataset_konsumzugaenglichkeit_gesamt.csv", index=False)
print("✅ CSV gespeichert: dataset_konsumzugaenglichkeit_gesamt.csv")




df_gesamt = pd.read_csv("dataset_konsumzugaenglichkeit_gesamt.csv")


#Balkendiagram stores per 1000 people nach Bundesland
plt.figure(figsize=(10,6))
plt.bar(df_gesamt["Bundesland"], df_gesamt["StoresPer1000People"])
plt.xticks(rotation=45, ha="right")
plt.ylabel("Stores per 1,000 people")
plt.title("Konsumzugänglichkeit nach Bundesland")
plt.grid(False)
plt.tight_layout()
plt.show()


#Einkommen vs Erreichbarkeit
plt.figure(figsize=(8,6))
plt.scatter(df_gesamt["StoresPer1000People"], df_gesamt["Euro_pro_Kopf"])

for _, row in df_gesamt.iterrows():
    plt.text(
        row["StoresPer1000People"] + 0.002,
        row["Euro_pro_Kopf"] + 50,
        row["Bundesland"],
        fontsize=8
    )

plt.xlabel("Stores per 1,000 people")
plt.ylabel("Income per capita (€)")
plt.title("Income vs Konsumzugänglichkeit")
plt.grid(False)
plt.tight_layout()
plt.show()


#Densität vs Erreichbarkeit
BENCHMARK = 0.40

plt.figure(figsize=(8,6))
plt.scatter(df_gesamt["Einwohner_je_km2"], df_gesamt["StoresPer1000People"])

for _, row in df_gesamt.iterrows():
    plt.annotate(
        row["Bundesland"],
        (row["Einwohner_je_km2"], row["StoresPer1000People"]),
        textcoords="offset points",
        xytext=(5,5),
        fontsize=8
    )

plt.axhline(BENCHMARK, color="red", linestyle="--", label="German average (≈ 0.40)")
plt.xlabel("Population density (people per km²)")
plt.ylabel("Stores per 1,000 people")
plt.title("Population density and grocery access")
plt.legend()
plt.grid(False)
plt.tight_layout()
plt.show()



