from database import get_connection
import traceback
from typing import Optional


def get_all_invoices(status: str = None) -> list[dict]:
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        query = "SELECT * FROM invoices WHERE deleted_at IS NULL"
        params = []

        if status:
            query += " AND status = %s"
            params.append(status)

        query += " ORDER BY id ASC"

        cursor.execute(query, params)
        columns = [desc[0] for desc in cursor.description]
        rows = cursor.fetchall()
        cursor.close()

        return [dict(zip(columns, row)) for row in rows]
    except Exception:
        traceback.print_exc()
        return []
    finally:
        if conn:
            conn.close()


def update_invoice(invoice_id: int, fields: dict, changed_by: Optional[str] = None) -> Optional[dict]:
    ALLOWED = {"vin", "vin_partial", "vehicle_make", "vehicle_model", "status", "invoice_total"}
    updates = {k: v for k, v in fields.items() if k in ALLOWED and v is not None}
    if not updates:
        return None
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        set_clause = ", ".join(f"{col} = %s" for col in updates)
        set_clause += ", updated_at = (NOW() AT TIME ZONE 'America/New_York')"
        values = list(updates.values()) + [invoice_id]
        cursor.execute(
            f"UPDATE invoices SET {set_clause} WHERE id = %s AND deleted_at IS NULL RETURNING *",
            values,
        )
        row = cursor.fetchone()
        conn.commit()
        if row is None:
            return None
        columns = [desc[0] for desc in cursor.description]
        cursor.close()
        if "vin" in updates or "vin_partial" in updates:
            print(
                f"[invoice {invoice_id}] VIN set to vin={updates.get('vin')!r} "
                f"vin_partial={updates.get('vin_partial')!r} by {changed_by or 'unknown'}"
            )
        return dict(zip(columns, row))
    except Exception:
        traceback.print_exc()
        if conn:
            conn.rollback()
        return None
    finally:
        if conn:
            conn.close()


def delete_invoice(invoice_id: int) -> Optional[dict]:
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE invoices SET deleted_at = (NOW() AT TIME ZONE 'America/New_York') "
            "WHERE id = %s AND deleted_at IS NULL RETURNING *",
            [invoice_id],
        )
        row = cursor.fetchone()
        conn.commit()
        if row is None:
            return None
        columns = [desc[0] for desc in cursor.description]
        cursor.close()
        return dict(zip(columns, row))
    except Exception:
        traceback.print_exc()
        if conn:
            conn.rollback()
        return None
    finally:
        if conn:
            conn.close()


def get_all_invoice_queue(status: str = None) -> list[dict]:
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        query = "SELECT * FROM invoice_queue"
        params = []

        if status:
            query += " WHERE status = %s"
            params.append(status)

        query += " ORDER BY id DESC"

        cursor.execute(query, params)
        columns = [desc[0] for desc in cursor.description]
        rows = cursor.fetchall()
        cursor.close()

        return [dict(zip(columns, row)) for row in rows]
    except Exception:
        traceback.print_exc()
        return []
    finally:
        if conn:
            conn.close()
