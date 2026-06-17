from __future__ import annotations

from copy import deepcopy
from typing import Any


PRIORITY_RANK = {"P0": 0, "P1": 1, "P2": 2, "P3": 3}
ROUTABLE_STATUSES = {"New", "Queued"}


def format_wait_time(wait_minutes: int) -> str:
    hours, minutes = divmod(wait_minutes, 60)
    if hours and minutes:
        return f"{hours}h {minutes}m"
    if hours:
        return f"{hours}h"
    return f"{minutes}m"


def engineer_utilization(engineer: dict[str, Any]) -> float:
    capacity = max(int(engineer.get("capacity", 0)), 1)
    return int(engineer.get("current_load", 0)) / capacity


def ticket_matches_engineer(ticket: dict[str, Any], engineer: dict[str, Any]) -> bool:
    return ticket.get("category") in engineer.get("specialties", [])


def eligible_engineers(
    ticket: dict[str, Any], engineers: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    return [
        engineer
        for engineer in engineers
        if ticket_matches_engineer(ticket, engineer)
        and int(engineer.get("current_load", 0)) < int(engineer.get("capacity", 0))
    ]


def sorted_routing_candidates(tickets: list[dict[str, Any]]) -> list[dict[str, Any]]:
    candidates = [
        ticket
        for ticket in tickets
        if not ticket.get("assigned_engineer")
        and ticket.get("status") in ROUTABLE_STATUSES
    ]
    return sorted(
        candidates,
        key=lambda ticket: (
            PRIORITY_RANK.get(ticket.get("priority", "P3"), 99),
            -int(ticket.get("wait_minutes", 0)),
        ),
    )


def route_next_ticket(
    tickets: list[dict[str, Any]], engineers: list[dict[str, Any]]
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, Any] | None, str]:
    """Assign the next eligible ticket by priority, wait time, skill, and capacity."""
    updated_tickets = deepcopy(tickets)
    updated_engineers = deepcopy(engineers)
    blocked_skills: list[str] = []

    for ticket in sorted_routing_candidates(updated_tickets):
        matches = eligible_engineers(ticket, updated_engineers)
        if not matches:
            blocked_skills.append(ticket["category"])
            continue

        assigned_engineer = min(
            matches,
            key=lambda engineer: (engineer_utilization(engineer), engineer["current_load"]),
        )
        assigned_engineer["current_load"] += 1
        ticket["assigned_engineer"] = assigned_engineer["name"]
        ticket["status"] = "In Progress"

        reason = (
            f"Assigned {ticket['ticket_id']} to {assigned_engineer['name']} because "
            f"{ticket['priority']} tickets are routed before lower priorities, "
            f"the ticket has waited {format_wait_time(ticket['wait_minutes'])}, "
            f"and {assigned_engineer['name']} owns {ticket['category']} capacity."
        )
        return updated_tickets, updated_engineers, ticket, reason

    if blocked_skills:
        unique_skills = ", ".join(sorted(set(blocked_skills)))
        reason = f"No eligible engineer currently has open capacity for: {unique_skills}."
    else:
        reason = "No unassigned routable tickets are waiting in the queue."

    return updated_tickets, updated_engineers, None, reason
