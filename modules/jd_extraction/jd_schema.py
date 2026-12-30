
from pydantic import BaseModel, Field


class JobDescriptionSchema(BaseModel):

    company_name: str | None = None

    job_role: str | None = None

    required_degree: list[str] | None = None

    graduation_batch: list[int] | None = None

    eligible_branches: list[str] | None = None

    min_cgpa: float | None = Field(
        default=None,
        ge=0,
        le=10
    )

    min_percentage: float | None = Field(
        default=None,
        ge=0,
        le=100
    )

    max_active_backlogs: int | None = Field(
        default=None,
        ge=0
    )

    application_deadline: str | None = None

    missing_information: list[str] = Field(
        default_factory=list
    )
