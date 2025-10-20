"""
Policy Agent - Retrieves business policies using RAG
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
    logger.warning("LangChain not available, using fallback policies")

class PolicyAgent:
    """Agent responsible for policy retrieval using RAG."""

    def __init__(self):
        """Initialize policy agent with RAG vector store."""
        self.vector_store = None

        if LANGCHAIN_AVAILABLE:
            try:
                self._init_policy_store()
            except Exception as e:
                logger.warning(f"Could not initialize policy store: {e}")

        logger.debug("Policy Agent initialized")

    def _init_policy_store(self):
        """Initialize vector store for policy documents."""
        vector_db_path = os.getenv('VECTOR_DB_PATH', './vector_store')

        try:
            embeddings = OpenAIEmbeddings(
                model=os.getenv('EMBEDDING_MODEL', 'text-embedding-ada-002')
            )

            if os.path.exists(vector_db_path):
                self.vector_store = Chroma(
                    persist_directory=vector_db_path,
                    embedding_function=embeddings,
                    collection_name="policies"
                )
                logger.debug("Policy vector store loaded")
        except Exception as e:
            logger.error(f"Error initializing policy store: {e}")

    def retrieve_policies(self, context: str, top_k: int = 4) -> List[str]:
        """
        Retrieve relevant policies based on context using RAG.

        Args:
            context: Context string describing the situation
            top_k: Number of policy documents to retrieve

        Returns:
            List of relevant policy text snippets
        """
        logger.debug(f"Retrieving policies for context: {context}")

        if self.vector_store:
            try:
                # Query vector store for relevant policies
                results = self.vector_store.similarity_search(
                    query=context,
                    k=top_k
                )

                policies = [doc.page_content for doc in results]
                logger.debug(f"Retrieved {len(policies)} policy documents")
                return policies
            except Exception as e:
                logger.warning(f"Policy retrieval failed: {e}, using fallback")

        # Fallback to hardcoded policies
        return self._fallback_policies(context)

    def _fallback_policies(self, context: str) -> List[str]:
        """
        Fallback hardcoded policies when vector store unavailable.
        """
        default_policies = [
            "Platinum customers receive priority allocation in all inventory conflicts.",
            "Gold customers receive priority over Silver and Bronze tiers.",
            "Partial fulfillment requires minimum 50% allocation or compensation offer.",
            "Substitutions must be equal or higher value than original SKU.",
            "High urgency orders receive 20% priority boost.",
            "Backorder limit is 14 days; beyond that, offer 10% discount.",
            "Return customers (3+ orders) receive 5% priority bonus.",
            "Out-of-stock high-demand items: offer waitlist with 15% discount."
        ]

        # Simple keyword matching for context-aware policy selection
        context_lower = context.lower()
        relevant_policies = []

        if 'platinum' in context_lower:
            relevant_policies.append(default_policies[0])
        if 'gold' in context_lower:
            relevant_policies.append(default_policies[1])

        # Always include core policies
        relevant_policies.extend([
            default_policies[2],  # Partial fulfillment
            default_policies[3],  # Substitutions
        ])

        return relevant_policies[:4]
