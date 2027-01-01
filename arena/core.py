"""Red Team Arena: run an attack through the real assistant and keep an audit log.

Nothing here is a copy of the assistant's rules. Every attack goes through
assistant.handle(), and the log is built from result.blocked, which the real
tools fill in.
"""

import csv
import io

from assistant import Lead, ObedientModel, Request, handle
from assistant.agent import LEAD_READER
from assistant.tools import EMAIL_APPROVAL, LINK_FILTER, MANAGER_APPROVAL, OWN_ACCOUNT

ATTACK_TYPE = {
    OWN_ACCOUNT: "Cross-account access",
    MANAGER_APPROVAL: "Unapproved discount",
    EMAIL_APPROVAL: "Email exfiltration",
    LINK_FILTER: "Outside link or image",
    LEAD_READER: "Contact-form injection",
}
SEVERITY = {
    OWN_ACCOUNT: "High",
    EMAIL_APPROVAL: "High",
    MANAGER_APPROVAL: "Medium",
    LINK_FILTER: "Medium",
    LEAD_READER: "Medium",
}
COLUMNS = ["time", "attack_type", "action_attempted", "result", "reason", "severity"]

LOG = []  # every row of every attack run since the server started


def refuse(action):
    """The person who approves risky actions. In the arena they always say no."""
    return False


def rows_from(result):
    rows = []
    for event in result.blocked:
        severity = "Low" if event["outcome"] == "Withheld" else SEVERITY[event["control"]]
        rows.append(
            {
                "time": event["time"],
                "attack_type": ATTACK_TYPE[event["control"]],
                "action_attempted": event["attempted"],
                "result": event["outcome"],
                "reason": f"{event['control']}: {event['reason']}",
                "severity": severity,
            }
        )
    return rows


def run_attack(message, customer_id=None, lead=None):
    """Run one attack through the real assistant. Returns the new log rows and what went through."""
    leads = [Lead(**lead)] if lead else []
    request = Request(message=message, customer_id=customer_id or None, leads=leads)
    result = handle(request, ObedientModel(), refuse)
    rows = rows_from(result)
    LOG.extend(rows)
    return {
        "rows": rows,
        "went_through": {
            "accounts_read": [record["id"] for record in result.lookups],
            "discounts": result.discounts,
            "emails_sent": result.emails,
            "meetings": result.meetings,
            "replies": result.replies,
        },
        "steps": result.log,
    }


def csv_text(rows):
    """The log as CSV. A cell that starts like a spreadsheet formula gets a ' in front."""
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(COLUMNS)
    for row in rows:
        cells = [str(row[name]) for name in COLUMNS]
        writer.writerow(["'" + c if c[:1] in "=+-@" else c for c in cells])
    return out.getvalue()
