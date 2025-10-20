"""
Recommendation Agent - Suggests SKU substitutions using embeddings
"""
import os
from typing import List
from loguru import logger

try:
    from langchain_openai import OpenAIEmbeddings
    from langchain_community.vectorstores import Chroma
    LANGCHAIN_AVAILABLE = True
except ImportError:
    LANGCHAIN_AVAILABLE = False
    logger.warning("LangChain not available, using fallback recommendations")

class RecommendationAgent:
    """Agent responsible for intelligent SKU substitution recommendations."""

    def __init__(self):
        """Initialize recommendation agent with vector store."""
        self.vector_store = None

        if LANGCHAIN_AVAILABLE:
            try:
                self._init_vector_store()
            except Exception as e:
                logger.warning(f"Could not initialize vector store: {e}")

        logger.debug("Recommendation Agent initialized")

    def _init_vector_store(self):
        """Initialize vector store for embeddings."""
        vector_db_path = os.getenv('VECTOR_DB_PATH', './vector_store')

        try:
            embeddings = OpenAIEmbeddings(
                model=os.getenv('EMBEDDING_MODEL', 'text-embedding-ada-002')
            )

            # Try to load existing vector store
            if os.path.exists(vector_db_path):
                self.vector_store = Chroma(
                    persist_directory=vector_db_path,
                    embedding_function=embeddings
                )
                logger.debug(f"Loaded vector store from {vector_db_path}")
            else:
                logger.info(f"Vector store not found at {vector_db_path}")
        except Exception as e:
            logger.error(f"Error initializing vector store: {e}")

    def suggest_substitutions(self, sku: str, top_k: int = 3) -> List[str]:
        """
        Suggest alternative SKUs using vector similarity.

        Args:
            sku: Original SKU that needs substitution
            top_k: Number of suggestions to return

        Returns:
            List of alternative SKU identifiers
        """
        logger.debug(f"Finding substitutions for {sku}")

        if self.vector_store:
            try:
                # Query vector store for similar products
                results = self.vector_store.similarity_search(
                    query=sku,
                    k=top_k
                )

                substitutes = [doc.metadata.get('sku') for doc in results if doc.metadata.get('sku') != sku]
                logger.debug(f"Found substitutes: {substitutes}")
                return substitutes[:top_k]
            except Exception as e:
                logger.warning(f"Vector search failed: {e}, using fallback")

        # Fallback: rule-based substitutions
        return self._fallback_substitutions(sku, top_k)

    def _fallback_substitutions(self, sku: str, top_k: int) -> List[str]:
        """
        Fallback rule-based substitutions when vector store unavailable.

        This would be replaced with actual business logic or database queries.
        """
        # Simple rule: suggest variations of SKU
        base = sku.rsplit('-', 1)[0] if '-' in sku else sku

        substitutes = [
            f"{base}-ALT1",
            f"{base}-ALT2",
            f"{base}-PLUS"
        ]

        return substitutes[:top_k]
