from pydantic import field_validator
from typing import Literal, Optional
from pydantic import BaseModel, Field


class RequiredField(BaseModel):
    name: str

    data_type: Literal[
        "string", "text", "integer", "float",
        "boolean", "date", "time", "datetime"
    ]

    required: bool = True
    unique: bool = False

    numeric_constraint: Optional[
        Literal["positive", "non_negative"]
    ] = None


class RequiredEntity(BaseModel):
    name: str

    fields: list[RequiredField] = Field(
        default_factory=list
    )


class RequiredRelationship(BaseModel):
    from_entity: str
    to_entity: str
    foreign_key: str


class RequiredOperation(BaseModel):

    @field_validator("filter_fields", mode="before")
    @classmethod
    def normalize_filter_fields(cls, value):
        if value is None:
            return []

        return value

    name: str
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

    target_field: Optional[str] = None

    target_value: Optional[
        str | bool | int | float
    ] = None

    adjustment_direction: Optional[
        Literal["increase", "decrease"]
    ] = None

    filter_fields: list[str] = Field(
        default_factory=list
    )

    aggregation: Optional[
        Literal["count", "sum", "average", "min", "max"]
    ] = None


class RequirementCoverageContract(BaseModel):

    @field_validator("entities", mode="before")
    @classmethod
    def normalize_entities(cls, value):
        if isinstance(value, list):
            return [
                item for item in value
                if not (
                    isinstance(item, str)
                    and not item.strip()
                )
            ]

        return value


    entities: list[RequiredEntity] = Field(
        default_factory=list
    )

    relationships: list[RequiredRelationship] = Field(
        default_factory=list
    )

    operations: list[RequiredOperation] = Field(
        default_factory=list
    )

    unsupported_requirements: list[str] = Field(
        default_factory=list
    )


class CoverageReport(BaseModel):

    passed: bool

    missing_entities: list[str] = Field(
        default_factory=list
    )

    missing_fields: list[str] = Field(
        default_factory=list
    )

    invalid_fields: list[str] = Field(
        default_factory=list
    )

    missing_relationships: list[str] = Field(
        default_factory=list
    )

    missing_operations: list[str] = Field(
        default_factory=list
    )

    invalid_operations: list[str] = Field(
        default_factory=list
    )

    unsupported_requirements: list[str] = Field(
        default_factory=list
    )
