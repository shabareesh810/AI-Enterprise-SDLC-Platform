from app.agents.functional_generator import upgrade_project_files
from pathlib import Path
from typing import Any, Dict, List
import re
import zipfile
import shutil

from pydantic import BaseModel

from app.schemas.requirement import RequirementResponse
from app.schemas.planning import PlanningResponse
from app.schemas.architecture import ArchitectureResponse
from app.schemas.tech_stack import TechStackResponse
from app.schemas.database import DatabaseDesignResponse
from app.schemas.roadmap import RoadmapResponse


# ============================================================
# GENERATED FILE MODEL
# ============================================================

class GeneratedFile(BaseModel):
    path: str
    content: str


# ============================================================
# PROJECT ROOT
# ============================================================

PROJECT_ROOT = Path("generated_projects")


# ============================================================
# HELPERS
# ============================================================

def _safe_name(value: str) -> str:
    """
    Convert a project name into a filesystem-safe name.
    """

    value = value.lower().strip()

    value = re.sub(
        r"[^a-z0-9]+",
        "_",
        value
    )

    value = re.sub(
        r"_+",
        "_",
        value
    )

    value = value.strip("_")

    return value or "generated_project"


def _class_name(value: str) -> str:
    """
    Convert a name into a Python class name.
    """

    parts = re.split(
        r"[^a-zA-Z0-9]+",
        value
    )

    return "".join(
        part.capitalize()
        for part in parts
        if part
    ) or "GeneratedModel"


def _snake_name(value: str) -> str:
    """
    Convert a name to snake_case.
    """

    value = re.sub(
        r"([a-z0-9])([A-Z])",
        r"\1_\2",
        value
    )

    value = re.sub(
        r"[^a-zA-Z0-9]+",
        "_",
        value
    )

    return value.lower().strip("_") or "item"


def _sql_name(value: str) -> str:
    """
    Convert a name into a SQL-safe identifier.
    """

    return _snake_name(value)


def _quote(value: str) -> str:
    """
    Escape a string for generated Python source.
    """

    return value.replace(
        "\\",
        "\\\\"
    ).replace(
        '"',
        '\\"'
    )


def _extract_tech(
    tech_stack: TechStackResponse,
    category: str,
    default: str
) -> str:

    category = category.lower()

    for item in tech_stack.technology_stack:

        if item.category.lower() == category:
            return item.technology

    for item in tech_stack.technology_stack:

        if category in item.category.lower():
            return item.technology

    return default


def _entity_map(
    database_design: DatabaseDesignResponse
) -> Dict[str, Any]:

    result = {}

    for entity in database_design.entities:

        result[
            entity.name.lower()
        ] = entity

    return result


# ============================================================
# BACKEND
# ============================================================

def _generate_requirements_txt(
    tech_stack: TechStackResponse
) -> str:

    packages = {
        "fastapi": "fastapi",
        "uvicorn": "uvicorn[standard]",
        "sqlalchemy": "sqlalchemy",
        "pydantic": "pydantic",
        "python-dotenv": "python-dotenv",
    }

    for item in tech_stack.technology_stack:

        technology = item.technology.lower()

        if "postgres" in technology:
            packages["postgres"] = "psycopg[binary]"

        elif "mysql" in technology:
            packages["mysql"] = "pymysql"

        elif "redis" in technology:
            packages["redis"] = "redis"

        elif "jwt" in technology:
            packages["jwt"] = "python-jose[cryptography]"

        elif "bcrypt" in technology:
            packages["bcrypt"] = "passlib[bcrypt]"

    return "\n".join(
        sorted(packages.values())
    ) + "\n"


def _generate_config_py() -> str:

    return '''import os

from dotenv import load_dotenv


load_dotenv()


DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///./app.db"
)

CORS_ORIGINS = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:5173"
).split(",")

APP_NAME = os.getenv(
    "APP_NAME",
    "Generated SDLC Application"
)
'''


def _generate_database_session() -> str:

    return '''from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import DATABASE_URL


connect_args = {}

if DATABASE_URL.startswith("sqlite"):
    connect_args = {
        "check_same_thread": False
    }


engine = create_engine(
    DATABASE_URL,
    connect_args=connect_args
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


def get_db():
    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()
'''


def _generate_base_py() -> str:

    return '''from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass
'''


# ============================================================
# DATABASE MODELS
# ============================================================

def _python_type(field: str) -> str:

    field_lower = field.lower()

    if (
        "id" in field_lower
        or "count" in field_lower
        or "number" in field_lower
    ):
        return "Integer"

    if (
        "date" in field_lower
        or "time" in field_lower
    ):
        return "DateTime"

    if (
        "price" in field_lower
        or "amount" in field_lower
        or "cost" in field_lower
    ):
        return "Float"

    if (
        "active" in field_lower
        or field_lower.startswith("is_")
    ):
        return "Boolean"

    return "String"


def _generate_model_file(
    entity: Any
) -> str:

    class_name = _class_name(
        entity.name
    )

    table_name = _sql_name(
        entity.name
    )

    lines = [
        "from sqlalchemy import (",
        "    Boolean,",
        "    Column,",
        "    DateTime,",
        "    Float,",
        "    Integer,",
        "    String,",
        ")",
        "",
        "from app.database.base import Base",
        "",
        "",
        f"class {class_name}(Base):",
        f'    __tablename__ = "{table_name}"',
        "",
    ]

    fields = list(
        entity.key_fields
    )

    if not fields:
        fields = [
            "id"
        ]

    for index, field in enumerate(fields):

        field_name = _snake_name(
            field
        )

        column_type = _python_type(
            field
        )

        options = []

        if field_name == "id":
            options.append(
                "primary_key=True"
            )

        if index == 0 and field_name != "id":
            options.append(
                "nullable=False"
            )

        option_text = ""

        if options:
            option_text = ", " + ", ".join(
                options
            )

        lines.append(
            f'    {field_name} = Column({column_type}{option_text})'
        )

    lines.append("")

    return "\n".join(lines)


def _generate_models_init(
    database_design: DatabaseDesignResponse
) -> str:

    lines = []

    for entity in database_design.entities:

        module = _snake_name(
            entity.name
        )

        class_name = _class_name(
            entity.name
        )

        lines.append(
            f"from app.models.{module} import {class_name}"
        )

    lines.append("")

    return "\n".join(lines)


# ============================================================
# PYDANTIC SCHEMAS
# ============================================================

def _generate_schema_file(
    entity: Any
) -> str:

    class_name = _class_name(
        entity.name
    )

    fields = list(
        entity.key_fields
    )

    if not fields:
        fields = ["id"]

    lines = [
        "from typing import Optional",
        "",
        "from pydantic import BaseModel",
        "",
        "",
        f"class {class_name}Base(BaseModel):",
    ]

    for field in fields:

        field_name = _snake_name(
            field
        )

        lines.append(
            f"    {field_name}: Optional[str] = None"
        )

    lines.extend(
        [
            "",
            "",
            f"class {class_name}Create({class_name}Base):",
            "    pass",
            "",
            "",
            f"class {class_name}Response({class_name}Base):",
            "    id: int | None = None",
            "",
            "    model_config = {",
            '        "from_attributes": True',
            "    }",
            "",
        ]
    )

    return "\n".join(lines)


# ============================================================
# API ROUTES
# ============================================================

def _generate_routes(
    architecture: ArchitectureResponse
) -> str:

    lines = [
        "from fastapi import APIRouter",
        "",
        "",
        "router = APIRouter()",
        "",
    ]

    endpoints = architecture.api_endpoints

    if not endpoints:

        endpoints = [
            type(
                "Endpoint",
                (),
                {
                    "method": "GET",
                    "path": "/health",
                    "purpose": "Health check",
                }
            )()
        ]

    for endpoint in endpoints:

        method = endpoint.method.lower()

        path = endpoint.path

        if not path.startswith("/"):
            path = "/" + path

        function_name = _snake_name(
            f"{method}_{path}"
        )

        purpose = _quote(
            endpoint.purpose
        )

        lines.extend(
            [
                f'@router.{method}("{path}")',
                f"async def {function_name}():",
                f'    """{purpose}"""',
                "    return {",
                f'        "message": "{purpose}",',
                f'        "method": "{endpoint.method.upper()}",',
                f'        "path": "{path}"',
                "    }",
                "",
            ]
        )

    return "\n".join(lines)


def _generate_main_py(
    requirements: RequirementResponse
) -> str:

    project_name = _quote(
        requirements.project_name
    )

    return f'''from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router
from app.core.config import APP_NAME, CORS_ORIGINS


app = FastAPI(
    title=APP_NAME or "{project_name}",
    version="1.0.0",
    description="Application generated by the AI Enterprise SDLC Platform",
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(
    router,
    prefix="/api"
)


@app.get("/")
async def root():
    return {{
        "project": "{project_name}",
        "message": "Generated application is running",
    }}


@app.get("/health")
async def health():
    return {{
        "status": "healthy"
    }}
'''


# ============================================================
# DATABASE SQL
# ============================================================

def _generate_schema_sql(
    database_design: DatabaseDesignResponse
) -> str:

    lines = [
        "-- ========================================================",
        "-- Generated Database Schema",
        "-- AI Enterprise SDLC Platform",
        "-- ========================================================",
        "",
    ]

    entities = database_design.entities

    for entity in entities:

        table_name = _sql_name(
            entity.name
        )

        fields = list(
            entity.key_fields
        )

        if not fields:
            fields = ["id"]

        lines.append(
            f"CREATE TABLE IF NOT EXISTS {table_name} ("
        )

        column_lines = []

        for field in fields:

            field_name = _sql_name(
                field
            )

            if field_name == "id":

                column_lines.append(
                    "    id INTEGER PRIMARY KEY"
                )

            elif (
                "id" in field_name
                and field_name.endswith("_id")
            ):

                column_lines.append(
                    f"    {field_name} INTEGER"
                )

            elif (
                "amount" in field_name
                or "price" in field_name
                or "cost" in field_name
            ):

                column_lines.append(
                    f"    {field_name} REAL"
                )

            else:

                column_lines.append(
                    f"    {field_name} TEXT"
                )

        lines.append(
            ",\n".join(
                column_lines
            )
        )

        lines.append(
            ");"
        )

        lines.append("")

    # --------------------------------------------------------
    # Relationships
    # --------------------------------------------------------

    for relationship in database_design.relationships:

        from_table = _sql_name(
            relationship.from_entity
        )

        to_table = _sql_name(
            relationship.to_entity
        )

        from_column = (
            f"{to_table}_id"
        )

        lines.append(
            f"-- Relationship: "
            f"{relationship.from_entity} "
            f"{relationship.relationship} "
            f"{relationship.to_entity}"
        )

        lines.append(
            f"-- {from_table}.{from_column} -> "
            f"{to_table}.id"
        )

        lines.append("")

    # --------------------------------------------------------
    # Indexes
    # --------------------------------------------------------

    for index in database_design.indexes:

        table_name = _sql_name(
            index.entity
        )

        fields = [
            _sql_name(field)
            for field in index.fields
        ]

        if fields:

            index_name = (
                f"idx_{table_name}_"
                + "_".join(fields)
            )

            lines.append(
                f"CREATE INDEX IF NOT EXISTS "
                f"{index_name} "
                f"ON {table_name} "
                f"({', '.join(fields)});"
            )

    lines.append("")

    return "\n".join(lines)


# ============================================================
# FRONTEND
# ============================================================

def _generate_package_json(
    tech_stack: TechStackResponse
) -> str:

    return '''{
  "name": "generated-sdlc-application",
  "private": true,
  "version": "1.0.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "preview": "vite preview"
  },
  "dependencies": {
    "axios": "^1.7.9",
    "react": "^18.3.1",
    "react-dom": "^18.3.1",
    "react-router-dom": "^7.1.1"
  },
  "devDependencies": {
    "@vitejs/plugin-react": "6.3.1",
    "vite": "8.4.2"
  }
}
'''


def _generate_index_html(
    project_name: str
) -> str:

    title = project_name.replace(
        "_",
        " "
    ).title()

    return f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8" />
    <meta
        name="viewport"
        content="width=device-width, initial-scale=1.0"
    />
    <title>{title}</title>
</head>

<body>

    <div id="root"></div>

    <script
        type="module"
        src="/src/main.jsx"
    ></script>

</body>
</html>
'''


def _generate_main_jsx() -> str:

    return '''import React from "react";
import ReactDOM from "react-dom/client";

import App from "./App";
import "./index.css";


ReactDOM.createRoot(
    document.getElementById("root")
).render(
    <React.StrictMode>
        <App />
    </React.StrictMode>
);
'''


def _generate_app_jsx(
    requirements: RequirementResponse,
    architecture: ArchitectureResponse,
    tech_stack: TechStackResponse
) -> str:

    project_name = (
        requirements.project_name
        .replace("_", " ")
        .title()
    )

    modules = list(
        requirements.modules
    )

    if not modules:
        modules = [
            "Dashboard"
        ]

    module_items = "\n".join(
        f'            <li key="{_quote(module)}">{_quote(module)}</li>'
        for module in modules
    )

    technologies = "\n".join(
        f'            <li key="{_quote(item.technology)}">'
        f'{_quote(item.category)}: '
        f'{_quote(item.technology)}'
        f'</li>'
        for item in tech_stack.technology_stack
    )

    endpoints = "\n".join(
        f'            <li key="{_quote(endpoint.method + endpoint.path)}">'
        f'{_quote(endpoint.method.upper())} '
        f'{_quote(endpoint.path)} — '
        f'{_quote(endpoint.purpose)}'
        f'</li>'
        for endpoint in architecture.api_endpoints
    )

    return f'''import React from "react";


function App() {{

    return (
        <div className="app">

            <header className="header">

                <div>
                    <h1>{_quote(project_name)}</h1>

                    <p>
                        Generated by AI Enterprise SDLC Platform
                    </p>
                </div>

                <div className="status">
                    ● API Ready
                </div>

            </header>


            <main className="container">

                <section className="hero">

                    <span className="badge">
                        AI GENERATED APPLICATION
                    </span>

                    <h2>
                        {project_name}
                    </h2>

                    <p>
                        {_quote(requirements.overview)}
                    </p>

                </section>


                <section className="grid">

                    <div className="card">

                        <h3>
                            Application Modules
                        </h3>

                        <ul>
{module_items}
                        </ul>

                    </div>


                    <div className="card">

                        <h3>
                            Technology Stack
                        </h3>

                        <ul>
{technologies}
                        </ul>

                    </div>


                    <div className="card">

                        <h3>
                            API Endpoints
                        </h3>

                        <ul>
{endpoints or "<li>No API endpoints defined.</li>"}
                        </ul>

                    </div>


                    <div className="card">

                        <h3>
                            System Information
                        </h3>

                        <p>
                            Architecture:
                        </p>

                        <strong>
                            {_quote(architecture.architecture_pattern)}
                        </strong>

                        <p>
                            Complexity:
                        </p>

                        <strong>
                            {_quote(requirements.complexity)}
                        </strong>

                    </div>

                </section>

            </main>

        </div>
    );
}}


export default App;
'''


def _generate_css() -> str:

    return '''* {
    box-sizing: border-box;
}

body {
    margin: 0;
    font-family:
        Inter,
        -apple-system,
        BlinkMacSystemFont,
        "Segoe UI",
        sans-serif;
    background: #f4f7fb;
    color: #172033;
}

.app {
    min-height: 100vh;
}

.header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 24px 7%;
    background: #111827;
    color: white;
}

.header h1 {
    margin: 0;
    font-size: 26px;
}

.header p {
    margin: 6px 0 0;
    opacity: 0.7;
}

.status {
    color: #22c55e;
    font-weight: 700;
}

.container {
    width: min(1180px, 92%);
    margin: 40px auto;
}

.hero {
    padding: 36px;
    border-radius: 20px;
    background: white;
    box-shadow: 0 12px 35px rgba(15, 23, 42, 0.08);
}

.hero h2 {
    margin: 12px 0;
    font-size: 36px;
}

.hero p {
    color: #64748b;
    line-height: 1.7;
}

.badge {
    display: inline-block;
    padding: 6px 12px;
    border-radius: 999px;
    background: #e0e7ff;
    color: #3730a3;
    font-size: 12px;
    font-weight: 800;
}

.grid {
    display: grid;
    grid-template-columns:
        repeat(auto-fit, minmax(280px, 1fr));
    gap: 20px;
    margin-top: 24px;
}

.card {
    padding: 26px;
    border-radius: 18px;
    background: white;
    box-shadow: 0 8px 24px rgba(15, 23, 42, 0.06);
}

.card h3 {
    margin-top: 0;
}

.card ul {
    padding-left: 20px;
}

.card li {
    margin-bottom: 10px;
    line-height: 1.5;
}

.card p {
    color: #64748b;
}
'''


def _generate_api_service() -> str:

    return '''import axios from "axios";


const api = axios.create({
    baseURL:
        import.meta.env.VITE_API_URL ||
        "http://localhost:8000/api",
});


export async function healthCheck() {

    const response =
        await api.get("/health");

    return response.data;
}


export default api;
'''


# ============================================================
# DOCKER
# ============================================================

def _generate_docker_compose() -> str:

    return '''services:

  backend:

    build:
      context: ./backend

    ports:
      - "8000:8000"

    environment:
      DATABASE_URL: sqlite:///./app.db

    volumes:
      - ./backend:/app

    command:
      uvicorn app.main:app
      --host 0.0.0.0
      --port 8000


  frontend:

    image: node:20-alpine

    working_dir: /app

    volumes:
      - ./frontend:/app

    ports:
      - "5173:5173"

    command:
      sh -c "npm install && npm run dev -- --host 0.0.0.0"
'''


def _generate_backend_dockerfile() -> str:

    return '''FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app

EXPOSE 8000

CMD [
    "uvicorn",
    "app.main:app",
    "--host",
    "0.0.0.0",
    "--port",
    "8000"
]
'''


# ============================================================
# ENVIRONMENT
# ============================================================

def _generate_env() -> str:

    return '''APP_NAME=Generated SDLC Application

DATABASE_URL=sqlite:///./app.db

CORS_ORIGINS=http://localhost:5173

SECRET_KEY=change-this-secret-key
'''


# ============================================================
# README
# ============================================================

def _generate_readme(
    requirements: RequirementResponse,
    architecture: ArchitectureResponse,
    tech_stack: TechStackResponse,
    database_design: DatabaseDesignResponse,
    roadmap: RoadmapResponse
) -> str:

    project_name = (
        requirements.project_name
        .replace("_", " ")
        .title()
    )

    technologies = "\n".join(
        f"- **{item.category}:** "
        f"{item.technology} — "
        f"{item.purpose}"
        for item in tech_stack.technology_stack
    )

    modules = "\n".join(
        f"- {module}"
        for module in requirements.modules
    )

    milestones = "\n".join(
        f"- **{m.name}** — "
        f"{m.objective} "
        f"({m.duration})"
        for m in roadmap.milestones
    )

    return f'''# {project_name}

Generated by the **AI Enterprise SDLC Automation Platform**.

## Overview

{requirements.overview}

## Architecture

**Pattern:** {architecture.architecture_pattern}

{architecture.architecture_overview}

## Modules

{modules}

## Technology Stack

{technologies}

## Database

**Database:** {database_design.database_type}

**Schema:** {database_design.schema_name}

### Entities

{chr(10).join(
    f"- **{entity.name}:** {entity.purpose}"
    for entity in database_design.entities
)}

## Security

{chr(10).join(
    f"- {item}"
    for item in architecture.security_measures
)}

## Roadmap

**Total Duration:** {roadmap.total_duration}

{milestones}

## Running the Backend

```bash
cd backend

python -m venv venv

source venv/bin/activate

pip install -r requirements.txt

uvicorn app.main:app --reload --port 8000
'''
# ============================================================
# PROJECT BUILDER ORCHESTRATION
# ============================================================

def generate_project_files(
    requirements: RequirementResponse,
    plan: PlanningResponse,
    architecture: ArchitectureResponse,
    tech_stack: TechStackResponse,
    database_design: DatabaseDesignResponse,
    roadmap: RoadmapResponse,
) -> Dict[str, Any]:

    project_name = _safe_name(
        requirements.project_name
    )

    files: List[GeneratedFile] = []

    print("\n")
    print("=" * 70)
    print(" PROJECT FILE GENERATION")
    print("=" * 70)

    # ========================================================
    # BACKEND
    # ========================================================

    print("\n")
    print("=" * 50)
    print(" BACKEND")
    print("=" * 50)

    backend_files = [
        (
            "backend/requirements.txt",
            _generate_requirements_txt(
                tech_stack
            )
        ),
        (
            "backend/app/main.py",
            _generate_main_py(
                requirements
            )
        ),
        (
            "backend/app/core/config.py",
            _generate_config_py()
        ),
        (
            "backend/app/database/base.py",
            _generate_base_py()
        ),
        (
            "backend/app/database/session.py",
            _generate_database_session()
        ),
        (
            "backend/app/api/routes.py",
            _generate_routes(
                architecture
            )
        ),
    ]

    for path, content in backend_files:

        print(f"   Generating: {path}")

        files.append(
            GeneratedFile(
                path=path,
                content=content
            )
        )

        print(f"   ✓ {path}")

    # ========================================================
    # DATABASE
    # ========================================================

    print("\n")
    print("=" * 50)
    print(" DATABASE")
    print("=" * 50)

    database_file = (
        "database/schema.sql",
        _generate_schema_sql(
            database_design
        )
    )

    print(
        f"   Generating: {database_file[0]}"
    )

    files.append(
        GeneratedFile(
            path=database_file[0],
            content=database_file[1]
        )
    )

    print(
        f"   ✓ {database_file[0]}"
    )

    # ========================================================
    # FRONTEND
    # ========================================================

    print("\n")
    print("=" * 50)
    print(" FRONTEND")
    print("=" * 50)

    frontend_files = [
        (
            "frontend/package.json",
            _generate_package_json(
                tech_stack
            )
        ),
        (
            "frontend/index.html",
            _generate_index_html(
                project_name
            )
        ),
        (
            "frontend/src/main.jsx",
            _generate_main_jsx()
        ),
        (
            "frontend/src/App.jsx",
            _generate_app_jsx(
                requirements,
                architecture,
                tech_stack
            )
        ),
        (
            "frontend/src/index.css",
            _generate_css()
        ),
        (
            "frontend/src/services/api.js",
            _generate_api_service()
        ),
    ]

    for path, content in frontend_files:

        print(f"   Generating: {path}")

        files.append(
            GeneratedFile(
                path=path,
                content=content
            )
        )

        print(f"   ✓ {path}")

    # ========================================================
    # CONFIGURATION
    # ========================================================

    print("\n")
    print("=" * 50)
    print(" CONFIGURATION")
    print("=" * 50)

    configuration_files = [
        (
            ".env.example",
            _generate_env()
        ),
        (
            "docker-compose.yml",
            _generate_docker_compose()
        ),
        (
            "backend/Dockerfile",
            _generate_backend_dockerfile()
        ),
        (
            "README.md",
            _generate_readme(
                requirements,
                architecture,
                tech_stack,
                database_design,
                roadmap
            )
        ),
    ]

    for path, content in configuration_files:

        print(f"   Generating: {path}")

        files.append(
            GeneratedFile(
                path=path,
                content=content
            )
        )

        print(f"   ✓ {path}")

    # ========================================================
    # RESULT
    # ========================================================

    print("\n")
    print("=" * 70)
    print(" PROJECT FILE GENERATION COMPLETE")
    print("=" * 70)

    print(
        f"Project: {project_name}"
    )

    print(
        f"Files generated: {len(files)}"
    )

    return {
        "project_name": project_name,
        "files": upgrade_project_files(
            [file.model_dump() for file in files],
            requirements,
            database_design
        )
    }


# ============================================================
# CREATE PROJECT DIRECTORY
# ============================================================

def create_project_directory(
    project_data: Dict[str, Any]
) -> Path:

    base_dir = Path(
        "generated_projects"
    )

    base_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    project_name = _safe_name(
        project_data["project_name"]
    )

    project_path = (
        base_dir / project_name
    )

    # Remove previous generated project
    if project_path.exists():

        import shutil

        shutil.rmtree(
            project_path
        )

    project_path.mkdir(
        parents=True,
        exist_ok=True
    )

    # Write generated files
    for file_data in project_data.get(
        "files",
        []
    ):

        relative_path = Path(
            file_data["path"]
        )

        file_path = (
            project_path / relative_path
        )

        file_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        file_path.write_text(
            file_data["content"],
            encoding="utf-8"
        )

    return project_path


# ============================================================
# CREATE PROJECT ZIP
# ============================================================

def create_project_zip(
    project_path: Path
) -> Path:

    zip_path = (
        project_path.parent
        / f"{project_path.name}.zip"
    )

    # Remove old ZIP
    if zip_path.exists():
        zip_path.unlink()

    with zipfile.ZipFile(
        zip_path,
        "w",
        zipfile.ZIP_DEFLATED
    ) as zip_file:

        for file_path in project_path.rglob("*"):

            if not file_path.is_file():
                continue

            archive_path = (
                Path(project_path.name)
                / file_path.relative_to(
                    project_path
                )
            )

            zip_file.write(
                file_path,
                archive_path
            )

    return zip_path