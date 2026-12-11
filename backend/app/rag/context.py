from app.rag.retriever import get_retriever


def retrieve_enterprise_context(query: str) -> str:

    retriever = get_retriever()

    documents = retriever.invoke(query)

    if not documents:
        return "No relevant enterprise standards were found."

    context_parts = []

    for document in documents:

        source = document.metadata.get(
            "source",
            "Unknown"
        )

        context_parts.append(
            f"Source: {source}\n"
            f"{document.page_content}"
        )

    return "\n\n---\n\n".join(context_parts)