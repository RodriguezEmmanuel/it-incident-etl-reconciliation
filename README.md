# IT Incident ETL & SQL Reconciliation Pipeline



Pipeline automatizado de limpieza, cruce relacional y conciliación de datos desarrollado en Python y SQL. Este ejercicio replica el flujo de auditoría aplicado en la gestión real de bitácoras de soporte técnico e inventario de infraestructura (+150 equipos) para preparar registros operativos antes de su migración hacia un sistema centralizado o CRM.



## Problema de negocio que resuelve

Al consolidar bitácoras de incidencias y catálogos capturados manualmente antes de una migración, suelen presentarse cuatro fallas críticas que comprometen la integridad del sistema destino:

1. Duplicidad de registros: Folios capturados más de una vez por doble registro operativo.

2. Inconsistencias de formato: Nombres de usuarios o departamentos con mayúsculas/minúsculas mezcladas, espacios extra, acentos faltantes y teléfonos con extensiones o guiones.

3. Registros incompletos: Incidencias marcadas como Solucionadas sin firma de conformidad o sin fecha de cierre, o marcadas como No solucionadas sin documentar el motivo.

4. Registros huérfanos: Reportes asignados a usuarios que no existen en el catálogo maestro del sistema destino.



## Arquitectura y flujo del proceso



1. Extracción y Deduplicación (Python / Pandas)

   - Lectura de data/raw/tickets_raw.csv y data/raw/users_catalog.csv.

   - Detección y aislamiento de folios duplicados (ticket_id) sin eliminar evidencia, registrando el motivo exacto de rechazo.



2. Normalización y Estandarización (Python / Unicodedata / Regex)

   - Limpieza de espacios en blanco, remoción de caracteres diacríticos (acentos) y estandarización a formato Título (Title Case).

   - Extracción y validación de los 10 dígitos efectivos en números telefónicos departamentales mediante expresiones regulares.



3. Cruce Relacional y Auditoría de Reglas (SQL / SQLite)

   - Carga en memoria (sqlite3) para ejecutar un LEFT JOIN entre las bitácoras limpias (tickets) y el catálogo maestro (users), asegurando la integridad referencial (user_id).

   - Aplicación de reglas de control de calidad mediante CASE WHEN para validar firmas de conformidad, fechas de resolución y motivos de no solución.



4. Conciliación Matemática y Trazabilidad

   - Separación automática de salidas en data/processed/:

     * tickets_clean_ready.csv: Registros 100% válidos y normalizados listos para importación.

     * reconciliation_errors.csv: Log consolidado con todos los registros rechazados (duplicados, huérfanos e incompletos) y su diagnóstico.

     * reconciliation_summary.txt: Reporte de cuadre numérico (Registros de entrada == Válidos + Rechazados) para garantizar cero pérdida de información.



## Estructura del repositorio



it-incident-etl-reconciliation/

├── data/

│   ├── raw/

│   │   ├── tickets_raw.csv              # Bitácora simulada con errores típicos de captura

│   │   └── users_catalog.csv            # Catálogo maestro de usuarios y áreas

│   └── processed/

│       ├── tickets_clean_ready.csv      # Salida limpia lista para migración

│       ├── reconciliation_errors.csv    # Registros aislados para corrección manual

│       └── reconciliation_summary.txt   # Reporte final de cuadre e integridad

├── .gitignore

├── generate_mock_data.py                # Generador de datasets ficticios de prueba

├── etl_reconciliation.py                # Pipeline principal ETL y auditoría SQL

└── README.md



## Cómo ejecutar el proyecto



1. Clonar el repositorio y entrar al directorio:

   git clone https://github.com/RodriguezEmmanuel/it-incident-etl-reconciliation.git

   cd it-incident-etl-reconciliation



2. Crear y activar un entorno virtual e instalar pandas:

   python -m venv .venv

   # En Windows:

   .venv\Scripts\activate

   # En Linux/macOS:

   source .venv/bin/activate



   pip install pandas



3. Generar los datos de prueba y ejecutar el pipeline de conciliación:

   python generate_mock_data.py

   python etl_reconciliation.py