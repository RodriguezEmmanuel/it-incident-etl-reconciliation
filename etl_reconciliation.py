import pandas as pd

#Leer los archivos CSV
df_users = pd.read_csv("data/raw/users_catalog.csv")
df_raw = pd.read_csv("data/raw/tickets_raw.csv")

#Contador de filas Entrada
total_input = len(df_raw)
print(f"Total de registros leidos: {total_input}")

#Ver las primeras filas
print(df_raw[["ticket_id", "reported_by", "resolution_status"]])

# DETECTAR DUPLICADOS / ELIMINAR DUPLICADOS

#Copia del DF raw
df_clean = df_raw.copy()

#Captura de filas que tienen id repetido
df_duplicates = df_clean[df_clean.duplicated(subset=["ticket_id"], keep="first")].copy()
df_duplicates["rejection_reason"] = "Folio de reporte duplicado"

#Eliminacion de datos duplicados en la df_clean
df_clean = df_clean.drop_duplicates(subset=["ticket_id"], keep="first")

#Comprobacion
print("\n--- Resultados de Duplicacion")
print(f"Duplicados aislados: {len(df_duplicates)}")
print(f"Registros unicos restantes: {len(df_clean)}")
print("\n--- Tabla de duplicados")
print(df_duplicates[["ticket_id", "reported_by", "rejection_reason"]])
