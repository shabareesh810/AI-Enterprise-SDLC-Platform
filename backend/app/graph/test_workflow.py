from app.graph.workflow import build_workflow


# ============================================================
# BUILD WORKFLOW
# ============================================================

graph = build_workflow()


# ============================================================
# INITIAL PROJECT IDEA
# ============================================================

initial_state = {
    "project_idea": "Build an online food delivery application"
}


# ============================================================
# RUN COMPLETE SDLC WORKFLOW
# ============================================================

print("\n🚀 Starting Enterprise SDLC Workflow...\n")

result = graph.invoke(initial_state)


# ============================================================
# REQUIREMENTS
# ============================================================

print("\n" + "=" * 70)
print("REQUIREMENTS")
print("=" * 70)

print(
    result["requirements"].model_dump_json(indent=2)
)


# ============================================================
# DEVELOPMENT PLAN
# ============================================================

print("\n" + "=" * 70)
print("DEVELOPMENT PLAN")
print("=" * 70)

print(
    result["plan"].model_dump_json(indent=2)
)


# ============================================================
# ARCHITECTURE
# ============================================================

print("\n" + "=" * 70)
print("ARCHITECTURE")
print("=" * 70)

print(
    result["architecture"].model_dump_json(indent=2)
)


# ============================================================
# TECHNOLOGY STACK
# ============================================================

print("\n" + "=" * 70)
print("TECHNOLOGY STACK")
print("=" * 70)

print(
    result["tech_stack"].model_dump_json(indent=2)
)

print("\n" + "=" * 70)
print("DATABASE DESIGN")
print("=" * 70)
print(result["database_design"].model_dump_json(indent=2))

# ============================================================
# ROADMAP
# ============================================================

print("\n" + "=" * 70)
print("IMPLEMENTATION ROADMAP")
print("=" * 70)

print(
    result["roadmap"].model_dump_json(indent=2)
)


# ============================================================
# WORKFLOW COMPLETE
# ============================================================

print("\n" + "=" * 70)
print("✅ COMPLETE SDLC WORKFLOW FINISHED")
print("=" * 70)
