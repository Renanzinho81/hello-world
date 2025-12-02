from __future__ import annotations

from typing import Any

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from .config import PixSettings
from .inter_client import InterPixClient

app = FastAPI(title="Inter Pix QR Code Demo")
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")


@app.get("/", response_class=HTMLResponse)
async def index(request: Request) -> HTMLResponse:
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/api/charges")
async def create_charge(payload: dict[str, Any]) -> dict[str, Any]:
    try:
        amount = float(payload["amount"])
    except (KeyError, TypeError, ValueError) as exc:  # pragma: no cover - simple guard
        raise HTTPException(status_code=400, detail="Invalid amount") from exc

    payer_name = payload.get("payerName")
    payer_tax_id = payload.get("payerTaxId")
    description = payload.get("description")

    client = InterPixClient(PixSettings.from_env())
    charge = await client.create_charge(amount, payer_name, payer_tax_id, description)
    qrcode = await client.get_qrcode(charge["txid"])

    return {
        "txid": charge["txid"],
        "status": charge.get("status"),
        "location": charge.get("location"),
        "qrCodeImage": qrcode.get("imagemQrcode"),
        "qrCodeText": qrcode.get("qrcode"),
    }


@app.get("/api/charges/{txid}")
async def get_charge(txid: str) -> dict[str, Any]:
    client = InterPixClient(PixSettings.from_env())
    status = await client.get_charge_status(txid)
    return status
