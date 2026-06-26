"""MCP tools exposing the SyncroMSP REST API."""

from __future__ import annotations

from typing import Any

from mcp.server.fastmcp import FastMCP

from .client import SyncroClient, SyncroError

mcp = FastMCP("syncromsp")


async def _call(method: str, path: str, **kwargs: Any) -> Any:
    """Open a short-lived client and run one request.

    A new client per call keeps the server stateless and avoids holding
    connections open between MCP requests, which can be sparse.
    """
    async with SyncroClient() as client:
        try:
            return await client.request(method, path, **kwargs)
        except SyncroError as e:
            return {"error": str(e), "status": e.status, "payload": e.payload}


# ---------------------------------------------------------------------------
# Customers
# ---------------------------------------------------------------------------

@mcp.tool()
async def list_customers(
    query: str | None = None,
    page: int = 1,
    per_page: int = 25,
) -> Any:
    """List customers, optionally filtered by a free-text query.

    `query` matches against business name, contact name, email, and phone.
    """
    return await _call(
        "GET",
        "/customers",
        params={"query": query, "page": page, "per_page": per_page},
    )


@mcp.tool()
async def get_customer(customer_id: int) -> Any:
    """Fetch a single customer by id."""
    return await _call("GET", f"/customers/{customer_id}")


@mcp.tool()
async def create_customer(
    business_name: str | None = None,
    firstname: str | None = None,
    lastname: str | None = None,
    email: str | None = None,
    phone: str | None = None,
    mobile: str | None = None,
    address: str | None = None,
    city: str | None = None,
    state: str | None = None,
    zip: str | None = None,
    notes: str | None = None,
) -> Any:
    """Create a customer. Provide either `business_name` or first/last name."""
    return await _call(
        "POST",
        "/customers",
        json={
            "business_name": business_name,
            "firstname": firstname,
            "lastname": lastname,
            "email": email,
            "phone": phone,
            "mobile": mobile,
            "address": address,
            "city": city,
            "state": state,
            "zip": zip,
            "notes": notes,
        },
    )


@mcp.tool()
async def update_customer(
    customer_id: int,
    business_name: str | None = None,
    firstname: str | None = None,
    lastname: str | None = None,
    email: str | None = None,
    phone: str | None = None,
    mobile: str | None = None,
    address: str | None = None,
    city: str | None = None,
    state: str | None = None,
    zip: str | None = None,
    notes: str | None = None,
) -> Any:
    """Update a customer. Only fields you pass are changed."""
    return await _call(
        "PUT",
        f"/customers/{customer_id}",
        json={
            "business_name": business_name,
            "firstname": firstname,
            "lastname": lastname,
            "email": email,
            "phone": phone,
            "mobile": mobile,
            "address": address,
            "city": city,
            "state": state,
            "zip": zip,
            "notes": notes,
        },
    )


# ---------------------------------------------------------------------------
# Contacts
# ---------------------------------------------------------------------------

@mcp.tool()
async def list_contacts(
    customer_id: int | None = None,
    query: str | None = None,
    page: int = 1,
    per_page: int = 25,
) -> Any:
    """List contacts. Filter by customer or free-text query."""
    return await _call(
        "GET",
        "/contacts",
        params={
            "customer_id": customer_id,
            "query": query,
            "page": page,
            "per_page": per_page,
        },
    )


@mcp.tool()
async def create_contact(
    customer_id: int,
    name: str,
    email: str | None = None,
    phone: str | None = None,
    mobile: str | None = None,
    notes: str | None = None,
) -> Any:
    """Create a contact attached to a customer."""
    return await _call(
        "POST",
        "/contacts",
        json={
            "customer_id": customer_id,
            "name": name,
            "email": email,
            "phone": phone,
            "mobile": mobile,
            "notes": notes,
        },
    )


# ---------------------------------------------------------------------------
# Tickets
# ---------------------------------------------------------------------------

@mcp.tool()
async def list_tickets(
    status: str | None = None,
    customer_id: int | None = None,
    user_id: int | None = None,
    query: str | None = None,
    page: int = 1,
    per_page: int = 25,
) -> Any:
    """List tickets. `status` is e.g. 'New', 'In Progress', 'Resolved'.

    `user_id` filters to the assigned tech.
    """
    return await _call(
        "GET",
        "/tickets",
        params={
            "status": status,
            "customer_id": customer_id,
            "user_id": user_id,
            "query": query,
            "page": page,
            "per_page": per_page,
        },
    )


@mcp.tool()
async def get_ticket(ticket_id: int) -> Any:
    """Fetch a single ticket, including comments."""
    return await _call("GET", f"/tickets/{ticket_id}")


@mcp.tool()
async def create_ticket(
    customer_id: int,
    subject: str,
    problem_type: str | None = None,
    status: str | None = None,
    priority: str | None = None,
    user_id: int | None = None,
    asset_id: int | None = None,
    initial_issue: str | None = None,
) -> Any:
    """Create a ticket for a customer.

    `initial_issue` is set as the first (private) comment on the ticket.
    """
    return await _call(
        "POST",
        "/tickets",
        json={
            "customer_id": customer_id,
            "subject": subject,
            "problem_type": problem_type,
            "status": status,
            "priority": priority,
            "user_id": user_id,
            "asset_id": asset_id,
            "comments_attributes": (
                [{"subject": "Initial Issue", "body": initial_issue, "hidden": True}]
                if initial_issue
                else None
            ),
        },
    )


@mcp.tool()
async def update_ticket(
    ticket_id: int,
    subject: str | None = None,
    status: str | None = None,
    priority: str | None = None,
    problem_type: str | None = None,
    user_id: int | None = None,
) -> Any:
    """Update a ticket. Pass only the fields you want to change."""
    return await _call(
        "PUT",
        f"/tickets/{ticket_id}",
        json={
            "subject": subject,
            "status": status,
            "priority": priority,
            "problem_type": problem_type,
            "user_id": user_id,
        },
    )


@mcp.tool()
async def add_ticket_comment(
    ticket_id: int,
    body: str,
    subject: str = "Comment",
    hidden: bool = True,
    do_not_email: bool = True,
) -> Any:
    """Add a comment to a ticket.

    Defaults are conservative: `hidden=True` keeps the note tech-only and
    `do_not_email=True` avoids notifying the customer. Set both False to send
    a public, customer-visible reply.
    """
    return await _call(
        "POST",
        f"/tickets/{ticket_id}/comment",
        json={
            "subject": subject,
            "body": body,
            "hidden": hidden,
            "do_not_email": do_not_email,
        },
    )


# ---------------------------------------------------------------------------
# Assets
# ---------------------------------------------------------------------------

@mcp.tool()
async def list_assets(
    customer_id: int | None = None,
    query: str | None = None,
    asset_type: str | None = None,
    page: int = 1,
    per_page: int = 25,
) -> Any:
    """List assets. Filter by customer, type, or free-text query."""
    return await _call(
        "GET",
        "/customer_assets",
        params={
            "customer_id": customer_id,
            "query": query,
            "asset_type": asset_type,
            "page": page,
            "per_page": per_page,
        },
    )


@mcp.tool()
async def get_asset(asset_id: int) -> Any:
    """Fetch a single customer asset by id."""
    return await _call("GET", f"/customer_assets/{asset_id}")


@mcp.tool()
async def create_asset(
    name: str,
    customer_id: int | None = None,
    asset_type_name: str | None = None,
    asset_type_id: int | None = None,
    asset_serial: str | None = None,
    properties: dict[str, Any] | None = None,
) -> Any:
    """Create a customer asset.

    `name` is the only required field. Specify the asset type either by
    `asset_type_name` (e.g. "Laptop") or `asset_type_id`. `properties` is a
    free-form dict of custom-field values keyed by their field name.
    """
    return await _call(
        "POST",
        "/customer_assets",
        json={
            "name": name,
            "customer_id": customer_id,
            "asset_type_name": asset_type_name,
            "asset_type_id": asset_type_id,
            "asset_serial": asset_serial,
            "properties": properties,
        },
    )


# ---------------------------------------------------------------------------
# Invoices
# ---------------------------------------------------------------------------

@mcp.tool()
async def list_invoices(
    customer_id: int | None = None,
    query: str | None = None,
    since_date: str | None = None,
    page: int = 1,
    per_page: int = 25,
) -> Any:
    """List invoices. `since_date` is ISO `YYYY-MM-DD`."""
    return await _call(
        "GET",
        "/invoices",
        params={
            "customer_id": customer_id,
            "query": query,
            "since_date": since_date,
            "page": page,
            "per_page": per_page,
        },
    )


@mcp.tool()
async def get_invoice(invoice_id: int) -> Any:
    """Fetch a single invoice by id."""
    return await _call("GET", f"/invoices/{invoice_id}")


# ---------------------------------------------------------------------------
# RMM alerts
# ---------------------------------------------------------------------------

@mcp.tool()
async def list_rmm_alerts(
    status: str | None = None,
    customer_id: int | None = None,
    page: int = 1,
    per_page: int = 25,
) -> Any:
    """List RMM alerts. `status` is typically 'active' or 'resolved'."""
    return await _call(
        "GET",
        "/rmm_alerts",
        params={
            "status": status,
            "customer_id": customer_id,
            "page": page,
            "per_page": per_page,
        },
    )


@mcp.tool()
async def mute_rmm_alert(alert_id: int) -> Any:
    """Mute (suppress further notifications for) an RMM alert."""
    return await _call("POST", f"/rmm_alerts/{alert_id}/mute")


@mcp.tool()
async def resolve_rmm_alert(alert_id: int) -> Any:
    """Clear (resolve) an RMM alert.

    Syncro does not expose a separate 'resolve' action; clearing the alert is
    done by deleting it. The alert is removed from the active list.
    """
    return await _call("DELETE", f"/rmm_alerts/{alert_id}")
