import pandas as pd
import unicodedata #caractes unicode (acentos,tilde,etc)
import re #Exprexiones regualres
import sqlite3
import os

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
#impriendo lista de duplicados
print("\n--- Tabla de duplicados")
print(df_duplicates[["ticket_id", "reported_by", "rejection_reason"]])


#***********************************
#LIMPIEZA DEL LA INFORMACION
#***********************************

def clean_text(text):
    """Quita espacios extra, elimina acentos y estandariza a formato Título."""
    if pd.isna(text):
        return None
    text = str(text).strip()
    # Separa cada letra de su acento (NFD) y descarta los acentos ('Mn')
    text = ''.join(c for c in unicodedata.normalize('NFD', text) if unicodedata.category(c) != 'Mn')
    return text.title()

def clean_phone(phone):
    """Elimina letras, espacios o guiones y conserva los últimos 10 dígitos."""
    if pd.isna(phone):
        return None
    digits = re.sub(r'\D', '', str(phone))
    return digits[-10:] if len(digits) >= 10 else digits

# Limpieza a la bitácora de reportes
df_clean["user_norm"] = df_clean["reported_by"].apply(clean_text)
df_clean["dept_norm"] = df_clean["department"].apply(clean_text)
df_clean["phone_clean"] = df_clean["dept_phone"].apply(clean_phone)
df_clean["signoff_norm"] = df_clean["user_signoff"].apply(clean_text)

# Aplicamos exactamente la misma normalización al catálogo de usuarios para poder cruzarlos
df_users["user_norm"] = df_users["full_name"].apply(clean_text)

# Imprimimos para comprobar cómo quedaron
print("\n--- Resultados de Normalización ---")
print(df_clean[["ticket_id", "user_norm", "dept_norm", "phone_clean", "signoff_norm"]])

#***********************************
#CRUCE Y AUDITORÍA CON SQL (SQLITE)
#***********************************

# 1. Creamos una base de datos SQLite temporal en memoria RAM y cargamos las tablas
conn = sqlite3.connect(":memory:")
df_clean.to_sql("tickets", conn, index=False, if_exists="replace")
df_users.to_sql("users", conn, index=False, if_exists="replace")

# 2. Consulta SQL: Cruza reportes con catálogo (LEFT JOIN) y valida reglas de cierre
audit_query = """
SELECT 
    t.ticket_id,
    t.reported_at,
    u.user_id,
    t.user_norm AS reported_by,
    COALESCE(u.department, t.dept_norm) AS official_department,
    t.phone_clean AS dept_phone,
    t.reported_issue,
    t.detected_issue,
    t.resolution,
    t.resolved_at,
    t.resolution_status,
    t.unresolved_reason,
    t.signoff_norm AS user_signoff,
    t.assigned_technician,
    CASE 
        WHEN u.user_id IS NULL 
            THEN 'Error de relación: Usuario no existe en catálogo destino'
        WHEN t.resolution_status = 'Solucionado' AND (t.signoff_norm != 'Si' OR t.resolved_at IS NULL) 
            THEN 'Registro incompleto: Solucionado sin firma o sin fecha de cierre'
        WHEN t.resolution_status = 'No solucionado' AND t.unresolved_reason IS NULL 
            THEN 'Registro incompleto: No solucionado sin motivo documentado'
        ELSE 'VALIDO'
    END AS audit_status
FROM tickets t
LEFT JOIN users u ON t.user_norm = u.user_norm
"""

df_audited = pd.read_sql_query(audit_query, conn)
conn.close()

#***********************************
#SEPARACIÓN DE SALIDAS Y CONCILIACIÓN
#***********************************
os.makedirs("data/processed", exist_ok=True)

# 1. Separamos los 100% válidos (quitando la columna auxiliar audit_status)
df_valid = df_audited[df_audited["audit_status"] == "VALIDO"].drop(columns=["audit_status"])

# 2. Separamos los que fallaron las reglas SQL y renombramos la columna de error
df_sql_errors = df_audited[df_audited["audit_status"] != "VALIDO"].rename(
    columns={"audit_status": "rejection_reason"}
)

# 3. Unimos los duplicados del Paso 2 con los errores del Paso 4 en un solo log
df_all_errors = pd.concat([
    df_duplicates[["ticket_id", "reported_by", "rejection_reason"]],
    df_sql_errors[["ticket_id", "reported_by", "rejection_reason"]]
], ignore_index=True)

# 4. Guardamos los CSV finales en data/processed/
df_valid.to_csv("data/processed/tickets_clean_ready.csv", index=False, encoding="utf-8")
df_all_errors.to_csv("data/processed/reconciliation_errors.csv", index=False, encoding="utf-8")

# 5. Verificación matemática (Cuadre)
total_valid = len(df_valid)
total_rejected = len(df_all_errors)
is_balanced = (total_input == (total_valid + total_rejected))

summary = f"""
====================================================
REPORTE DE CONCILIACIÓN DE DATOS (SICAS -> CRM)
====================================================
1. Total de registros leídos (Origen):      {total_input}
2. Registros limpios listos para migrar:    {total_valid}
3. Registros enviados a revisión/limpieza:  {total_rejected}
   - Duplicados detectados:                 {len(df_duplicates)}
   - Incompletos o sin relación en destino: {len(df_sql_errors)}
----------------------------------------------------
VERIFICACIÓN DE INTEGRIDAD (CUADRE):        {"EXITOSO (100% trazabilidad)" if is_balanced else "ERROR DE CUADRE"}
====================================================
"""

print(summary)
with open("data/processed/reconciliation_summary.txt", "w", encoding="utf-8") as f:
    f.write(summary.strip())
