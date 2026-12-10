import tempfile
from pathlib import Path

import database.db as db


def expect_failure(function, *args):

    try:

        function(*args)

    except ValueError as error:

        print("PASS:", error)

    else:

        raise AssertionError(
            "Operation should have failed."
        )


def main():

    with tempfile.TemporaryDirectory() as folder:

        db.DB_PATH = (
            Path(folder) / "test_productcare.db"
        )

        db.initialize_database()

        # Mock result for database testing only

        result = {
            "category": "SUPPORT",
            "status": "PASS",
            "final_response": (
                "Charge the headphones and follow "
                "the pairing instructions."
            ),
            "approval_status": "PENDING",
            "execution_path": [
                "Database Test"
            ]
        }

        # Create enquiry

        enquiry_id = db.save_enquiry(
            customer_name="Demo Customer",
            customer_email="customer@example.com",
            query="How do I pair my headphones?",
            result=result
        )

        enquiry = db.get_enquiry(enquiry_id)

        assert enquiry["approval_status"] == "PENDING"
        assert enquiry["email_status"] == "NOT_SENT"

        print("PASS: Enquiry created.")

        # Pending enquiry cannot send email

        expect_failure(
            db.claim_email_delivery,
            enquiry_id
        )

        # Human approval

        approved = db.record_decision(
            enquiry_id,
            "APPROVED",
            "Demo Supervisor",
            "Response verified."
        )

        assert approved["approval_status"] == "APPROVED"

        print("PASS: Approval recorded.")

        # Duplicate decision prevented

        expect_failure(
            db.record_decision,
            enquiry_id,
            "REJECTED",
            "Demo Supervisor"
        )

        # Reserve email delivery

        claimed = db.claim_email_delivery(
            enquiry_id
        )

        assert claimed["email_status"] == "SENDING"

        print("PASS: Approved email reserved.")

        # Duplicate delivery prevented

        expect_failure(
            db.claim_email_delivery,
            enquiry_id
        )

        # Simulate successful delivery record

        sent = db.update_email_status(
            enquiry_id,
            "SENT"
        )

        assert sent["email_status"] == "SENT"

        print("PASS: Email status updated.")

        # Test rejection

        rejected_id = db.save_enquiry(
            customer_name="Demo Customer",
            customer_email="customer@example.com",
            query="Test rejection",
            result=result
        )

        rejected = db.record_decision(
            rejected_id,
            "REJECTED",
            "Demo Supervisor",
            "Response requires correction."
        )

        assert rejected["approval_status"] == "REJECTED"

        print("PASS: Rejection recorded.")

        # Rejected enquiry cannot send email

        expect_failure(
            db.claim_email_delivery,
            rejected_id
        )

        print("\nAll database tests passed.")


if __name__ == "__main__":

    main()