import os
import logging

from contextlib import asynccontextmanager

import uvicorn

from dotenv import load_dotenv

from fastapi import FastAPI, HTTPException

from api.schemas import (
    EnquiryRequest,
    DecisionRequest,
    EmailStatusRequest
)

from database.db import (
    initialize_database,
    save_enquiry,
    get_enquiry,
    get_all_enquiries,
    get_pending_enquiries,
    record_decision,
    claim_email_delivery,
    update_email_status
)

from workflow.graph import run_workflow

load_dotenv()

logger = logging.getLogger(__name__)


# Initialize application

@asynccontextmanager
async def lifespan(app: FastAPI):

    initialize_database()

    yield


app = FastAPI(
    title="ProductCare-AI",
    description=(
        "Multi-Agent Customer Support and "
        "Escalation System"
    ),
    version="1.0.0",
    lifespan=lifespan
)


# Health check

@app.get("/health")
def health_check():

    return {
        "status": "healthy",
        "application": "ProductCare-AI"
    }


# Submit customer enquiry

@app.post("/enquiries", status_code=201)
def create_enquiry(request: EnquiryRequest):

    query = request.query.strip()

    customer_name = request.customer_name.strip()

    if not query or not customer_name:

        raise HTTPException(
            status_code=400,
            detail="Customer name and query are required."
        )

    try:

        result = run_workflow(query)

        enquiry_id = save_enquiry(
            customer_name=customer_name,
            customer_email=request.customer_email,
            query=query,
            result=result
        )

        return get_enquiry(enquiry_id)

    except Exception:

        logger.exception("Enquiry processing failed.")

        raise HTTPException(
            status_code=500,
            detail="Enquiry processing failed."
        )


# Retrieve all enquiries

@app.get("/enquiries")
def list_enquiries():

    enquiries = get_all_enquiries()

    return {
        "total": len(enquiries),
        "enquiries": enquiries
    }


# Retrieve enquiries awaiting approval

@app.get("/enquiries/pending")
def list_pending_enquiries():

    enquiries = get_pending_enquiries()

    return {
        "total": len(enquiries),
        "enquiries": enquiries
    }


# Retrieve an individual enquiry

@app.get("/enquiries/{enquiry_id}")
def retrieve_enquiry(enquiry_id: str):

    enquiry = get_enquiry(enquiry_id)

    if enquiry is None:

        raise HTTPException(
            status_code=404,
            detail="Enquiry not found."
        )

    return enquiry


# Record human decision

@app.post("/enquiries/{enquiry_id}/decision")
def submit_decision(
    enquiry_id: str,
    request: DecisionRequest
):

    enquiry = get_enquiry(enquiry_id)

    if enquiry is None:

        raise HTTPException(
            status_code=404,
            detail="Enquiry not found."
        )

    if not request.reviewer_name.strip():

        raise HTTPException(
            status_code=400,
            detail="Reviewer name is required."
        )

    try:

        result = record_decision(
            enquiry_id=enquiry_id,
            decision=request.decision,
            reviewer_name=request.reviewer_name,
            reviewer_comments=request.reviewer_comments
        )

        return {
            "message": "Human decision recorded.",
            "enquiry_id": enquiry_id,
            "approval_status": result["approval_status"],
            "release_ready": (
                result["approval_status"] == "APPROVED"
                and result["email_status"] == "NOT_SENT"
            ),
            "enquiry": result
        }

    except ValueError as error:

        raise HTTPException(
            status_code=409,
            detail=str(error)
        )


# Reserve approved email for delivery

@app.post("/enquiries/{enquiry_id}/email/claim")
def claim_email(enquiry_id: str):

    try:

        enquiry = claim_email_delivery(enquiry_id)

        return {
            "enquiry_id": enquiry_id,

            "customer_name": enquiry["customer_name"],

            "customer_email": enquiry["customer_email"],

            "query": enquiry["query"],

            "subject": "ProductCare Customer Support Response",

            "final_response": enquiry["final_response"],

            "approval_status": enquiry["approval_status"],

            "email_status": enquiry["email_status"]
        }

    except ValueError as error:

        raise HTTPException(
            status_code=409,
            detail=str(error)
        )


# Update email delivery status

@app.post("/enquiries/{enquiry_id}/email/status")
def record_email_status(
    enquiry_id: str,
    request: EmailStatusRequest
):

    try:

        enquiry = update_email_status(
            enquiry_id,
            request.status
        )

        return {
            "message": "Email status updated.",
            "enquiry_id": enquiry_id,
            "email_status": enquiry["email_status"],
            "email_sent_at": enquiry["email_sent_at"]
        }

    except ValueError as error:

        raise HTTPException(
            status_code=409,
            detail=str(error)
        )


# Run application

if __name__ == "__main__":

    uvicorn.run(
        app,
        host=os.getenv(
            "APP_HOST",
            "127.0.0.1"
        ),
        port=int(
            os.getenv(
                "APP_PORT",
                "8000"
            )
        )
    )