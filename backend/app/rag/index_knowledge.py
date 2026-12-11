from app.rag.vector_store import create_vector_store


if __name__ == "__main__":

    print("===================================")
    print(" ENTERPRISE KNOWLEDGE BASE INDEXER ")
    print("===================================")

    create_vector_store()

    print()
    print("Knowledge base indexing completed.")