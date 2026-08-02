from pydantic import BaseModel


class ErrorResponse(BaseModel):
    success: bool = False
    message: str
    code: str
