"""FastAPI Validation Service — POST /validate endpoint."""

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from app.validators import validate_email, validate_full_name, validate_phone

app = FastAPI(title="Validation API", version="1.0.0")


class ValidationRequest(BaseModel):
    """Expected JSON body for POST /validate."""

    full_name: str
    email: str
    phone: str


class ValidationResponse(BaseModel):
    """Response schema for POST /validate."""

    success: bool
    errors: dict[str, str]


@app.post("/validate", response_model=ValidationResponse)
async def validate(payload: ValidationRequest) -> JSONResponse:
    """Validate full_name, email, and phone fields.

    Returns HTTP 200 with success=True when all fields are valid.
    Returns HTTP 422 with per-field error messages otherwise.
    """
    errors: dict[str, str] = {}

    name_error = validate_full_name(payload.full_name)
    if name_error:
        errors["full_name"] = name_error

    email_error = validate_email(payload.email)
    if email_error:
        errors["email"] = email_error

    phone_error = validate_phone(payload.phone)
    if phone_error:
        errors["phone"] = phone_error

    if errors:
        return JSONResponse(
            status_code=422,
            content={"success": False, "errors": errors},
        )

    return JSONResponse(
        status_code=200,
        content={"success": True, "errors": {}},
    )
