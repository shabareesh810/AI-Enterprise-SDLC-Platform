from app.agents.requirement_agent import generate_requirements
from app.agents.planner_agent import generate_plan
from app.agents.architecture_agent import generate_architecture
from app.agents.tech_stack_agent import generate_tech_stack


class SDLCOrchestrator:
    """
    Coordinates the AI agents responsible for
    generating the software development workflow.
    """

    def __init__(self):
        self.requirements = None
        self.plan = None
        self.architecture = None
        self.tech_stack = None

    def run(self, project_description: str):

        # -------------------------------------------------
        # STEP 1: Requirements
        # -------------------------------------------------

        print("\n===================================")
        print(" STEP 1: REQUIREMENTS ANALYSIS")
        print("===================================")

        self.requirements = generate_requirements(
            project_description
        )

        print("✓ Requirements generated")

        # -------------------------------------------------
        # STEP 2: Development Plan
        # -------------------------------------------------

        print("\n===================================")
        print(" STEP 2: DEVELOPMENT PLANNING")
        print("===================================")

        self.plan = generate_plan(
            self.requirements
        )

        print("✓ Development plan generated")

        # -------------------------------------------------
        # STEP 3: Architecture + RAG
        # -------------------------------------------------

        print("\n===================================")
        print(" STEP 3: ARCHITECTURE DESIGN")
        print("===================================")

        self.architecture = generate_architecture(
            self.requirements,
            self.plan
        )

        print("✓ Architecture generated")
        print("✓ Enterprise RAG knowledge applied")

        # -------------------------------------------------
        # STEP 4: Technology Stack
        # -------------------------------------------------

        print("\n===================================")
        print(" STEP 4: TECHNOLOGY STACK")
        print("===================================")

        self.tech_stack = generate_tech_stack(
            self.requirements,
            self.plan,
            self.architecture
        )

        print("✓ Technology stack generated")

        # -------------------------------------------------
        # Return complete workflow
        # -------------------------------------------------

        return {
            "requirements": self.requirements,
            "plan": self.plan,
            "architecture": self.architecture,
            "tech_stack": self.tech_stack
        }


def run_sdlc_workflow(project_description: str):

    orchestrator = SDLCOrchestrator()

    return orchestrator.run(
        project_description
    )