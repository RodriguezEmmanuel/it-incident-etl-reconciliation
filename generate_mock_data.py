import os
import pandas as pd

os.makedirs("data/raw", exist_ok=True)

# 1. Catálogo maestro de usuarios y áreas (simula el sistema destino tipo CRM/HubSpot)
users_data = [
    {"user_id": "USR-001", "full_name": "Carlos Mendoza Ruiz", "department": "Recursos Humanos", "dept_phone": "5556541010"},
    {"user_id": "USR-002", "full_name": "Laura Elena Torres", "department": "Obras Públicas", "dept_phone": "5556542020"},
    {"user_id": "USR-003", "full_name": "Miguel Ángel Soto", "department": "Tesorería", "dept_phone": "5556543030"},
    {"user_id": "USR-004", "full_name": "Ana Sofía Herrera", "department": "Sistemas y TI", "dept_phone": "5556544040"},
    {"user_id": "USR-005", "full_name": "Jorge Luis Ramírez", "department": "Atención Ciudadana", "dept_phone": "5556545050"},
]
pd.DataFrame(users_data).to_csv("data/raw/users_catalog.csv", index=False, encoding="utf-8")

# 2. Bitácora de reportes (con errores típicos de captura manual)
tickets_data = [
    # Caso 1: Registro limpio
    {
        "ticket_id": "REP-1001",
        "reported_at": "2026-01-10 09:15:00",
        "reported_by": "Carlos Mendoza Ruiz",
        "department": "Recursos Humanos",
        "dept_phone": "55-5654-1010",
        "reported_issue": "No imprime en red",
        "detected_issue": "IP duplicada en impresora departamental",
        "resolution": "Asignación de IP estática y reinicio de cola de impresión",
        "resolved_at": "2026-01-10 10:05:00",
        "resolution_status": "Solucionado",
        "unresolved_reason": None,
        "user_signoff": "Sí",
        "assigned_technician": "Emmanuel Rodríguez"
    },
    # Caso 2: Duplicado exacto por doble captura
    {
        "ticket_id": "REP-1001",
        "reported_at": "2026-01-10 09:15:00",
        "reported_by": "Carlos Mendoza Ruiz",
        "department": "Recursos Humanos",
        "dept_phone": "55-5654-1010",
        "reported_issue": "No imprime en red",
        "detected_issue": "IP duplicada en impresora departamental",
        "resolution": "Asignación de IP estática y reinicio de cola de impresión",
        "resolved_at": "2026-01-10 10:05:00",
        "resolution_status": "Solucionado",
        "unresolved_reason": None,
        "user_signoff": "Sí",
        "assigned_technician": "Emmanuel Rodríguez"
    },
    # Caso 3: Error de formato (espacios, mayúsculas, teléfono con extensión)
    {
        "ticket_id": "REP-1002",
        "reported_at": "2026-01-11 11:30:00",
        "reported_by": "  laura elena torres ",
        "department": "OBRAS PUBLICAS",
        "dept_phone": "Ext. 2020 / 5556542020",
        "reported_issue": "PC muy lenta al iniciar",
        "detected_issue": "Disco duro mecánico al 100% de uso",
        "resolution": "Respaldo y migración a SSD 512GB",
        "resolved_at": "2026-01-12 14:20:00",
        "resolution_status": "Solucionado",
        "unresolved_reason": None,
        "user_signoff": "SI",
        "assigned_technician": "Emmanuel Rodríguez / Técnico 2"
    },
    # Caso 4: No solucionado válido (documenta el porqué)
    {
        "ticket_id": "REP-1003",
        "reported_at": "2026-01-12 13:00:00",
        "reported_by": "Miguel Angel Soto",
        "department": "Tesoreria",
        "dept_phone": "5556543030",
        "reported_issue": "Sin acceso a internet ni sistema interno",
        "detected_issue": "Puerto de red dañado en nodo de pared",
        "resolution": "Pendiente de recableado estructurado",
        "resolved_at": "2026-01-12 13:45:00",
        "resolution_status": "No solucionado",
        "unresolved_reason": "Requiere autorización de mantenimiento para cableado nuevo",
        "user_signoff": "Sí",
        "assigned_technician": "Emmanuel Rodríguez"
    },
    # Caso 5: Incompleto (dice Solucionado, pero no tiene firma ni fecha de solución)
    {
        "ticket_id": "REP-1004",
        "reported_at": "2026-01-13 16:10:00",
        "reported_by": "Ana Sofía Herrera",
        "department": "Sistemas y TI",
        "dept_phone": "5556544040",
        "reported_issue": "Monitor parpadea",
        "detected_issue": "Cable VGA flojo",
        "resolution": "Reemplazo por cable HDMI",
        "resolved_at": None,
        "resolution_status": "Solucionado",
        "unresolved_reason": None,
        "user_signoff": None,
        "assigned_technician": "Técnico 2"
    },
    # Caso 6: Huérfano (el usuario no existe en el catálogo destino)
    {
        "ticket_id": "REP-1005",
        "reported_at": "2026-01-14 10:00:00",
        "reported_by": "Roberto Gómez (Eventual)",
        "department": "Jurídico",
        "dept_phone": "5556549999",
        "reported_issue": "No abre Excel",
        "detected_issue": "Licencia desactivada",
        "resolution": "Reactivación de paquete Office",
        "resolved_at": "2026-01-14 10:30:00",
        "resolution_status": "Solucionado",
        "unresolved_reason": None,
        "user_signoff": "Sí",
        "assigned_technician": "Emmanuel Rodríguez"
    }
]
pd.DataFrame(tickets_data).to_csv("data/raw/tickets_raw.csv", index=False, encoding="utf-8")
print("Datasets generados en data/raw/")
