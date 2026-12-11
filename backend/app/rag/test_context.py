from app.rag.context import retrieve_enterprise_context


query = """
Design the architecture for an enterprise food delivery application.
What backend, database, API, authentication, security and deployment
standards should be followed?
"""


context = retrieve_enterprise_context(query)


print("\n===================================")
print(" ENTERPRISE RAG CONTEXT")
print("===================================\n")

print(context)