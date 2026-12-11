from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

from app.rag.vector_store import CHROMA_DIR


def get_retriever():

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    vector_store = Chroma(
        collection_name="enterprise_knowledge",
        persist_directory=str(CHROMA_DIR),
        embedding_function=embeddings
    )

    return vector_store.as_retriever(
        search_kwargs={"k": 4}
    )