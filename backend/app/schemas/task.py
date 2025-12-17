"""Task-related Pydantic schemas."""
from pydantic import BaseModel, Field
from datetime import datetime


class TaskCreate(BaseModel):
    """Schema for task creation request."""

    description: str = Field(..., min_length=1, max_length=1000, description="Task description")

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "description": "Buy groceries"
                }
            ]
        }
    }


class TaskUpdate(BaseModel):
    """Schema for task update request."""

    description: str | None = Field(None, min_length=1, max_length=1000, description="Updated task description")
    completed: bool | None = Field(None, description="Updated completion status")

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "description": "Buy groceries and cook dinner",
                    "completed": True
                }
            ]
        }
    }


class TaskResponse(BaseModel):
    """Schema for task data in API responses."""

    id: int = Field(..., description="Task's unique ID")
    user_id: int = Field(..., description="ID of user who owns this task")
    description: str = Field(..., description="Task description")
    completed: bool = Field(..., description="Whether task is completed")
    created_at: datetime = Field(..., description="Task creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")

    model_config = {
        "from_attributes": True,
        "json_schema_extra": {
            "examples": [
                {
                    "id": 1,
                    "user_id": 1,
                    "description": "Buy groceries",
                    "completed": False,
                    "created_at": "2025-01-01T12:00:00Z",
                    "updated_at": "2025-01-01T12:00:00Z"
                }
            ]
        }
    }
