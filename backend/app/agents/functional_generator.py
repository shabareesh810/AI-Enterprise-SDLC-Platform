
import json
import re


def safe_name(value):
    value = re.sub(
        r"([a-z0-9])([A-Z])",
        r"\1_\2",
        value
    )
    return re.sub(
        r"[^a-z0-9_]+", "_", value.lower()
    ).strip("_") or "entity"


def build_entities(database_design):
    entities = {}
    for entity in database_design.entities:
        name = safe_name(entity.name)
        if name in entities:
            raise ValueError(f"Duplicate entity: {name}")
        fields, rules = {}, {}
        for field in entity.fields:
            key = safe_name(field.name)
            if key == "id":
                continue
            if key in fields:
                raise ValueError(f"Duplicate field: {name}.{key}")
            fields[key] = field.data_type
            constraint = field.numeric_constraint

            if constraint and field.data_type not in (
                "integer", "float"
            ):
                raise ValueError(
                    f"Numeric constraint on non-numeric field: {name}.{key}"
                )

            rules[key] = {
                "required": field.required,
                "unique": field.unique,
                "numeric_constraint": constraint
            }
        if not entity.fields:
            for field in entity.key_fields:
                key = safe_name(field)
                if key != "id":
                    fields[key] = ("integer" if key.endswith("_id") else
                                   "boolean" if key.startswith("is_") else
                                   "date" if key.endswith("_date") else
                                   "time" if key.endswith("_time") else "string")
        entities[name] = {"label": entity.name, "fields": fields,
                          "rules": rules, "relationships": {}}
    for rel in database_design.relationships:
        source, target = safe_name(rel.from_entity), safe_name(rel.to_entity)
        if source not in entities or target not in entities:
            raise ValueError("Unknown relationship entity")
        key = safe_name(rel.foreign_key or f"{target}_id")
        if key == "id":
            raise ValueError("Foreign key cannot replace primary key")
        entities[source]["fields"][key] = "integer"
        entities[source]["relationships"][key] = target
    return entities


def generate_backend(entities):

    return "ENTITIES = " + repr(entities) + "\n\n" + '''
import os
import math
from datetime import date, time, datetime

from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy import (
    create_engine, MetaData, Table, Column,
    Integer, String, Boolean, Float, Text, ForeignKey,
    select, event, CheckConstraint
)

from sqlalchemy.exc import IntegrityError


engine = create_engine(
    os.getenv("DATABASE_URL", "sqlite:///./app.db"),
    connect_args={"check_same_thread": False}
)


@event.listens_for(engine, "connect")
def enable_foreign_keys(connection, record):
    cursor = connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


metadata = MetaData()
tables = {}

for name, definition in ENTITIES.items():

    columns = [
        Column("id", Integer, primary_key=True)
    ]

    for field, kind in definition["fields"].items():

        column_type = {
            "integer": Integer,
            "boolean": Boolean,
            "float": Float,
            "text": Text
        }.get(kind, String)

        target = definition["relationships"].get(field)

        args = []

        if target:
            args.append(ForeignKey(f"{target}.id"))

        columns.append(
            Column(
                field,
                column_type,
                *args,
                nullable=not definition["rules"].get(field, {}).get("required", False),
                unique=definition["rules"].get(field, {}).get("unique", False)
            )
        )

    tables[name] = Table(
        name, metadata, *columns
    )

    for field, rule in definition["rules"].items():

        constraint = rule.get("numeric_constraint")

        if constraint == "positive":
            expression = tables[name].c[field] > 0

        elif constraint == "non_negative":
            expression = tables[name].c[field] >= 0

        else:
            continue

        tables[name].append_constraint(
            CheckConstraint(
                expression,
                name=f"ck_{name}_{field}_{constraint}"
            )
        )


@asynccontextmanager
async def lifespan(app):
    metadata.create_all(engine)
    yield


app = FastAPI(
    title="Generated SDLC Application",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174"
    ],
    allow_methods=["*"],
    allow_headers=["*"]
)


def get_table(entity):

    if entity not in tables:
        raise HTTPException(404, "Entity not found")

    return tables[entity]


def clean_data(entity, data, creating=False):
    definition = ENTITIES[entity]
    fields, rules = definition["fields"], definition["rules"]
    result = {}
    for key, value in data.items():
        if key not in fields:
            raise HTTPException(422, f"Unknown field: {key}")
        if value is None or (isinstance(value, str) and not value.strip()):
            if rules.get(key, {}).get("required"):
                raise HTTPException(422, f"Required field: {key}")
            result[key] = None
            continue
        kind = fields[key]
        try:
            if kind == "integer":
                if isinstance(value, bool) or not isinstance(value, (int, str)):
                    raise ValueError()
                result[key] = int(value)
            elif kind == "float":
                if isinstance(value, bool):
                    raise ValueError()
                result[key] = float(value)
                if not math.isfinite(result[key]):
                    raise ValueError()
            elif kind == "boolean":
                if not isinstance(value, bool):
                    raise ValueError()
                result[key] = value
            elif kind in ("date", "time", "datetime"):
                parser = {"date": date, "time": time, "datetime": datetime}[kind]
                result[key] = parser.fromisoformat(value).isoformat()
            else:
                if not isinstance(value, str):
                    raise ValueError()
                result[key] = value
        except (ValueError, TypeError, OverflowError):
            raise HTTPException(422, f"Invalid {kind}: {key}")
    if creating:
        for key, rule in rules.items():
            if rule.get("required") and result.get(key) is None:
                raise HTTPException(422, f"Required field: {key}")
    return result


@app.get("/")
def root():
    return {"message": "Application running"}


@app.get("/health")
@app.get("/api/health")
def health():
    return {"status": "healthy"}


@app.get("/api/entities")
def get_entities():
    return ENTITIES


@app.get("/api/records/{entity}")
def list_records(entity: str):

    table = get_table(entity)

    with engine.connect() as connection:

        rows = connection.execute(
            select(table).order_by(table.c.id.desc())
        ).mappings().all()

        return [dict(row) for row in rows]


@app.post("/api/records/{entity}", status_code=201)
def create_record(entity: str, data: dict):

    table = get_table(entity)
    values = clean_data(entity, data, creating=True)

    try:
        with engine.begin() as connection:

            result = connection.execute(
                table.insert().values(**values)
            )

            return {
                "id": result.inserted_primary_key[0],
                **values
            }

    except IntegrityError:
        raise HTTPException(
            409, "Database constraint violation"
        )


@app.put("/api/records/{entity}/{record_id}")
def update_record(
    entity: str, record_id: int, data: dict
):

    table = get_table(entity)
    values = clean_data(entity, data)

    if not values:
        raise HTTPException(422, "No fields supplied")

    try:
        with engine.begin() as connection:

            result = connection.execute(
                table.update()
                .where(table.c.id == record_id)
                .values(**values)
            )

            if not result.rowcount:
                raise HTTPException(
                    404, "Record not found"
                )

        return {"message": "Record updated"}

    except IntegrityError:
        raise HTTPException(
            409, "Database constraint violation"
        )


@app.delete("/api/records/{entity}/{record_id}")
def delete_record(entity: str, record_id: int):

    table = get_table(entity)

    try:
        with engine.begin() as connection:

            result = connection.execute(
                table.delete()
                .where(table.c.id == record_id)
            )

            if not result.rowcount:
                raise HTTPException(
                    404, "Record not found"
                )

        return {"message": "Record deleted"}

    except IntegrityError:
        raise HTTPException(
            409, "Record is referenced by another entity"
        )
'''


def generate_frontend(project_name):

    return (
        "const PROJECT_NAME = "
        + json.dumps(project_name)
        + ";\n"
        + '''
import React, {
    useState, useEffect
} from "react";
import RelationshipSelect from "./RelationshipSelect";

const API =
    import.meta.env.VITE_API_URL ||
    "http://localhost:8000/api";

async function request(path, options = {}) {

    const response = await fetch(API + path, {
        ...options,
        headers: {
            "Content-Type": "application/json"
        }
    });

    const data = await response.json();

    if (!response.ok) {
        throw new Error(
            typeof data.detail === "string"
                ? data.detail
                : JSON.stringify(data.detail)
        );
    }

    return data;
}

export default function App() {

    const [entities, setEntities] = useState({});
    const [active, setActive] = useState("");
    const [records, setRecords] = useState([]);
    const [form, setForm] = useState({});
    const [editing, setEditing] = useState(null);
    const [error, setError] = useState("");
    const [message, setMessage] = useState("");
    const [ready, setReady] = useState(false);
    const [relationshipVersion, setRelationshipVersion] = useState(0);

    useEffect(() => {

        request("/entities")
            .then(data => {
                setEntities(data);
                setActive(Object.keys(data)[0] || "");
                setReady(true);
            })
            .catch(e => setError(e.message));

    }, []);

    async function loadRecords(entity) {

        if (!entity) return;

        try {
            const data = await request(
                `/records/${entity}`
            );

            setRecords(data);

        } catch (e) {
            setError(e.message);
        }
    }

    useEffect(() => {

        setForm({});
        setEditing(null);
        setRecords([]);
        setError("");
        setMessage("");

        loadRecords(active);

    }, [active]);

    const fields = entities[active]?.fields || {};

    async function saveRecord(event) {

        event.preventDefault();

        setError("");
        setMessage("");

        try {

            const path = editing === null
                ? `/records/${active}`
                : `/records/${active}/${editing}`;

            await request(path, {
                method: editing === null
                    ? "POST" : "PUT",
                body: JSON.stringify(Object.fromEntries(
                    Object.entries(fields).map(([field, kind]) => [field,
                        kind === "boolean" ? (form[field] ?? false) : (form[field] ?? null)
                    ])
                ))
            });

            setMessage("Record saved successfully");
            setRelationshipVersion(n => n + 1);
            setForm({});
            setEditing(null);

            await loadRecords(active);

        } catch (e) {
            setError(e.message);
        }
    }

    async function removeRecord(id) {

        if (!window.confirm("Delete this record?")) {
            return;
        }

        try {

            await request(
                `/records/${active}/${id}`,
                { method: "DELETE" }
            );

            setMessage("Record deleted");
            setRelationshipVersion(n => n + 1);

            await loadRecords(active);

        } catch (e) {
            setError(e.message);
        }
    }

    function editRecord(record) {

        const { id, ...values } = record;

        setEditing(id);
        setForm(values);
    }

    return (

        <div className="app">

            <header className="header">
                <div>
                    <h1>{PROJECT_NAME}</h1>
                    <p>AI Enterprise SDLC Platform</p>
                </div>

                <div className="status">
                    {ready
                        ? "Backend Connected"
                        : "Backend Unavailable"}
                </div>
            </header>

            <main className="container">

                <section className="hero">

                    <h2>Application Dashboard</h2>

                    <p>
                        Manage application records
                        using the generated database.
                    </p>

                    <div className="tabs">

                        {Object.entries(entities).map(
                            ([key, value]) => (
                                <button
                                    key={key}
                                    className={
                                        active === key
                                            ? "selected"
                                            : ""
                                    }
                                    onClick={() =>
                                        setActive(key)
                                    }
                                >
                                    {value.label}
                                </button>
                            )
                        )}

                    </div>

                </section>

                {error && (
                    <p className="error">{error}</p>
                )}

                {message && (
                    <p className="success">{message}</p>
                )}

                {active && (

                    <>

                        <section className="card panel">

                            <h3>
                                {editing === null
                                    ? "Create"
                                    : "Update"}
                                {" "}
                                {entities[active]?.label}
                            </h3>

                            <form onSubmit={saveRecord}>

                                <div className="form-grid">

                                    {Object.entries(fields).map(
                                        ([field, kind]) => (

                                            <label key={field}>

                                                {field.replaceAll(
                                                    "_", " "
                                                )}

                                                {entities[active]?.relationships?.[field] ? (
                                                    <RelationshipSelect
                                                        target={entities[active].relationships[field]}
                                                        label={entities[entities[active].relationships[field]]?.label}
                                                        value={form[field]}
                                                        required={!!entities[active]?.rules?.[field]?.required}
                                                        refreshKey={relationshipVersion}
                                                        onChange={value =>
                                                            setForm(previous => ({
                                                                ...previous,
                                                                [field]: value
                                                            }))
                                                        }
                                                    />
                                                ) : (
                                                <input
                                                    type={{
                                                        integer: "number",
                                                        float: "number",
                                                        datetime: "datetime-local",
                                                        date: "date",
                                                        time: "time",
                                                        boolean: "checkbox"
                                                    }[kind] || "text"}

                                                    step={kind === "float" ? "any" : undefined}
                                                    required={kind !== "boolean" && !!entities[active]?.rules?.[field]?.required}
                                                    value={
                                                        kind === "boolean"
                                                            ? undefined
                                                            : form[field] ?? ""
                                                    }

                                                    checked={
                                                        kind === "boolean"
                                                            ? !!form[field]
                                                            : undefined
                                                    }

                                                    onChange={e =>
                                                        setForm({
                                                            ...form,
                                                            [field]:
                                                                kind === "boolean"
                                                                    ? e.target.checked
                                                                    : e.target.value
                                                        })
                                                    }
                                                />
                                                )}

                                            </label>

                                        )
                                    )}

                                </div>

                                <button type="submit">
                                    Save Record
                                </button>

                                {editing !== null && (
                                    <button
                                        type="button"
                                        onClick={() => {
                                            setEditing(null);
                                            setForm({});
                                        }}
                                    >
                                        Cancel
                                    </button>
                                )}

                            </form>

                        </section>

                        <section className="card panel">

                            <h3>
                                Records ({records.length})
                            </h3>

                            <div className="table-wrap">

                                <table>

                                    <thead>
                                        <tr>
                                            <th>ID</th>

                                            {Object.keys(fields).map(
                                                field => (
                                                    <th key={field}>
                                                        {field}
                                                    </th>
                                                )
                                            )}

                                            <th>Actions</th>
                                        </tr>
                                    </thead>

                                    <tbody>

                                        {records.map(record => (

                                            <tr key={record.id}>

                                                <td>{record.id}</td>

                                                {Object.keys(fields).map(
                                                    field => (
                                                        <td key={field}>
                                                            {String(
                                                                record[field] ?? ""
                                                            )}
                                                        </td>
                                                    )
                                                )}

                                                <td>

                                                    <button
                                                        onClick={() =>
                                                            editRecord(record)
                                                        }
                                                    >
                                                        Edit
                                                    </button>

                                                    <button
                                                        className="danger"
                                                        onClick={() =>
                                                            removeRecord(record.id)
                                                        }
                                                    >
                                                        Delete
                                                    </button>

                                                </td>

                                            </tr>

                                        ))}

                                    </tbody>

                                </table>

                            </div>

                            {!records.length && (
                                <p>No records available.</p>
                            )}

                        </section>

                    </>

                )}

            </main>

        </div>

    );
}
'''
    )


def generate_tests():

    return '''
import os
import tempfile

temp_dir = tempfile.TemporaryDirectory()

os.environ["DATABASE_URL"] = (
    "sqlite:///" + temp_dir.name + "/test.db"
)

from fastapi.testclient import TestClient
from app.main import app


def test_health():

    with TestClient(app) as client:

        response = client.get("/health")

        assert response.status_code == 200
        assert response.json()["status"] == "healthy"


def test_crud():

    with TestClient(app) as client:

        entities = client.get("/api/entities").json()

        assert entities

        entity = next(
            (
                name for name, definition in entities.items()
                if not definition["relationships"]
            ),
            None
        )

        if entity is None:
            import pytest
            pytest.skip("No independent entity for CRUD smoke test")

        fields = entities[entity]["fields"]

        values = {}

        for field, kind in fields.items():

            if field in entities[entity]["relationships"]:
                continue

            values[field] = {
                "integer": 1,
                "boolean": True,
                "date": "2026-12-10",
                "time": "10:00",
                "datetime": "2026-12-10T10:00:00",
                "float": 1.5
            }.get(kind, "Test value")

        url = f"/api/records/{entity}"

        response = client.post(url, json=values)

        assert response.status_code == 201, response.text

        record_id = response.json()["id"]

        response = client.get(url)

        assert response.status_code == 200

        assert any(
            row["id"] == record_id
            for row in response.json()
        )

        if values:

            response = client.put(
                f"{url}/{record_id}",
                json=values
            )

            assert response.status_code == 200

        response = client.delete(
            f"{url}/{record_id}"
        )

        assert response.status_code == 200

        assert not any(
            row["id"] == record_id
            for row in client.get(url).json()
        )
'''


def upgrade_project_files(
    files, requirements, database_design
):

    entities = build_entities(database_design)

    replacements = {
        "backend/app/main.py":
            generate_backend(entities),

        "frontend/src/App.jsx":
            generate_frontend(
                requirements.project_name
            ),

        "backend/tests/test_api.py":
            generate_tests(),

        "backend/requirements.txt":
            'fastapi==0.141.1\nuvicorn[standard]==0.52.1\nsqlalchemy==2.0.51\npydantic==2.13.4\nhttpx==0.28.1\npytest==9.2.0\n'
    }

    result = {
        file["path"]: file["content"]
        for file in files
    }

    result.update(replacements)

    # Verified frontend dependency templates.
    from pathlib import Path as TemplatePath

    template_directory = (
        TemplatePath(__file__).resolve().parents[1]
        / "templates"
        / "frontend"
    )

    for filename in (
        "package.json",
        "package-lock.json"
    ):
        result[f"frontend/{filename}"] = (
            template_directory / filename
        ).read_text(encoding="utf-8")


    from app.agents.relationship_frontend_generator import (
        generate_relationship_frontend,
        generate_relationship_css
    )

    result["frontend/src/RelationshipSelect.jsx"] = (
        generate_relationship_frontend()
    )

    from app.agents.result_frontend_generator import (
        generate_result_frontend,
        generate_result_css
    )

    result["frontend/src/OperationResult.jsx"] = (
        generate_result_frontend()
    )

    result["frontend/src/index.css"] = (
        result.get("frontend/src/index.css", "")
        + generate_result_css()
    )

    result["frontend/src/index.css"] = (
        result.get("frontend/src/index.css", "")
        + generate_relationship_css()
    )

    result["frontend/src/index.css"] = (
        result.get("frontend/src/index.css", "")
        + """
.panel { margin-top: 24px; }
.tabs { display: flex; flex-wrap: wrap; gap: 10px; }
button {
    border: 0;
    padding: 10px 16px;
    border-radius: 8px;
    background: #2563eb;
    color: white;
    cursor: pointer;
    margin: 4px;
}
button.selected { background: #111827; }
button.danger { background: #dc2626; }
.form-grid {
    display: grid;
    grid-template-columns:
        repeat(auto-fit, minmax(200px, 1fr));
    gap: 16px;
    margin-bottom: 20px;
}
label {
    display: flex;
    flex-direction: column;
    gap: 8px;
    text-transform: capitalize;
}
input {
    padding: 12px;
    border: 1px solid #cbd5e1;
    border-radius: 8px;
}
.table-wrap { overflow-x: auto; }
table { width: 100%; border-collapse: collapse; }
th, td {
    text-align: left;
    padding: 12px;
    border-bottom: 1px solid #e2e8f0;
}
.error { color: #dc2626; }
.success { color: #15803d; }
"""
    )

    result["backend/Dockerfile"] = """
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app ./app
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
""".strip()

    result["database/entities.json"] = json.dumps(
        entities, indent=2
    )

    # The original SQL is only a design artifact.
    # Runtime tables are initialized by SQLAlchemy.
    result.pop("database/schema.sql", None)

    result["README.md"] = (
        result.get("README.md", "")
        + """

```

## Functional Prototype

Implemented stack:
- React
- FastAPI
- SQLAlchemy
- SQLite

Database tables are created automatically.

### Run frontend

```bash
cd frontend
npm install
npm run dev -- --port 5174
```

### Run tests

From the backend directory:

```bash
python -m pytest tests -v
```

The prototype implements entity-based CRUD operations.
Required and unique field flags and explicit foreign keys are enforced.
Dates and times are validated ISO strings. Defaults, composite constraints,
indexes and business workflows are not implemented.
The enterprise architecture is a proposed design.
Advanced AI, authentication, external integrations
and regulatory compliance are not implemented.
Use synthetic data only.
"""
    )

    return [
        {"path": path, "content": content}
        for path, content in result.items()
    ]
