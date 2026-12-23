import pandas as pd

percorso = r"C:\Users\pietr\Desktop\Corso data analyst\Progetto finale\1798014864_Anno_2025_CostiComunaliRUab.csv"

df = pd.read_csv(
    percorso,
    sep=";",
    decimal=",",
    thousands=".",
    skiprows=2,
    usecols=range(14)
)

print(df.head())
print(df.shape)
print(df.dtypes)

print(df.head(10).to_string(index=False))

# 1. Controllo valori mancanti
print("\n--- VALORI NULLI ---")
print(df.isnull().sum())


righe_nan = df[df.isnull().sum(axis=1) > 3]

print("\n--- RIGHE CON PIU' DI 2 NAN ---")
print("Numero di righe:", len(righe_nan))
print(righe_nan.to_string(index=False))

print("Numero di righe con più di 3 NaN:", len(righe_nan))

# Eliminazione righe con più di 2 valori mancanti
df = df.drop(righe_nan.index)

print("Righe eliminate:", len(righe_nan))
print("Righe rimanenti:", len(df))

# 2. Controllo righe duplicate
print("\n--- RIGHE DUPLICATE ---")
print("Numero righe duplicate:", df.duplicated().sum())

colonne_costi = [
    "CRTab", "CTSab", "CRDab", "CTRab",
    "CSLab", "CCab", "CKab", "Altri costi", "CTOTab"
]

# Conteggio dei valori negativi
print("\n--- COSTI NEGATIVI ---")
print((df[colonne_costi] < 0).sum())

# Conteggio degli zeri
print("\n--- COSTI UGUALI A ZERO ---")
print((df[colonne_costi] == 0).sum())

# Individuazione righe con almeno un costo negativo
costi_negativi = df[df[colonne_costi].lt(0).any(axis=1)]

print("\n--- RIGHE CON COSTI NEGATIVI ---")
print("Numero righe:", len(costi_negativi))
print(costi_negativi.to_string(index=False))

print("\n--- STATISTICHE DEI COSTI ---")
print(df[colonne_costi].describe().round(2))

# 20 Comuni con costo totale pro capite più alto
top_costi = df.nlargest(20, "CTOTab")

print("\n--- TOP 20 COSTI TOTALI ---")
print(top_costi.to_string(index=False))

# Individuazione outlier tramite IQR
Q1 = df["CTOTab"].quantile(0.25)
Q3 = df["CTOTab"].quantile(0.75)

IQR = Q3 - Q1

limite_superiore = Q3 + 1.5 * IQR

outlier = df[df["CTOTab"] > limite_superiore]

print("\n--- OUTLIER CTOTab ---")
print("Limite superiore:", round(limite_superiore, 2))
print("Numero di outlier:", len(outlier))
print(outlier.sort_values("CTOTab", ascending=False).to_string(index=False))

import sqlite3

# 1. Conversione delle colonne numeriche
colonne_numeriche = [
    "Numero di comuni",
    "Pop.(abitanti)",
    "CRTab",
    "CTSab",
    "CRDab",
    "CTRab",
    "CSLab",
    "CCab",
    "CKab",
    "Altri costi",
    "CTOTab"
]

for colonna in colonne_numeriche:
    df[colonna] = pd.to_numeric(df[colonna], errors="coerce")


# 2. Creazione del database SQLite
percorso_db = r"C:\Users\pietr\Desktop\Corso data analyst\Progetto finale\ispra_2025.db"

conn = sqlite3.connect(percorso_db)


# 3. Importazione del DataFrame nella tabella SQLite
df.to_sql(
    "costi_comunali",
    conn,
    if_exists="replace",
    index=False
)


# 4. Verifica dell'importazione
risultato = pd.read_sql_query(
    "SELECT COUNT(*) AS numero_righe FROM costi_comunali",
    conn
)

print("\n--- VERIFICA DATABASE ---")
print(risultato)

# QUERY 1 - Visualizzazione dei primi 10 Comuni

query = """
SELECT *
FROM costi_comunali
LIMIT 10;
"""

risultato = pd.read_sql_query(query, conn)

print("\n--- PRIMI 10 COMUNI ---")
print(risultato.to_string(index=False))


# QUERY 2 - Top 20 Comuni per costo pro capite

query = """
SELECT
    "Comune o Aggregazione",
    Provincia,
    "Pop.(abitanti)",
    CTOTab
FROM costi_comunali
ORDER BY CTOTab DESC
LIMIT 20;
"""

risultato = pd.read_sql_query(query, conn)

print("\n--- TOP 20 COSTI PRO CAPITE ---")
print(risultato.to_string(index=False))

# QUERY 3 - Costo medio per provincia

query3 = """
SELECT
    Provincia,
    COUNT(*) AS Numero_comuni,
    ROUND(AVG(CTOTab), 2) AS Costo_medio,
    ROUND(MIN(CTOTab), 2) AS Costo_minimo,
    ROUND(MAX(CTOTab), 2) AS Costo_massimo
FROM costi_comunali
GROUP BY Provincia
ORDER BY Costo_medio DESC;
"""

risultato3 = pd.read_sql_query(query3, conn)

print("\n--- COSTO MEDIO PER PROVINCIA ---")
print(risultato3.to_string(index=False))

# QUERY 4 - Incidenza delle componenti sul costo totale

query4 = """
SELECT
    Provincia,

    ROUND(AVG(CRTab), 2) AS Media_CRTab,
    ROUND(AVG(CTSab), 2) AS Media_CTSab,
    ROUND(AVG(CRDab), 2) AS Media_CRDab,
    ROUND(AVG(CTRab), 2) AS Media_CTRab,
    ROUND(AVG(CSLab), 2) AS Media_CSLab,
    ROUND(AVG(CCab), 2) AS Media_CCab,
    ROUND(AVG(CKab), 2) AS Media_CKab,

    ROUND(AVG(CTOTab), 2) AS Costo_totale_medio

FROM costi_comunali
GROUP BY Provincia
ORDER BY Costo_totale_medio DESC;
"""

risultato4 = pd.read_sql_query(query4, conn)

print("\n--- COMPONENTI DI COSTO PER PROVINCIA ---")
print(risultato4.to_string(index=False))

# QUERY 5 - Incidenza percentuale componenti per provincia

query5 = """
SELECT
    Provincia,

    ROUND(AVG(CRTab) / AVG(CTOTab) * 100, 2)
        AS Incidenza_CRTab,

    ROUND(AVG(CTSab) / AVG(CTOTab) * 100, 2)
        AS Incidenza_CTSab,

    ROUND(AVG(CRDab) / AVG(CTOTab) * 100, 2)
        AS Incidenza_CRDab,

    ROUND(AVG(CTRab) / AVG(CTOTab) * 100, 2)
        AS Incidenza_CTRab,

    ROUND(AVG(CSLab) / AVG(CTOTab) * 100, 2)
        AS Incidenza_CSLab,

    ROUND(AVG(CCab) / AVG(CTOTab) * 100, 2)
        AS Incidenza_CCab,

    ROUND(AVG(CKab) / AVG(CTOTab) * 100, 2)
        AS Incidenza_CKab

FROM costi_comunali
GROUP BY Provincia
ORDER BY AVG(CTOTab) DESC;
"""

risultato5 = pd.read_sql_query(query5, conn)

print("\n--- INCIDENZA PERCENTUALE PER PROVINCIA ---")
print(risultato5.to_string(index=False))

# QUERY 6 - Creazione tabelle permanenti

# Eliminiamo eventuali versioni precedenti
conn.execute("DROP TABLE IF EXISTS costi_medi_provincia")
conn.execute("DROP TABLE IF EXISTS top20_costi")
conn.execute("DROP TABLE IF EXISTS incidenza_componenti")


# TABELLA 1 - Statistiche per provincia
conn.execute("""
CREATE TABLE costi_medi_provincia AS
SELECT
    Provincia,
    COUNT(*) AS Numero_comuni,
    ROUND(AVG(CTOTab), 2) AS Costo_medio,
    ROUND(MIN(CTOTab), 2) AS Costo_minimo,
    ROUND(MAX(CTOTab), 2) AS Costo_massimo
FROM costi_comunali
GROUP BY Provincia
""")


# TABELLA 2 - Top 20 Comuni per costo
conn.execute("""
CREATE TABLE top20_costi AS
SELECT
    "Comune o Aggregazione",
    Provincia,
    "Pop.(abitanti)",
    CTOTab
FROM costi_comunali
ORDER BY CTOTab DESC
LIMIT 20
""")


# TABELLA 3 - Incidenza percentuale componenti
conn.execute("""
CREATE TABLE incidenza_componenti AS
SELECT
    Provincia,
    ROUND(AVG(CRTab) / AVG(CTOTab) * 100, 2) AS Incidenza_CRTab,
    ROUND(AVG(CTSab) / AVG(CTOTab) * 100, 2) AS Incidenza_CTSab,
    ROUND(AVG(CRDab) / AVG(CTOTab) * 100, 2) AS Incidenza_CRDab,
    ROUND(AVG(CTRab) / AVG(CTOTab) * 100, 2) AS Incidenza_CTRab,
    ROUND(AVG(CSLab) / AVG(CTOTab) * 100, 2) AS Incidenza_CSLab,
    ROUND(AVG(CCab) / AVG(CTOTab) * 100, 2) AS Incidenza_CCab,
    ROUND(AVG(CKab) / AVG(CTOTab) * 100, 2) AS Incidenza_CKab
FROM costi_comunali
GROUP BY Provincia
""")


# Salvataggio delle modifiche
conn.commit()


tabelle = pd.read_sql_query("""
SELECT name
FROM sqlite_master
WHERE type = 'table'
ORDER BY name
""", conn)

print(tabelle.to_string(index=False))

conn.execute("DROP TABLE IF EXISTS costi_per_dimensione")

conn.execute("""
CREATE TABLE costi_per_dimensione AS
SELECT
    CASE
        WHEN "Pop.(abitanti)" < 5000 THEN 'Piccoli'
        WHEN "Pop.(abitanti)" <= 20000 THEN 'Medi'
        ELSE 'Grandi'
    END AS Fascia_demografica,

    COUNT(*) AS Numero_comuni,

    ROUND(AVG(CTOTab), 2) AS Costo_medio,

    ROUND(MIN(CTOTab), 2) AS Costo_minimo,

    ROUND(MAX(CTOTab), 2) AS Costo_massimo

FROM costi_comunali
WHERE "Pop.(abitanti)" > 0
GROUP BY Fascia_demografica
ORDER BY Costo_medio DESC
""")

conn.execute("DROP TABLE IF EXISTS costo_totale_provincia")

conn.execute("""
CREATE TABLE costo_totale_provincia AS
SELECT
    Provincia,

    SUM("Pop.(abitanti)") AS Popolazione_totale,

    ROUND(
        SUM(CTOTab * "Pop.(abitanti)"), 2
    ) AS Costo_complessivo_stimato,

    ROUND(
        SUM(CTOTab * "Pop.(abitanti)") /
        SUM("Pop.(abitanti)"), 2
    ) AS Costo_medio_ponderato

FROM costi_comunali

WHERE CTOTab IS NOT NULL
AND "Pop.(abitanti)" > 0

GROUP BY Provincia
ORDER BY Costo_medio_ponderato DESC
""")

conn.commit()

# Verifica delle tabelle create
print("\n--- TABELLE PRESENTI NEL DATABASE ---")

query = """
SELECT
    "Numero di comuni",
    COUNT(*) AS Numero_righe
FROM costi_comunali
GROUP BY "Numero di comuni"
ORDER BY CAST("Numero di comuni" AS INTEGER);
"""

risultato = pd.read_sql_query(query, conn)
print(risultato.to_string(index=False))


# ==========================================
# ESPORTAZIONE TABELLE SQL IN FORMATO CSV
# ==========================================

tabelle_da_esportare = [
    "costi_comunali",
    "costi_medi_provincia",
    "costi_per_dimensione",
    "costo_totale_provincia",
    "incidenza_componenti",
    "top20_costi"
]

for tabella in tabelle_da_esportare:

    dati = pd.read_sql_query(
        f'SELECT * FROM "{tabella}"',
        conn
    )

    percorso_csv = percorso.replace(
        "1798014864_Anno_2025_CostiComunaliRUab.csv",
        f"{tabella}.csv"
    )

    dati.to_csv(
        percorso_csv,
        index=False,
        sep=";",
        decimal=",",
        encoding="utf-8-sig"
    )

    print(f"Esportato: {tabella}.csv")

print("\nEsportazione completata!")

conn.close()