from app.schemas.requirement_coverage import RequirementCoverageContract
from app.agents.requirement_coverage_agent import generate_requirement_coverage
from app.core.coverage_validator import require_coverage
from uuid import uuid4
from langgraph.graph import StateGraph, START, END

from app.graph.state import SDLCState
from app.core.checkpoint_manager import run_checkpointed

from app.schemas.requirement import RequirementResponse
from app.schemas.planning import PlanningResponse
from app.schemas.architecture import ArchitectureResponse
from app.schemas.tech_stack import TechStackResponse
from app.schemas.database import DatabaseDesignResponse
from app.schemas.roadmap import RoadmapResponse
from app.schemas.application_spec import ApplicationSpecResponse


from app.agents.requirement_agent import generate_requirements
from app.agents.planner_agent import generate_plan
from app.agents.architecture_agent import generate_architecture
from app.agents.tech_stack_agent import generate_tech_stack
from app.agents.database_agent import generate_database_design
from app.agents.roadmap_agent import generate_roadmap
from app.agents.application_spec_agent import generate_application_spec
from app.agents.business_logic_generator import extend_project_with_operations

from app.agents.project_builder_agent import (
    generate_project_files,
    create_project_directory,
    create_project_zip,
)


# ============================================================
# REQUIREMENT AGENT
# ============================================================

def requirement_node(state: SDLCState):

    print("\n" + "=" * 70)
    print(" REQUIREMENT AGENT")
    print("=" * 70)

    requirements = run_checkpointed(
        agent_name="requirement_agent",
        schema=RequirementResponse,
        inputs={
            "project_idea": state["project_idea"]
        },
        generator=lambda: generate_requirements(
            state["project_idea"]
        )
    )

    print("✓ Requirements generated")

    coverage_contract = run_checkpointed(
        agent_name="requirement_coverage_agent",
        schema=RequirementCoverageContract,
        inputs={
            "project_idea": state["project_idea"]
        },
        generator=lambda: generate_requirement_coverage(
            state["project_idea"]
        )
    )

    print("Requirement coverage contract generated")

    return {
        "requirements": requirements,
        "coverage_contract": coverage_contract
    }


# ============================================================
# PLANNER AGENT
# ============================================================

def planner_node(state: SDLCState):

    print("\n" + "=" * 70)
    print(" PLANNER AGENT")
    print("=" * 70)

    plan = run_checkpointed(
        agent_name="planner_agent",
        schema=PlanningResponse,
        inputs={
            "project_idea": state["project_idea"],
            "requirements": state["requirements"]
        },
        generator=lambda: generate_plan(
            state["requirements"]
        )
    )

    print("✓ Development plan generated")

    return {
        "plan": plan
    }


# ============================================================
# ARCHITECTURE AGENT
# ============================================================

def architecture_node(state: SDLCState):

    print("\n" + "=" * 70)
    print(" ARCHITECTURE AGENT")
    print("=" * 70)

    architecture = run_checkpointed(
        agent_name="architecture_agent",
        schema=ArchitectureResponse,
        inputs={
            "project_idea": state["project_idea"],
            "requirements": state["requirements"],
            "plan": state["plan"]
        },
        generator=lambda: generate_architecture(
            state["requirements"],
            state["plan"]
        )
    )

    print("✓ Architecture generated")

    return {
        "architecture": architecture
    }


# ============================================================
# TECHNOLOGY STACK AGENT
# ============================================================

def tech_stack_node(state: SDLCState):

    print("\n" + "=" * 70)
    print(" TECHNOLOGY STACK AGENT")
    print("=" * 70)

    tech_stack = run_checkpointed(
        agent_name="tech_stack_agent",
        schema=TechStackResponse,
        inputs={
            "project_idea": state["project_idea"],
            "requirements": state["requirements"],
            "plan": state["plan"],
            "architecture": state["architecture"]
        },
        generator=lambda: generate_tech_stack(
            state["requirements"],
            state["plan"],
            state["architecture"]
        )
    )

    print("✓ Technology stack generated")

    return {
        "tech_stack": tech_stack
    }


# ============================================================
# DATABASE DESIGN AGENT
# ============================================================

def database_node(state: SDLCState):

    print("\n" + "=" * 70)
    print(" DATABASE DESIGN AGENT")
    print("=" * 70)

    database_design = run_checkpointed(
        agent_name="database_agent",
        schema=DatabaseDesignResponse,
        inputs={
            "project_idea": state["project_idea"],
            "requirements": state["requirements"],
            "architecture": state["architecture"],
            "tech_stack": state["tech_stack"],
            "coverage_contract": state["coverage_contract"]
        },
        generator=lambda: generate_database_design(
            state["requirements"],
            state["architecture"],
            state["tech_stack"],
            project_idea=state["project_idea"],
            coverage_contract=state["coverage_contract"]
        )
    )

    require_coverage(
        state["coverage_contract"],
        database_design
    )

    print("DATABASE REQUIREMENT COVERAGE VERIFIED")

    print("✓ Database design generated")

    return {
        "database_design": database_design
    }


# ============================================================
# ROADMAP AGENT
# ============================================================

def roadmap_node(state: SDLCState):

    print("\n" + "=" * 70)
    print(" ROADMAP AGENT")
    print("=" * 70)

    roadmap = run_checkpointed(
        agent_name="roadmap_agent",
        schema=RoadmapResponse,
        inputs={
            "project_idea": state["project_idea"],
            "requirements": state["requirements"],
            "plan": state["plan"],
            "architecture": state["architecture"],
            "tech_stack": state["tech_stack"],
            "database_design": state["database_design"]
        },
        generator=lambda: generate_roadmap(
            state["requirements"],
            state["plan"],
            state["architecture"],
            state["tech_stack"],
            state["database_design"]
        )
    )

    print("✓ Roadmap generated")

    return {
        "roadmap": roadmap
    }


# ============================================================
# PROJECT BUILDER AGENT
# ============================================================

def application_spec_node(state: SDLCState):

    print("\n" + "=" * 70)
    print(" APPLICATION SPECIFICATION AGENT")
    print("=" * 70)

    specification = run_checkpointed(
        agent_name="application_spec_agent",
        schema=ApplicationSpecResponse,
        inputs={
            "project_idea": state["project_idea"],
            "requirements": state["requirements"],
            "database_design": state["database_design"],
            "coverage_contract": state["coverage_contract"]
        },
        generator=lambda: generate_application_spec(
            state["requirements"],
            state["database_design"],
            project_idea=state["project_idea"],
            coverage_contract=state["coverage_contract"]
        )
    )

    print(
        "Business operations generated:",
        len(specification.operations)
    )

    return {
        "application_spec": specification
    }


def project_builder_node(state: SDLCState):

    print("\n" + "=" * 70)
    print(" PROJECT BUILDER AGENT")
    print("=" * 70)

    print("\nGenerating project files...")

    # --------------------------------------------------------
    # Generate project source files
    # --------------------------------------------------------

    coverage_report = require_coverage(
        state["coverage_contract"],
        state["database_design"],
        state["application_spec"]
    )

    print("FINAL REQUIREMENT COVERAGE PASSED")

    if coverage_report.unsupported_requirements:
        print(
            "Unsupported requirements:",
            coverage_report.unsupported_requirements
        )

    project_data = generate_project_files(
        requirements=state["requirements"],
        plan=state["plan"],
        architecture=state["architecture"],
        tech_stack=state["tech_stack"],
        database_design=state["database_design"],
        roadmap=state["roadmap"],
    )

    project_data = extend_project_with_operations(
        project_data,
        state["application_spec"]
    )

    print("Business logic and operation frontend generated")

    file_count = len(
        project_data.get(
            "files",
            []
        )
    )

    print(
        f"\n✓ Generated {file_count} project files"
    )

    # --------------------------------------------------------
    # Create project directory
    # --------------------------------------------------------

    project_data["project_name"] += (
        "_" + uuid4().hex[:12]
    )

    project_path = create_project_directory(
        project_data
    )

    print(
        "\n✓ Project directory created:"
    )

    print(
        project_path
    )

    # --------------------------------------------------------
    # Create ZIP
    # --------------------------------------------------------

    zip_path = create_project_zip(
        project_path
    )

    print(
        "\n✓ ZIP file created:"
    )

    print(
        zip_path
    )

    # --------------------------------------------------------
    # Final project information
    # --------------------------------------------------------

    generated_project = {
        "project_name": project_data[
            "project_name"
        ],

        "project_path": str(
            project_path
        ),

        "zip_path": str(
            zip_path
        ),

        "file_count": file_count,
        "operation_count": len(
            state["application_spec"].operations
        ),
        "generation_type": "functional_business_application",
    }

    print("\n" + "=" * 70)
    print(" PROJECT BUILDER COMPLETED")
    print("=" * 70)

    print(
        f"\nProject Name : "
        f"{generated_project['project_name']}"
    )

    print(
        f"Files        : "
        f"{generated_project['file_count']}"
    )

    print(
        f"Project Path : "
        f"{generated_project['project_path']}"
    )

    print(
        f"ZIP Path     : "
        f"{generated_project['zip_path']}"
    )

    # --------------------------------------------------------
    # Return generated project to LangGraph state
    # --------------------------------------------------------

    return {
        "generated_project": generated_project
    }


# ============================================================
# BUILD LANGGRAPH WORKFLOW
# ============================================================

def mcp_validation_node(state: SDLCState):

    from app.mcp.client import validate_project_with_mcp
    from app.mcp.validation_policy import validation_passed

    print("\n" + "=" * 70)
    print(" MCP VALIDATION NODE")
    print("=" * 70)

    project = state["generated_project"]
    project_name = project["project_name"]

    print("Validating project:", project_name)

    report = validate_project_with_mcp(project_name)

    if report.get("passed") is not True:

        failed = [
            item.get("tool")
            for item in report.get("reports", [])
            if not item.get("passed")
        ]

        raise RuntimeError(
            f"MCP project validation failed: {failed}"
        )

    if not validation_passed(report):
        raise RuntimeError(
            "Incomplete MCP validation"
        )

    print("\nMCP VALIDATION PASSED")
    print("Tools discovered:", report["tools_discovered"])
    print("Tools executed:", report["tools_executed"])
    print("Tools passed:", report["tools_passed"])
    print("Tools failed:", report["tools_failed"])

    from app.mcp.approval import save_approval

    save_approval(project_name, report)

    print("MCP ZIP APPROVAL SAVED")

    return {
        "mcp_validation": report
    }


def build_workflow():

    workflow = StateGraph(
        SDLCState
    )

    # ========================================================
    # ADD AGENTS
    # ========================================================

    workflow.add_node(
        "requirement_agent",
        requirement_node
    )

    workflow.add_node(
        "planner_agent",
        planner_node
    )

    workflow.add_node(
        "architecture_agent",
        architecture_node
    )

    workflow.add_node(
        "tech_stack_agent",
        tech_stack_node
    )

    workflow.add_node(
        "database_agent",
        database_node
    )

    workflow.add_node(
        "roadmap_agent",
        roadmap_node
    )

    workflow.add_node(
        "application_spec_agent",
        application_spec_node
    )

    workflow.add_node(
        "project_builder_agent",
        project_builder_node
    )

    workflow.add_node(
        "mcp_validation",
        mcp_validation_node
    )

    # ========================================================
    # WORKFLOW CONNECTIONS
    # ========================================================

    workflow.add_edge(
        START,
        "requirement_agent"
    )

    workflow.add_edge(
        "requirement_agent",
        "planner_agent"
    )

    workflow.add_edge(
        "planner_agent",
        "architecture_agent"
    )

    workflow.add_edge(
        "architecture_agent",
        "tech_stack_agent"
    )

    workflow.add_edge(
        "tech_stack_agent",
        "database_agent"
    )

    workflow.add_edge(
        "database_agent",
        "roadmap_agent"
    )

    workflow.add_edge(
        "roadmap_agent",
        "application_spec_agent"
    )

    workflow.add_edge(
        "application_spec_agent",
        "project_builder_agent"
    )

    workflow.add_edge(
        "project_builder_agent",
        "mcp_validation"
    )

    workflow.add_edge(
        "mcp_validation",
        END
    )

    # ========================================================
    # COMPILE
    # ========================================================

    return workflow.compile()