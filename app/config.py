from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass
class PixSettings:
    client_id: str
    client_secret: str
    pix_key: str
    certificate_path: str
    certificate_password: str | None = None
    base_url: str = "https://cdpj.partners.bancointer.com.br"
    default_expiration_seconds: int = 3600

    @classmethod
    def from_env(cls) -> "PixSettings":
        return cls(
            client_id=os.environ.get("INTER_CLIENT_ID", ""),
            client_secret=os.environ.get("INTER_CLIENT_SECRET", ""),
            pix_key=os.environ.get("INTER_PIX_KEY", ""),
            certificate_path=os.environ.get("INTER_CERT_PATH", ""),
            certificate_password=os.environ.get("INTER_CERT_PASSWORD"),
            base_url=os.environ.get(
                "INTER_API_BASE_URL", "https://cdpj.partners.bancointer.com.br"
            ),
            default_expiration_seconds=int(
                os.environ.get("INTER_PIX_EXPIRATION", "3600")
            ),
        )

    def validate(self) -> None:
        missing = [
            name
            for name, value in (
                ("INTER_CLIENT_ID", self.client_id),
                ("INTER_CLIENT_SECRET", self.client_secret),
                ("INTER_PIX_KEY", self.pix_key),
                ("INTER_CERT_PATH", self.certificate_path),
            )
            if not value
        ]
        if missing:
            raise ValueError(
                "Missing required environment variables: " + ", ".join(missing)
            )
