from __future__ import annotations

import secrets
from typing import Any

import httpx

from .config import PixSettings


class InterPixClient:
    def __init__(self, settings: PixSettings) -> None:
        self.settings = settings
        self.settings.validate()

    async def _auth_headers(self) -> dict[str, str]:
        token = await self._fetch_token()
        return {"Authorization": f"Bearer {token}"}

    async def _fetch_token(self) -> str:
        data = {
            "client_id": self.settings.client_id,
            "client_secret": self.settings.client_secret,
            "grant_type": "client_credentials",
            "scope": "pix.write pix.read cob.write cob.read",
        }

        async with httpx.AsyncClient(cert=self._cert_tuple()) as client:
            response = await client.post(
                f"{self.settings.base_url}/oauth/v2/token",
                data=data,
                headers={"Content-Type": "application/x-www-form-urlencoded"},
            )
            response.raise_for_status()
            payload = response.json()
            return payload.get("access_token", "")

    async def create_charge(
        self,
        amount: float,
        payer_name: str | None = None,
        payer_tax_id: str | None = None,
        description: str | None = None,
    ) -> dict[str, Any]:
        txid = secrets.token_urlsafe(10)
        payload: dict[str, Any] = {
            "calendario": {"expiracao": self.settings.default_expiration_seconds},
            "valor": {"original": f"{amount:.2f}"},
            "chave": self.settings.pix_key,
        }

        if payer_name and payer_tax_id:
            payload["devedor"] = {"nome": payer_name, "cpf": payer_tax_id}
        if description:
            payload["solicitacaoPagador"] = description

        headers = await self._auth_headers()
        async with httpx.AsyncClient(cert=self._cert_tuple()) as client:
            response = await client.put(
                f"{self.settings.base_url}/pix/v2/cob/{txid}",
                headers=headers,
                json=payload,
            )
            response.raise_for_status()
            return response.json() | {"txid": txid}

    async def get_qrcode(self, txid: str) -> dict[str, Any]:
        headers = await self._auth_headers()
        async with httpx.AsyncClient(cert=self._cert_tuple()) as client:
            response = await client.get(
                f"{self.settings.base_url}/pix/v2/cob/{txid}/qrcode",
                headers=headers,
            )
            response.raise_for_status()
            return response.json()

    async def get_charge_status(self, txid: str) -> dict[str, Any]:
        headers = await self._auth_headers()
        async with httpx.AsyncClient(cert=self._cert_tuple()) as client:
            response = await client.get(
                f"{self.settings.base_url}/pix/v2/cob/{txid}", headers=headers
            )
            response.raise_for_status()
            return response.json()

    def _cert_tuple(self) -> tuple[str, str | None]:
        return (self.settings.certificate_path, self.settings.certificate_password)
