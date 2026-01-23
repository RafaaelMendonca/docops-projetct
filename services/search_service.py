"""Service de busca no Azure AI Search."""
import logging
from typing import Dict, List

from azure.core.credentials import AzureKeyCredential
from azure.search.documents import SearchClient

from config.settings import Settings


class SearchService:
    """Service responsável por consultas no Azure AI Search."""

    def __init__(self) -> None:
        self.logger = logging.getLogger(__name__)
        self.endpoint = Settings.AZURE_SEARCH_ENDPOINT
        self.api_key = Settings.AZURE_SEARCH_KEY
        self.index_name = Settings.AZURE_SEARCH_INDEX
        self.semantic_config = Settings.AZURE_SEARCH_SEMANTIC_CONFIG
        self.vectorizer_name = Settings.AZURE_SEARCH_VECTORIZE_NAME
        self.top_k = Settings.AZURE_SEARCH_TOP_K

        if not (self.endpoint and self.api_key and self.index_name):
            raise ValueError("Azure AI Search não configurado (endpoint/key/index).")

        self.client = SearchClient(
            endpoint=self.endpoint,
            index_name=self.index_name,
            credential=AzureKeyCredential(self.api_key),
        )

    def semantic_search(self, query: str, top_k: int = None) -> List[Dict]:
        """Executa busca semântica (sem vetores) e retorna trechos relevantes."""
        k = top_k or self.top_k

        self.logger.info("Executando busca semântica no Azure AI Search")
        results = self.client.search(
            search_text=query,
            query_type="semantic" if self.semantic_config else "simple",
            semantic_configuration_name=self.semantic_config or None,
            select=["chunk", "title", "parent_id", "chunk_id"],
            top=k,
        )

        items: List[Dict] = []
        for result in results:
            items.append(
                {
                    "chunk": result.get("chunk", ""),
                    "title": result.get("title", ""),
                    "parent_id": result.get("parent_id", ""),
                    "chunk_id": result.get("chunk_id", ""),
                }
            )
        return items
