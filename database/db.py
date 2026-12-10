import os
import json
import uuid
import sqlite3

from pathlib import Path
from datetime import datetime, timezone
from contextlib import contextmanager

from dotenv import load_dotenv

load_dotenv()


DB_PATH = Path(
    os.getenv(
        "DATABASE_PATH",
        "./database/productcare.db"
    )
)


def current_time():

    return datetime.now(timezone.utc).isoformat()


@contextmanager
def get_connection():

    DB_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    connection = sqlite3.connect(
        str(DB_PATH),
        timeout=30
    )

    connection.row_factory = sqlite3.Row

    try:

        yield connection

        connection.commit()

    except Exception:

        connection.rollback()

        raise

    finally:

        connection.close()


# Initialize database

def initialize_database():

    with get_connection() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS enquiries (

                enquiry_id TEXT PRIMARY KEY,

                customer_name TEXT NOT NULL,

                customer_email TEXT NOT NULL,

                query TEXT NOT NULL,

                category TEXT NOT NULL,

                ai_status TEXT NOT NULL
                    CHECK (
                        ai_status IN ('PASS', 'ESCALATE')
                    ),

                final_response TEXT NOT NULL,

                workflow_result TEXT NOT NULL,

                approval_status TEXT NOT NULL
                    DEFAULT 'PENDING'
                    CHECK (
                        approval_status IN (
                            'PENDING',
                            'APPROVED',
                            'REJECTED'
                        )
                    ),

                reviewer_name TEXT,

                reviewer_comments TEXT,

                reviewed_at TEXT,

                email_status TEXT NOT NULL
                    DEFAULT 'NOT_SENT'
                    CHECK (
                        email_status IN (
                            'NOT_SENT',
                            'SENDING',
                            'SENT',
                            'FAILED'
                        )
                    ),

                email_sent_at TEXT,

                created_at TEXT NOT NULL
            )
        """)

    print("ProductCare database initialized.")


# Save enquiry and AI workflow results

def save_enquiry(
    customer_name,
    customer_email,
    query,
    result
):

    enquiry_id = str(uuid.uuid4())

    with get_connection() as connection:

        connection.execute("""
            INSERT INTO enquiries (
                enquiry_id,
                customer_name,
                customer_email,
                query,
                category,
                ai_status,
                final_response,
                workflow_result,
                approval_status,
                email_status,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            enquiry_id,
            customer_name,
            customer_email,
            query,
            result["category"],
            result["status"],
            result["final_response"],
            json.dumps(
                result,
                ensure_ascii=False
            ),
            "PENDING",
            "NOT_SENT",
            current_time()
        ))

    return enquiry_id


# Convert database row into dictionary

def serialize_enquiry(row):

    if row is None:
        return None

    enquiry = dict(row)

    enquiry["workflow_result"] = json.loads(
        enquiry["workflow_result"]
    )

    return enquiry


# Retrieve one enquiry

def get_enquiry(enquiry_id):

    with get_connection() as connection:

        row = connection.execute("""
            SELECT *
            FROM enquiries
            WHERE enquiry_id = ?
        """, (
            enquiry_id,
        )).fetchone()

    return serialize_enquiry(row)


# Retrieve all enquiries

def get_all_enquiries():

    with get_connection() as connection:

        rows = connection.execute("""
            SELECT *
            FROM enquiries
            ORDER BY created_at DESC
        """).fetchall()

    return [
        serialize_enquiry(row)
        for row in rows
    ]


# Retrieve pending enquiries

def get_pending_enquiries():

    with get_connection() as connection:

        rows = connection.execute("""
            SELECT *
            FROM enquiries
            WHERE approval_status = 'PENDING'
            ORDER BY created_at ASC
        """).fetchall()

    return [
        serialize_enquiry(row)
        for row in rows
    ]


# Record human approval or rejection

def record_decision(
    enquiry_id,
    decision,
    reviewer_name,
    reviewer_comments=""
):

    decision = decision.strip().upper()

    reviewer_name = reviewer_name.strip()

    if decision not in [
        "APPROVED",
        "REJECTED"
    ]:

        raise ValueError(
            "Invalid approval decision."
        )

    if not reviewer_name:

        raise ValueError(
            "Reviewer name is required."
        )

    with get_connection() as connection:

        cursor = connection.execute("""
            UPDATE enquiries
            SET
                approval_status = ?,
                reviewer_name = ?,
                reviewer_comments = ?,
                reviewed_at = ?
            WHERE enquiry_id = ?
              AND approval_status = 'PENDING'
        """, (
            decision,
            reviewer_name,
            reviewer_comments,
            current_time(),
            enquiry_id
        ))

        if cursor.rowcount != 1:

            raise ValueError(
                "Enquiry not found or already reviewed."
            )

    return get_enquiry(enquiry_id)


# Reserve an approved enquiry for email delivery

def claim_email_delivery(enquiry_id):

    with get_connection() as connection:

        cursor = connection.execute("""
            UPDATE enquiries
            SET email_status = 'SENDING'
            WHERE enquiry_id = ?
              AND approval_status = 'APPROVED'
              AND email_status IN (
                  'NOT_SENT',
                  'FAILED'
              )
        """, (
            enquiry_id,
        ))

        if cursor.rowcount != 1:

            raise ValueError(
                "Enquiry is not eligible for email delivery."
            )

    return get_enquiry(enquiry_id)


# Record email delivery result

def update_email_status(enquiry_id, status):

    status = status.strip().upper()

    if status not in ["SENT", "FAILED"]:

        raise ValueError(
            "Invalid email delivery status."
        )

    sent_at = (
        current_time()
        if status == "SENT"
        else None
    )

    with get_connection() as connection:

        cursor = connection.execute("""
            UPDATE enquiries
            SET
                email_status = ?,
                email_sent_at = ?
            WHERE enquiry_id = ?
              AND approval_status = 'APPROVED'
              AND email_status = 'SENDING'
        """, (
            status,
            sent_at,
            enquiry_id
        ))

        if cursor.rowcount != 1:

            raise ValueError(
                "No active email delivery found."
            )

    return get_enquiry(enquiry_id)


if __name__ == "__main__":

    initialize_database()