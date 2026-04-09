import logging
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings

logger = logging.getLogger(__name__)

class RaceVectorStore:
    """
    Manages the spatial embeddings and approximate nearest neighbor (ANN) retrieval 
    for real-time lap variables using ChromaDB and SentenceTransformers.
    """
    def __init__(self, persist_directory: str = "./data/chroma_db"):
        # We enforce a purely local, open-source 384-dimensional network 
        # (avoiding external API lag associated with OpenAI).
        self.embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        self.persist_directory = persist_directory
        self.db = None
        
    def initialize_collection(self, texts: list[str], metadatas: list[dict], collection_name: str):
        """
        Embeds the telemetry NLP structures into localized Chroma nodes.
        """
        logger.info(f"Injecting {len(texts)} vectorized structures into {collection_name} Chroma partition.")
        self.db = Chroma.from_texts(
            texts=texts,
            embedding=self.embeddings,
            metadatas=metadatas,
            collection_name=collection_name,
            persist_directory=self.persist_directory
        )
        
    def retrieve_context(self, query: str, k: int = 5) -> str:
        """
        Executes Cosine Similarity matrices to fetch strictly the 'k' most 
        relevant telemetry instances matching the LLM queries constraint.
        """
        if not self.db:
            logger.warning("Attempted vector retrieval on uninitialized DB.")
            return "No race context loaded."
            
        docs = self.db.similarity_search(query, k=k)
        
        # Merge the top vectors sequentially ensuring zero context pollution
        return "\n".join([d.page_content for d in docs])
