from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from .ad_connector import ActiveDirectoryConnector
from .database import get_connection, init_db


class TicketService:
    def __init__(self, db_path: Path, ad: ActiveDirectoryConnector | None = None) -> None:
        self.db_path = db_path
        self.ad = ad or ActiveDirectoryConnector()
        init_db(db_path)

    def create_ticket(
        self,
        title: str,
        description: str,
        category: str,
        priority: str,
        requester_sam: str,
        server_name: str | None = None,
        assignee_sam: str | None = None,
    ) -> dict:
        user = self.ad.get_user(requester_sam)
        if not user:
            raise ValueError(f"Requester '{requester_sam}' not found in Active Directory")
        if not user.enabled:
            raise ValueError(f"Account '{requester_sam}' is disabled in AD")

        now = datetime.now(timezone.utc).isoformat()
        with get_connection(self.db_path) as conn:
            cur = conn.execute(
                """
                INSERT INTO tickets (title, description, category, priority, status,
                    requester_sam, assignee_sam, server_name, created_at, updated_at)
                VALUES (?, ?, ?, ?, 'Open', ?, ?, ?, ?, ?)
                """,
                (
                    title,
                    description,
                    category,
                    priority,
                    requester_sam.lower(),
                    assignee_sam.lower() if assignee_sam else None,
                    server_name,
                    now,
                    now,
                ),
            )
            conn.commit()
            ticket_id = cur.lastrowid
        return self.get_ticket(ticket_id)

    def get_ticket(self, ticket_id: int) -> dict:
        with get_connection(self.db_path) as conn:
            row = conn.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
        if not row:
            raise ValueError(f"Ticket {ticket_id} not found")
        return self._enrich(dict(row))

    def list_tickets(self, status: str | None = None) -> list[dict]:
        query = "SELECT * FROM tickets"
        params: tuple = ()
        if status:
            query += " WHERE status = ?"
            params = (status,)
        query += " ORDER BY id DESC"
        with get_connection(self.db_path) as conn:
            rows = conn.execute(query, params).fetchall()
        return [self._enrich(dict(r)) for r in rows]

    def update_status(self, ticket_id: int, status: str) -> dict:
        allowed = {"Open", "In Progress", "Resolved", "Closed"}
        if status not in allowed:
            raise ValueError(f"status must be one of {allowed}")
        now = datetime.now(timezone.utc).isoformat()
        with get_connection(self.db_path) as conn:
            conn.execute(
                "UPDATE tickets SET status = ?, updated_at = ? WHERE id = ?",
                (status, now, ticket_id),
            )
            conn.commit()
        return self.get_ticket(ticket_id)

    def assign_ticket(self, ticket_id: int, assignee_sam: str) -> dict:
        assignee = self.ad.get_user(assignee_sam)
        if not assignee:
            raise ValueError(f"Assignee '{assignee_sam}' not found in AD")
        now = datetime.now(timezone.utc).isoformat()
        with get_connection(self.db_path) as conn:
            conn.execute(
                "UPDATE tickets SET assignee_sam = ?, status = 'In Progress', updated_at = ? WHERE id = ?",
                (assignee_sam.lower(), now, ticket_id),
            )
            conn.commit()
        return self.get_ticket(ticket_id)

    def _enrich(self, ticket: dict) -> dict:
        requester = self.ad.get_user(ticket["requester_sam"])
        assignee = self.ad.get_user(ticket["assignee_sam"]) if ticket.get("assignee_sam") else None
        ticket["requester"] = {
            "sam": requester.sam_account,
            "name": requester.display_name,
            "email": requester.email,
            "department": requester.department,
        } if requester else None
        ticket["assignee"] = {
            "sam": assignee.sam_account,
            "name": assignee.display_name,
        } if assignee else None
        return ticket
