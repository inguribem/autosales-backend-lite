from fastapi import APIRouter, Query, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional
from services.invoice_service import get_all_invoices, get_all_invoice_queue, update_invoice, delete_invoice
from services.auth_service import get_current_user

router = APIRouter(prefix="/invoices", tags=["invoices"])
router_queue = APIRouter(prefix="/invoice_queue", tags=["invoice_queue"])


class InvoiceUpdate(BaseModel):
    vin: Optional[str] = None
    vin_partial: Optional[str] = None
    vehicle_make: Optional[str] = None
    vehicle_model: Optional[str] = None
    status: Optional[str] = None
    invoice_total: Optional[float] = None


@router.get("")
def list_invoices(status: str = Query(None)):
    return get_all_invoices(status=status)


@router.patch("/{invoice_id}")
def patch_invoice(invoice_id: int, body: InvoiceUpdate, user: dict = Depends(get_current_user)):
    result = update_invoice(invoice_id, body.model_dump(exclude_none=True), changed_by=user.get("email"))
    if result is None:
        raise HTTPException(status_code=404, detail="Invoice not found")
    return result


@router.delete("/{invoice_id}")
def delete_invoice_route(invoice_id: int, _user: dict = Depends(get_current_user)):
    result = delete_invoice(invoice_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Invoice not found")
    return result


@router.get("/queue")
def list_invoice_queue_nested(status: str = Query(None)):
    return get_all_invoice_queue(status=status)


@router_queue.get("")
def list_invoice_queue(status: str = Query(None)):
    return get_all_invoice_queue(status=status)
