from app.agents.project_builder_agent import (
    generate_project_files,
    create_project_directory,
    create_project_zip,
)


project_data = generate_project_files(
    project_name="Healthcare Appointment Management Platform",

    requirements={
        "project_name": "Healthcare Appointment Management Platform"
    },

    plan={
        "development_strategy": "Agile"
    },

    architecture={
        "architecture_pattern": "Layered Architecture"
    },

    tech_stack={
        "backend": "FastAPI",
        "frontend": "React",
        "database": "PostgreSQL"
    },

    roadmap={
        "total_duration": "12 weeks"
    },
)


project_path = create_project_directory(
    project_data
)


zip_path = create_project_zip(
    project_path
)


print("\n===================================")
print("PROJECT GENERATED SUCCESSFULLY")
print("===================================")

print(f"\nProject:")
print(project_path)

print(f"\nZIP:")
print(zip_path)