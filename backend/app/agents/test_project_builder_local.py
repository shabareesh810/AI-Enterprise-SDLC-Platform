from app.agents.project_builder_agent import (
    generate_project_files,
    create_project_directory,
    create_project_zip,
)

from app.schemas.requirement import (
    RequirementResponse,
    TechnologyStack,
)

from app.schemas.planning import (
    PlanningResponse,
    Phase,
    Task,
)

from app.schemas.architecture import (
    ArchitectureResponse,
    Component,
    DatabaseEntity,
    APIEndpoint,
)

from app.schemas.database import (
    DatabaseDesignResponse,
    DatabaseRelationship,
    DatabaseIndex,
)

from app.schemas.roadmap import (
    RoadmapResponse,
    RoadmapMilestone,
)

from app.schemas.tech_stack import TechStackResponse


# ============================================================
# FIXED SDLC BLUEPRINT
# ============================================================

requirements = RequirementResponse(
    project_name="FoodHub",
    overview="Online food delivery platform connecting customers, restaurants, and delivery partners.",
    functional_requirements=[
        "User registration and authentication",
        "Restaurant browsing and search",
        "Food ordering",
        "Order tracking",
        "Restaurant order management",
        "Delivery management",
    ],
    non_functional_requirements=[
        "Secure authentication",
        "Responsive performance",
        "Scalable architecture",
        "Reliable database operations",
    ],
    modules=[
        "Authentication",
        "Restaurant Management",
        "Food Catalog",
        "Orders",
        "Payments",
        "Delivery Tracking",
    ],
    technology_stack=TechnologyStack(
        frontend="React",
        backend="FastAPI",
        database="PostgreSQL",
        additional=["Redis"],
    ),
    complexity="Medium",
)


plan = PlanningResponse(
    project_name="FoodHub",
    development_strategy="Agile iterative development",
    phases=[
        Phase(
            name="Backend Development",
            objective="Develop the core backend services.",
            tasks=[
                Task(
                    name="API Development",
                    description="Create FastAPI REST APIs.",
                    priority="High",
                    dependencies=[],
                ),
                Task(
                    name="Database Integration",
                    description="Integrate PostgreSQL with the backend.",
                    priority="High",
                    dependencies=["API Development"],
                ),
            ],
        ),
        Phase(
            name="Frontend Development",
            objective="Develop the customer-facing React application.",
            tasks=[
                Task(
                    name="UI Development",
                    description="Create responsive React interfaces.",
                    priority="Medium",
                    dependencies=["API Development"],
                ),
            ],
        ),
    ],
    estimated_duration="8 weeks",
)


architecture = ArchitectureResponse(
    project_name="FoodHub",
    architecture_pattern="Layered Architecture",
    architecture_overview=(
        "A scalable web application with React frontend, "
        "FastAPI backend, PostgreSQL database and Redis caching."
    ),
    components=[
        Component(
            name="Frontend",
            responsibility="Customer and restaurant user interface.",
            technology="React",
        ),
        Component(
            name="Backend API",
            responsibility="Business logic and REST APIs.",
            technology="FastAPI",
        ),
        Component(
            name="Database",
            responsibility="Persistent application data.",
            technology="PostgreSQL",
        ),
        Component(
            name="Cache",
            responsibility="Caching and temporary data.",
            technology="Redis",
        ),
    ],
    database_entities=[
        DatabaseEntity(
            name="users",
            purpose="Stores application users.",
            key_fields=[
                "id",
                "name",
                "email",
                "password_hash",
            ],
        ),
        DatabaseEntity(
            name="restaurants",
            purpose="Stores restaurant information.",
            key_fields=[
                "id",
                "name",
                "address",
            ],
        ),
        DatabaseEntity(
            name="orders",
            purpose="Stores customer orders.",
            key_fields=[
                "id",
                "user_id",
                "restaurant_id",
                "status",
            ],
        ),
    ],
    api_endpoints=[
        APIEndpoint(
            method="POST",
            path="/api/auth/register",
            purpose="Register a new user.",
        ),
        APIEndpoint(
            method="POST",
            path="/api/auth/login",
            purpose="Authenticate a user.",
        ),
        APIEndpoint(
            method="GET",
            path="/api/restaurants",
            purpose="List restaurants.",
        ),
        APIEndpoint(
            method="POST",
            path="/api/orders",
            purpose="Create an order.",
        ),
    ],
    security_measures=[
        "JWT authentication",
        "Password hashing",
        "Input validation",
        "Environment-based secrets",
    ],
    deployment_strategy="Docker-based deployment",
)
from app.schemas.requirement import (
    RequirementResponse,
    TechnologyStack,
)

from app.schemas.planning import (
    PlanningResponse,
    Phase,
    Task,
)

from app.schemas.architecture import (
    ArchitectureResponse,
    Component,
    DatabaseEntity as ArchitectureDatabaseEntity,
    APIEndpoint,
)

from app.schemas.tech_stack import (
    TechStackResponse,
    TechnologyItem,
)

from app.schemas.database import (
    DatabaseDesignResponse,
    DatabaseEntity as DatabaseDesignEntity,
    DatabaseRelationship,
    DatabaseIndex,
)

from app.schemas.roadmap import (
    RoadmapResponse,
    RoadmapMilestone,
)


# ============================================================
# REQUIREMENTS
# ============================================================

requirements = RequirementResponse(
    project_name="FoodHub",
    overview=(
        "An enterprise online food delivery platform that "
        "allows customers to discover restaurants, browse menus, "
        "place orders, make payments, and track deliveries."
    ),
    functional_requirements=[
        "User registration and authentication",
        "Restaurant discovery and search",
        "Restaurant menu browsing",
        "Food ordering",
        "Order tracking",
        "Payment processing",
        "Restaurant management",
        "Delivery management",
    ],
    non_functional_requirements=[
        "Secure authentication",
        "High availability",
        "Scalable architecture",
        "Fast API response time",
        "Data consistency",
        "Responsive user interface",
    ],
    modules=[
        "Authentication",
        "Restaurant Management",
        "Menu Management",
        "Order Management",
        "Payment Management",
        "Delivery Management",
        "User Management",
    ],
    technology_stack=TechnologyStack(
        frontend="React",
        backend="FastAPI",
        database="PostgreSQL",
        additional=[
            "Redis",
            "Docker",
        ],
    ),
    complexity="High",
)


# ============================================================
# DEVELOPMENT PLAN
# ============================================================

plan = PlanningResponse(
    project_name="FoodHub",
    development_strategy=(
        "Agile incremental development with modular implementation "
        "of authentication, restaurant management, ordering, "
        "payment, and delivery services."
    ),
    phases=[
        Phase(
            name="Requirements Analysis",
            objective="Define functional and non-functional requirements.",
            tasks=[
                Task(
                    name="Requirement Definition",
                    description="Identify functional and non-functional requirements.",
                    priority="High",
                    dependencies=[],
                ),
                Task(
                    name="Module Identification",
                    description="Identify major application modules.",
                    priority="High",
                    dependencies=[
                        "Requirement Definition"
                    ],
                ),
            ],
        ),
        Phase(
            name="System Design",
            objective="Design the architecture, database, and APIs.",
            tasks=[
                Task(
                    name="Architecture Design",
                    description="Define the system architecture and components.",
                    priority="High",
                    dependencies=[
                        "Module Identification"
                    ],
                ),
                Task(
                    name="Database Design",
                    description="Design database entities and relationships.",
                    priority="High",
                    dependencies=[
                        "Architecture Design"
                    ],
                ),
            ],
        ),
        Phase(
            name="Implementation",
            objective="Develop the backend and frontend.",
            tasks=[
                Task(
                    name="Backend Development",
                    description="Implement FastAPI services and APIs.",
                    priority="High",
                    dependencies=[
                        "Database Design"
                    ],
                ),
                Task(
                    name="Frontend Development",
                    description="Implement the React user interface.",
                    priority="High",
                    dependencies=[
                        "Architecture Design"
                    ],
                ),
            ],
        ),
        Phase(
            name="Testing",
            objective="Validate application functionality and reliability.",
            tasks=[
                Task(
                    name="API Testing",
                    description="Test backend API endpoints.",
                    priority="Medium",
                    dependencies=[
                        "Backend Development"
                    ],
                ),
                Task(
                    name="Integration Testing",
                    description="Test frontend and backend integration.",
                    priority="Medium",
                    dependencies=[
                        "Frontend Development",
                        "Backend Development",
                    ],
                ),
            ],
        ),
    ],
    estimated_duration="12 weeks",
)


# ============================================================
# ARCHITECTURE
# ============================================================

architecture = ArchitectureResponse(
    project_name="FoodHub",
    architecture_pattern="Modular Monolith",
    architecture_overview=(
        "A modular enterprise architecture consisting of a React "
        "frontend, FastAPI backend, PostgreSQL database, and Redis "
        "caching layer."
    ),
    components=[
        Component(
            name="React Frontend",
            responsibility="Provides the user interface.",
            technology="React + Vite",
        ),
        Component(
            name="FastAPI Backend",
            responsibility="Provides REST APIs and business logic.",
            technology="FastAPI",
        ),
        Component(
            name="PostgreSQL Database",
            responsibility="Stores application data.",
            technology="PostgreSQL",
        ),
        Component(
            name="Redis Cache",
            responsibility="Provides caching and temporary data storage.",
            technology="Redis",
        ),
    ],
    database_entities=[
        ArchitectureDatabaseEntity(
            name="User",
            purpose="Stores customer and user account information.",
            key_fields=[
                "id",
                "name",
                "email",
                "password_hash",
            ],
        ),
        ArchitectureDatabaseEntity(
            name="Restaurant",
            purpose="Stores restaurant information.",
            key_fields=[
                "id",
                "name",
                "address",
            ],
        ),
        ArchitectureDatabaseEntity(
            name="Order",
            purpose="Stores customer orders.",
            key_fields=[
                "id",
                "user_id",
                "restaurant_id",
                "status",
            ],
        ),
    ],
    api_endpoints=[
        APIEndpoint(
            method="POST",
            path="/api/auth/register",
            purpose="Register a new user.",
        ),
        APIEndpoint(
            method="POST",
            path="/api/auth/login",
            purpose="Authenticate a user.",
        ),
        APIEndpoint(
            method="GET",
            path="/api/restaurants",
            purpose="Retrieve available restaurants.",
        ),
        APIEndpoint(
            method="GET",
            path="/api/restaurants/{restaurant_id}",
            purpose="Retrieve restaurant details.",
        ),
        APIEndpoint(
            method="POST",
            path="/api/orders",
            purpose="Create a new food order.",
        ),
        APIEndpoint(
            method="GET",
            path="/api/orders/{order_id}",
            purpose="Retrieve order status.",
        ),
    ],
    security_measures=[
        "JWT-based authentication",
        "Password hashing",
        "Environment-based secret management",
        "Input validation",
        "Role-based authorization",
    ],
    deployment_strategy=(
        "Docker-based deployment with FastAPI, PostgreSQL, "
        "Redis, and React services."
    ),
)


# ============================================================
# TECHNOLOGY STACK
# ============================================================

tech_stack_response = TechStackResponse(
    project_name="FoodHub",

    technology_stack=[
        TechnologyItem(
            category="Frontend",
            technology="React",
            purpose="Build the responsive web interface.",
        ),
        TechnologyItem(
            category="Backend",
            technology="FastAPI",
            purpose="Build REST APIs and backend services.",
        ),
        TechnologyItem(
            category="Database",
            technology="PostgreSQL",
            purpose="Store persistent application data.",
        ),
        TechnologyItem(
            category="Caching",
            technology="Redis",
            purpose="Improve performance through caching.",
        ),
        TechnologyItem(
            category="Deployment",
            technology="Docker",
            purpose="Containerize application services.",
        ),
    ],

    architecture_alignment=(
        "React provides the presentation layer, FastAPI provides "
        "the application and API layer, PostgreSQL provides "
        "persistent storage, and Redis provides caching."
    ),
)


# ============================================================
# DATABASE DESIGN
# IMPORTANT:
# Use DatabaseEntity imported from app.schemas.database,
# NOT the DatabaseEntity from architecture.py.
# ============================================================

database_design = DatabaseDesignResponse(
    project_name="FoodHub",

    database_type="PostgreSQL",

    schema_name="foodhub",

    entities=[
        DatabaseDesignEntity(
            name="users",
            purpose="Stores user account information.",
            key_fields=[
                "id",
                "name",
                "email",
                "password_hash",
            ],
        ),

        DatabaseDesignEntity(
            name="restaurants",
            purpose="Stores restaurant information.",
            key_fields=[
                "id",
                "name",
                "address",
            ],
        ),

        DatabaseDesignEntity(
            name="menu_items",
            purpose="Stores restaurant menu items.",
            key_fields=[
                "id",
                "restaurant_id",
                "name",
                "price",
            ],
        ),

        DatabaseDesignEntity(
            name="orders",
            purpose="Stores customer orders.",
            key_fields=[
                "id",
                "user_id",
                "restaurant_id",
                "status",
                "total_amount",
            ],
        ),

        DatabaseDesignEntity(
            name="order_items",
            purpose="Stores items belonging to an order.",
            key_fields=[
                "id",
                "order_id",
                "menu_item_id",
                "quantity",
                "price",
            ],
        ),
    ],

    relationships=[
        DatabaseRelationship(
            from_entity="users",
            to_entity="orders",
            relationship="One-to-Many",
        ),

        DatabaseRelationship(
            from_entity="restaurants",
            to_entity="menu_items",
            relationship="One-to-Many",
        ),

        DatabaseRelationship(
            from_entity="restaurants",
            to_entity="orders",
            relationship="One-to-Many",
        ),

        DatabaseRelationship(
            from_entity="orders",
            to_entity="order_items",
            relationship="One-to-Many",
        ),

        DatabaseRelationship(
            from_entity="menu_items",
            to_entity="order_items",
            relationship="One-to-Many",
        ),
    ],

    indexes=[
        DatabaseIndex(
            entity="users",
            fields=["email"],
        ),

        DatabaseIndex(
            entity="restaurants",
            fields=["name"],
        ),

        DatabaseIndex(
            entity="orders",
            fields=["user_id"],
        ),

        DatabaseIndex(
            entity="orders",
            fields=["restaurant_id"],
        ),
    ],

    constraints=[
        "users.email must be unique",
        "orders.user_id must reference users.id",
        "orders.restaurant_id must reference restaurants.id",
        "menu_items.restaurant_id must reference restaurants.id",
        "order_items.order_id must reference orders.id",
        "order_items.menu_item_id must reference menu_items.id",
        "Order total amount must be non-negative",
    ],

    design_notes=[
        "PostgreSQL is used for reliable relational data storage.",
        "Foreign keys maintain referential integrity.",
        "Indexes are added to frequently queried fields.",
        "The schema is designed for future scalability.",
    ],
)


# ============================================================
# ROADMAP
# ============================================================

roadmap = RoadmapResponse(
    project_name="FoodHub",

    milestones=[
        RoadmapMilestone(
            name="Requirements and Analysis",
            objective="Finalize project requirements and modules.",
            duration="1 week",
            deliverables=[
                "Requirements specification",
                "Module definition",
            ],
            dependencies=[],
        ),

        RoadmapMilestone(
            name="Architecture and Database",
            objective="Finalize architecture and database design.",
            duration="2 weeks",
            deliverables=[
                "System architecture",
                "Database schema",
                "API design",
            ],
            dependencies=[
                "Requirements and Analysis"
            ],
        ),

        RoadmapMilestone(
            name="Backend Development",
            objective="Implement FastAPI backend services.",
            duration="3 weeks",
            deliverables=[
                "REST APIs",
                "Authentication",
                "Database integration",
            ],
            dependencies=[
                "Architecture and Database"
            ],
        ),

        RoadmapMilestone(
            name="Frontend Development",
            objective="Implement React frontend.",
            duration="3 weeks",
            deliverables=[
                "React interface",
                "API integration",
                "Responsive UI",
            ],
            dependencies=[
                "Architecture and Database"
            ],
        ),

        RoadmapMilestone(
            name="Testing and Deployment",
            objective="Test and deploy the application.",
            duration="3 weeks",
            deliverables=[
                "API testing",
                "Integration testing",
                "Docker deployment",
            ],
            dependencies=[
                "Backend Development",
                "Frontend Development",
            ],
        ),
    ],

    total_duration="12 weeks",
)


# ============================================================
# LOCAL VALIDATION
# ============================================================

if __name__ == "__main__":

    print("=" * 70)
    print("LOCAL SDLC DATA VALIDATION")
    print("=" * 70)

    print("\nProject:")
    print(requirements.project_name)

    print("\nRequirements:")
    print(len(requirements.functional_requirements))

    print("\nPlanning phases:")
    print(len(plan.phases))

    print("\nArchitecture components:")
    print(len(architecture.components))

    print("\nTechnology stack:")
    print(len(tech_stack_response.technology_stack))

    print("\nDatabase entities:")
    print(len(database_design.entities))

    print("\nRoadmap milestones:")
    print(len(roadmap.milestones))

    print("\n" + "=" * 70)
    print("LOCAL SDLC DATA OK")
    print("=" * 70)


database_design = DatabaseDesignResponse(
    project_name="FoodHub",
    database_type="PostgreSQL",
    schema_name="foodhub",

    entities=[
        DatabaseDesignEntity(
            name="users",
            purpose="Stores user account information.",
            key_fields=[
                "id",
                "name",
                "email",
                "password_hash",
            ],
        ),

        DatabaseDesignEntity(
            name="restaurants",
            purpose="Stores restaurant information.",
            key_fields=[
                "id",
                "name",
                "address",
            ],
        ),

        DatabaseDesignEntity(
            name="menu_items",
            purpose="Stores restaurant menu items.",
            key_fields=[
                "id",
                "restaurant_id",
                "name",
                "price",
            ],
        ),

        DatabaseDesignEntity(
            name="orders",
            purpose="Stores customer orders.",
            key_fields=[
                "id",
                "user_id",
                "restaurant_id",
                "status",
                "total_amount",
            ],
        ),

        DatabaseDesignEntity(
            name="order_items",
            purpose="Stores items belonging to an order.",
            key_fields=[
                "id",
                "order_id",
                "menu_item_id",
                "quantity",
                "price",
            ],
        ),
    ],

    relationships=[
        DatabaseRelationship(
            from_entity="users",
            to_entity="orders",
            relationship="One-to-Many",
        ),
        DatabaseRelationship(
            from_entity="restaurants",
            to_entity="menu_items",
            relationship="One-to-Many",
        ),
        DatabaseRelationship(
            from_entity="restaurants",
            to_entity="orders",
            relationship="One-to-Many",
        ),
        DatabaseRelationship(
            from_entity="orders",
            to_entity="order_items",
            relationship="One-to-Many",
        ),
        DatabaseRelationship(
            from_entity="menu_items",
            to_entity="order_items",
            relationship="One-to-Many",
        ),
    ],

    indexes=[
        DatabaseIndex(
            entity="users",
            fields=["email"],
        ),
        DatabaseIndex(
            entity="restaurants",
            fields=["name"],
        ),
        DatabaseIndex(
            entity="orders",
            fields=["user_id"],
        ),
        DatabaseIndex(
            entity="orders",
            fields=["restaurant_id"],
        ),
    ],

    constraints=[
        "users.email must be unique",
        "orders.user_id must reference users.id",
        "orders.restaurant_id must reference restaurants.id",
        "menu_items.restaurant_id must reference restaurants.id",
        "order_items.order_id must reference orders.id",
        "order_items.menu_item_id must reference menu_items.id",
        "Order total amount must be non-negative",
    ],

    design_notes=[
        "PostgreSQL is used for relational data storage.",
        "Foreign keys maintain referential integrity.",
        "Indexes improve frequently queried operations.",
        "The schema is designed for future scalability.",
    ],
)

roadmap = RoadmapResponse(
    project_name="FoodHub",
    milestones=[
        RoadmapMilestone(
            name="Backend",
            objective="Build backend APIs.",
            duration="3 weeks",
            deliverables=[
                "FastAPI application",
                "Database integration",
                "Authentication",
            ],
            dependencies=[],
        ),
        RoadmapMilestone(
            name="Frontend",
            objective="Build React interface.",
            duration="3 weeks",
            deliverables=[
                "React application",
                "API integration",
            ],
            dependencies=["Backend"],
        ),
        RoadmapMilestone(
            name="Testing and Deployment",
            objective="Test and deploy the application.",
            duration="2 weeks",
            deliverables=[
                "Testing",
                "Docker deployment",
            ],
            dependencies=[
                "Backend",
                "Frontend",
            ],
        ),
    ],
    total_duration="8 weeks",
)


# ============================================================
# GENERATE PROJECT
# ============================================================

print("\n" + "=" * 70)
print("LOCAL PROJECT BUILDER TEST")
print("=" * 70)

project_data = generate_project_files(
    requirements=requirements,
    plan=plan,
    architecture=architecture,
    tech_stack=tech_stack_response,
    database_design=database_design,
    roadmap=roadmap,
)

print(
    f"\nGenerated files: "
    f"{len(project_data['files'])}"
)


# ============================================================
# CREATE DIRECTORY
# ============================================================

project_path = create_project_directory(
    project_data,
    output_root="generated_projects",
)

print("\nProject directory:")
print(project_path)


# ============================================================
# CREATE ZIP
# ============================================================

zip_path = create_project_zip(
    project_path
)

print("\nZIP created:")
print(zip_path)


print("\n" + "=" * 70)
print("PROJECT BUILDER TEST COMPLETE")
print("=" * 70)
