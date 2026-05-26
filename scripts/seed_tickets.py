#!/usr/bin/env python3
"""Seed sample tickets for demos."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv

load_dotenv(ROOT / ".env")

from src.ticket_service import TicketService  # noqa: E402

SAMPLES = [
    {
        "title": "Cannot access file share after AD password change",
        "description": "User changed password yesterday. Mapped drive Z: shows access denied. Kerberos ticket refresh attempted.",
        "category": "Account / AD",
        "priority": "High",
        "requester_sam": "jsmith",
        "server_name": "SRV-FILE-01",
    },
    {
        "title": "Install monitoring agent on production SQL server",
        "description": "Need Datadog agent on SRV-SQL-PROD-02 for new compliance audit.",
        "category": "Server / Infrastructure",
        "priority": "Medium",
        "requester_sam": "rpatel",
        "server_name": "SRV-SQL-PROD-02",
    },
    {
        "title": "Re-enable disabled account for returning employee",
        "description": "HR confirmed return date. Need AD account unlocked and MFA re-enrolled.",
        "category": "Account / AD",
        "priority": "Medium",
        "requester_sam": "alee",
        "server_name": None,
    },
]


def main() -> None:
    db = ROOT / "data" / "tickets.db"
    svc = TicketService(db)
    for item in SAMPLES:
        try:
            t = svc.create_ticket(**item)
            print(f"Created ticket #{t['id']}: {t['title']}")
        except ValueError as exc:
            print(f"Skip: {exc}")


if __name__ == "__main__":
    main()
