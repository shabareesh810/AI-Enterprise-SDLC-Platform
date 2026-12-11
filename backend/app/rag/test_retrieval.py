from app.rag.retriever import get_retriever


retriever = get_retriever()

query = """
What backend framework, database, API style,
authentication method and containerization technology
are preferred for enterprise applications?
"""

documents = retriever.invoke(query)

print("\n===================================")
print(" RETRIEVED ENTERPRISE KNOWLEDGE")
print("===================================\n")

for i, document in enumerate(documents, start=1):

    print(f"--- Document {i} ---")
    print(document.page_content)

    print("\nSource:")
    print(document.metadata.get("source"))

    print() 