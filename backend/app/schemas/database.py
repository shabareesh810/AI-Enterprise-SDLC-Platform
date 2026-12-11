from typing import List, Literal, Optional
from pydantic import BaseModel, Field


class DatabaseField(BaseModel):
    name: str

    data_type: Literal[
        "string",
        "text",
        "integer",
        "float",
        "boolean",
        "date",
        "time",
        "datetime"
    ] = "string"

    required: bool = False
    unique: bool = False
    numeric_constraint: Optional[
        Literal["positive", "non_negative"]
    ] = None
    description: str = ""
    default_value: Optional[str] = None


class DatabaseEntity(BaseModel):
    name: str
    purpose: str

    key_fields: List[str] = Field(
        default_factory=list
    )

    fields: List[DatabaseField] = Field(
        default_factory=list
    )


class DatabaseRelationship(BaseModel):
    from_entity: str
    to_entity: str
    relationship: str

    foreign_key: Optional[str] = None


class DatabaseIndex(BaseModel):
    entity: str
    fields: List[str]


class DatabaseConstraint(BaseModel):
    entity: str
    constraint_type: str
    details: str


class DatabaseDesignResponse(BaseModel):
    project_name: str
    database_type: str
    schema_name: str

    entities: List[DatabaseEntity]
    relationships: List[DatabaseRelationship]
    indexes: List[DatabaseIndex]
    constraints: List[DatabaseConstraint]
    design_notes: List[str]
