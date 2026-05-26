from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, flash, redirect, render_template, request, url_for

from src.ad_connector import ActiveDirectoryConnector
from src.ticket_service import TicketService

load_dotenv()

BASE = Path(__file__).resolve().parent
DB_PATH = Path(os.getenv("DATABASE_PATH", BASE / "data" / "tickets.db"))

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET", "dev-it-service-desk")

ad = ActiveDirectoryConnector()
tickets = TicketService(DB_PATH, ad)


@app.route("/")
def index():
    status_filter = request.args.get("status")
    all_tickets = tickets.list_tickets(status=status_filter or None)
    stats = {
        "total": len(tickets.list_tickets()),
        "open": len(tickets.list_tickets(status="Open")),
        "in_progress": len(tickets.list_tickets(status="In Progress")),
        "resolved": len(tickets.list_tickets(status="Resolved")),
    }
    return render_template(
        "index.html",
        tickets=all_tickets,
        stats=stats,
        status_filter=status_filter,
    )


@app.route("/tickets/new", methods=["GET", "POST"])
def new_ticket():
    users = ad.list_users()
    if request.method == "POST":
        try:
            ticket = tickets.create_ticket(
                title=request.form["title"],
                description=request.form["description"],
                category=request.form["category"],
                priority=request.form["priority"],
                requester_sam=request.form["requester_sam"],
                server_name=request.form.get("server_name") or None,
            )
            flash(f"Ticket #{ticket['id']} created.", "success")
            return redirect(url_for("ticket_detail", ticket_id=ticket["id"]))
        except ValueError as exc:
            flash(str(exc), "error")
    return render_template("new_ticket.html", users=users)


@app.route("/tickets/<int:ticket_id>")
def ticket_detail(ticket_id: int):
    ticket = tickets.get_ticket(ticket_id)
    it_staff = ad.users_in_group("IT-Engineering")
    return render_template("ticket_detail.html", ticket=ticket, it_staff=it_staff)


@app.route("/tickets/<int:ticket_id>/status", methods=["POST"])
def update_status(ticket_id: int):
    try:
        tickets.update_status(ticket_id, request.form["status"])
        flash("Status updated.", "success")
    except ValueError as exc:
        flash(str(exc), "error")
    return redirect(url_for("ticket_detail", ticket_id=ticket_id))


@app.route("/tickets/<int:ticket_id>/assign", methods=["POST"])
def assign_ticket(ticket_id: int):
    try:
        tickets.assign_ticket(ticket_id, request.form["assignee_sam"])
        flash("Ticket assigned.", "success")
    except ValueError as exc:
        flash(str(exc), "error")
    return redirect(url_for("ticket_detail", ticket_id=ticket_id))


@app.route("/directory")
def directory():
    users = ad.list_users()
    return render_template("directory.html", users=users)


if __name__ == "__main__":
    port = int(os.getenv("FLASK_PORT", "5001"))
    app.run(debug=True, port=port)
