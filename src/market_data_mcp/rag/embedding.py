"""FastEmbed behind LlamaIndex's interface (its own add-on does not support Python 3.14)."""

from fastembed import TextEmbedding
from llama_index.core.embeddings import BaseEmbedding
from pydantic import PrivateAttr

MODEL = "BAAI/bge-small-en-v1.5"
CACHE = ".models"


class LocalEmbedding(BaseEmbedding):
    _model: TextEmbedding = PrivateAttr()

    def __init__(self):
        super().__init__(model_name=MODEL, embed_batch_size=128)
        self._model = TextEmbedding(MODEL, cache_dir=CACHE)

    def _get_text_embeddings(self, texts: list[str]) -> list[list[float]]:
        return [v.tolist() for v in self._model.passage_embed(texts)]

    def _get_text_embedding(self, text: str) -> list[float]:
        return self._get_text_embeddings([text])[0]

    def _get_query_embedding(self, query: str) -> list[float]:
        return next(iter(self._model.query_embed(query))).tolist()

    async def _aget_query_embedding(self, query: str) -> list[float]:
        return self._get_query_embedding(query)
