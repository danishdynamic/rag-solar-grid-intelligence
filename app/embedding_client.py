from __future__ import annotations

import asyncio
import logging

from fastapi import HTTPException
from google import genai
from google.genai import types

from app.config import settings

logger = logging.getLogger(__name__)


class StructuralEmbeddingClient:
    """
    Gemini embedding service.

    Executes blocking Gemini SDK calls in a worker thread so that
    FastAPI's event loop remains responsive.
    """

    def __init__(self) -> None:
        self.client = genai.Client(
            api_key=settings.GEMINI_API_KEY
        )
        self.model = settings.EMBEDDING_MODEL

    async def generate_embeddings(
        self,
        texts: list[str],
    ) -> list[list[float]]:
        """
        Generate embeddings for a collection of texts.

        Args:
            texts: List of text chunks.

        Returns:
            List of embedding vectors.
        """

        if not texts:
            return []

        try:
            loop = asyncio.get_running_loop()

            return await loop.run_in_executor(
                None,
                self._generate_embeddings_sync,
                texts,
            )

        except HTTPException:
            raise

        except Exception as exc:
            logger.exception(
                "Unexpected embedding generation failure"
            )

            raise HTTPException(
                status_code=500,
                detail="Embedding generation failed.",
            ) from exc

    def _generate_embeddings_sync(
        self,
        texts: list[str],
    ) -> list[list[float]]:
        """
        Synchronous Gemini embedding execution.
        Runs inside a worker thread.
        """

        embeddings: list[list[float]] = []

        for index, text in enumerate(texts):
            if not text or not text.strip():
                raise HTTPException(
                    status_code=400,
                    detail=f"Text at index {index} is empty.",
                )

            try:
                response = self.client.models.embed_content(
                    model=self.model,
                    contents=text,
                    config=types.EmbedContentConfig(output_dimensionality=768)
                )

                response_embeddings = response.embeddings

                if not response_embeddings:
                    raise ValueError(
                        "Gemini returned no embeddings."
                    )

                first_embedding = response_embeddings[0]

                if first_embedding.values is None:
                    raise ValueError(
                        "Gemini returned null embedding values."
                    )

                embeddings.append(
                    list(first_embedding.values)
                )

            except HTTPException:
                raise

            except Exception as exc:
                logger.exception(
                    "Embedding request failed for text index %s",
                    index,
                )

                raise HTTPException(
                    status_code=502,
                    detail="Embedding provider error.",
                ) from exc

        return embeddings


embedding_service = StructuralEmbeddingClient()