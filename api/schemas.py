from typing import Literal

from pydantic import BaseModel, Field


class EnquiryRequest(BaseModel):

    customer_name: str = Field(
        min_length=1,
        max_length=100
    )

    customer_email: str = Field(
        pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
    )

    query: str = Field(
        min_length=3,
        max_length=2000
    )


class DecisionRequest(BaseModel):

    decision: Literal["APPROVED", "REJECTED"]

    reviewer_name: str = Field(
        min_length=1,
        max_length=100
    )

    reviewer_comments: str = ""


class EmailStatusRequest(BaseModel):

    status: Literal["SENT", "FAILED"]