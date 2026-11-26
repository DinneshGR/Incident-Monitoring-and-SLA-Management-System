
from sqlalchemy import text
from database.connection import engine


VALID_TRANSITIONS = {
    "OPEN": ["ACKNOWLEDGED"],
    "ACKNOWLEDGED": ["RESOLVED"],
    "RESOLVED": ["CLOSED"],
    "CLOSED": []
}


def update_incident_status(incident_number, new_status):

    new_status = new_status.upper()

    if new_status not in VALID_TRANSITIONS:
        return "Invalid status"

    with engine.begin() as connection:

        query = text("""
            SELECT incident_id, status
            FROM incidents
            WHERE incident_number = :incident_number
            FOR UPDATE
        """)

        incident = connection.execute(
            query,
            {"incident_number": incident_number}
        ).mappings().first()

        if not incident:
            return "Incident not found"

        current_status = incident["status"].upper()

        if new_status not in VALID_TRANSITIONS[current_status]:
            return (
                f"Invalid transition: "
                f"{current_status} -> {new_status}"
            )

        timestamp_column = {
            "ACKNOWLEDGED": "acknowledged_at",
            "RESOLVED": "resolved_at",
            "CLOSED": "closed_at"
        }[new_status]

        update_query = text(f"""
            UPDATE incidents
            SET status = :new_status,
                {timestamp_column} = CURRENT_TIMESTAMP
            WHERE incident_id = :incident_id
        """)

        connection.execute(
            update_query,
            {
                "new_status": new_status,
                "incident_id": incident["incident_id"]
            }
        )

        return (
            f"SUCCESS: {incident_number} "
            f"{current_status} -> {new_status}"
        )
