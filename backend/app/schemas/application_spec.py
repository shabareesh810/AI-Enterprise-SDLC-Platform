from typing import List, Literal, Optional
from pydantic import BaseModel, Field


class OperationInput(BaseModel):
    name: str
    data_type: Literal[
        "string", "text", "integer", "float",
        "boolean", "date", "time", "datetime"
    ]
    required: bool = True
    description: str = ""


class BusinessRule(BaseModel):
    rule_type: Literal[
        "required",
        "positive",
        "non_negative",
        "unique",
        "foreign_key_exists",
        "greater_than",
        "equals"
    ]
    field: str
    compare_field: Optional[str] = None
    value: Optional[str | bool | int | float] = None
    message: str


class BusinessOperation(BaseModel):
    name: str
    label: str
    description: str
    entity: str

    operation_type: Literal[
        "create",
        "conditional_create",
        "status_transition",
        "numeric_adjustment",
        "filtered_list",
        "aggregate"
    ]

    inputs: List[OperationInput] = Field(
        default_factory=list
    )

    rules: List[BusinessRule] = Field(
        default_factory=list
    )

    target_field: Optional[str] = None
    target_value: Optional[
        str | bool | int | float
    ] = None

    adjustment_direction: Literal[
        "increase", "decrease"
    ] = "increase"

    filter_fields: List[str] = Field(
        default_factory=list
    )

    aggregation: Optional[
        Literal["count", "sum", "average", "min", "max"]
    ] = None

    success_message: str = "Operation completed"


class ApplicationSpecResponse(BaseModel):
    project_name: str
    overview: str

    operations: List[BusinessOperation] = Field(
        min_length=1,
        max_length=20
    )

    limitations: List[str] = Field(
        default_factory=list
    )
