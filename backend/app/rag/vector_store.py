from pathlib import Path

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma


# ============================================================
# PROJECT DIRECTORIES
# ============================================================

# index_knowledge.py
#     ↓
# app/
#     ↓
# backend/
#
# Therefore parents[2] = backend/

BASE_DIR = Path(__file__).resolve().parents[2]

KNOWLEDGE_BASE_DIR = BASE_DIR / "knowledge_base"
CHROMA_DIR = BASE_DIR / "chroma_db"


# ============================================================
# LOAD KNOWLEDGE BASE DOCUMENTS
# ============================================================

def load_documents():

    documents = []

    if not KNOWLEDGE_BASE_DIR.exists():

        print(
            f"❌ Knowledge base directory not found:\n"
            f"{KNOWLEDGE_BASE_DIR}"
        )

        return documents

    txt_files = list(
        KNOWLEDGE_BASE_DIR.rglob("*.txt")
    )

    print(
        f"Found {len(txt_files)} knowledge files."
    )

    for file_path in txt_files:

        try:

            content = file_path.read_text(
                encoding="utf-8"
            )

            if not content.strip():
                print(
                    f"⚠️ Skipping empty file: {file_path.name}"
                )
                continue

            documents.append(
                Document(
                    page_content=content,
                    metadata={
                        "source": str(file_path),
                        "filename": file_path.name
                    }
                )
            )

            print(
                f"✓ Loaded: {file_path.name}"
            )

        except Exception as e:

            print(
                f"❌ Failed to read "
                f"{file_path.name}: {e}"
            )

    return documents


# ============================================================
# CREATE VECTOR STORE
# ============================================================

def create_vector_store():

    print("\n===================================")
    print("      ENTERPRISE RAG INDEXER")
    print("===================================\n")

    # --------------------------------------------------------
    # Load documents
    # --------------------------------------------------------

    documents = load_documents()

    if not documents:

        print(
            "\n❌ No knowledge documents found."
        )

        print(
            f"\nExpected knowledge base location:"
        )

        print(
            KNOWLEDGE_BASE_DIR
        )

        return None

    print(
        f"\n✓ Loaded {len(documents)} knowledge documents."
    )

    # --------------------------------------------------------
    # Split documents into chunks
    # --------------------------------------------------------

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=100
    )

    chunks = splitter.split_documents(
        documents
    )

    print(
        f"✓ Created {len(chunks)} document chunks."
    )

    # --------------------------------------------------------
    # Create embeddings
    # --------------------------------------------------------

    print(
        "\nLoading embedding model..."
    )

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    print(
        "✓ Embedding model loaded."
    )

    # --------------------------------------------------------
    # Create ChromaDB vector store
    # --------------------------------------------------------

    print(
        "\nCreating ChromaDB vector store..."
    )

    CHROMA_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=str(CHROMA_DIR),
        collection_name="enterprise_knowledge"
    )

    print(
        "\n==================================="
    )

    print(
        "   VECTOR STORE CREATED SUCCESSFULLY"
    )

    print(
        "==================================="
    )

    print(
        f"\nLocation:"
    )

    print(
        CHROMA_DIR
    )

    print(
        f"\nCollection:"
    )

    print(
        "enterprise_knowledge"
    )

    print(
        f"\nDocuments:"
    )

    print(
        len(documents)
    )

    print(
        f"\nChunks:"
    )

    print(
        len(chunks)
    )

    return vector_store


# ============================================================
# RUN INDEXER DIRECTLY
# ============================================================

if __name__ == "__main__":

    create_vector_store()