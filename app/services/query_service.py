from typing import AsyncGenerator, Any
from google import genai
from google.genai import types
from app.services.search_service import search_service
from app.database import db_pool 

class QueryService:
    def __init__(self):
        # We use .aio for all asynchronous non-blocking model streaming loops
        self.client = genai.Client()

    async def get_chat_history(self, session_id: str, limit: int = 6) -> list[dict[str, Any]]:
        """Fetches the last N turns of context for this specific session."""
        query = """
            SELECT role, content FROM chat_history 
            WHERE session_id = :session_id 
            ORDER BY created_at ASC LIMIT :limit
        """
        records = await db_pool.fetch_all(query, {"session_id": session_id, "limit": limit})
        return [dict(record) for record in records]

    async def save_chat_message(self, session_id: str, role: str, content: str):
        """Persists a new interaction leg into the database memory tier."""
        query = """
            INSERT INTO chat_history (session_id, role, content) 
            VALUES (:session_id, :role, :content)
        """
        await db_pool.execute(query, {"session_id": session_id, "role": role, "content": content})

    async def answer_question_stream(self, question: str, session_id: str) -> AsyncGenerator[str, None]:
        """
        Retrieves context via hybrid search, appends database session memory,
        and streams tokens back asynchronously via a generator.
        """
        # 1. Fetch exact keywords + conceptual matches via Hybrid Search
        relevant_chunks = await search_service.hybrid_search(query=question, limit=3)
        
        context_text = "\n\n".join([
            f"[Doc Chunk]: {chunk['chunk_content']}" for chunk in relevant_chunks
        ])

        # 2. Build the baseline system strict prompt instruction
        system_instruction = (
            "You are a technical solar fleet operations assistant. Answer the user using ONLY the provided document chunks.\n"
            "If the answer cannot be found literally in the chunks, say: 'Factual reference missing in fleet logs.'\n\n"
            f"Current Valid Document Chunks:\n{context_text}"
        )

        # 3. Pull previous chat lines from DB memory
        past_turns = await self.get_chat_history(session_id)
        
        # 4. Construct structural content payload array for the Gemini API
        contents = []
        for turn in past_turns:
            contents.append(types.Content(
                role=turn["role"],
                parts=[types.Part.from_text(text=turn["content"])]
            ))
        
        # Append the current inbound question
        contents.append(types.Content(
            role="user",
            parts=[types.Part.from_text(text=question)]
        ))

        # 5. Save user message to database instantly
        await self.save_chat_message(session_id, "user", question)

        # 6. Initialize the Async Stream loop
        full_response_accumulator = []
        
        async for chunk in await self.client.aio.models.generate_content_stream(
            model='gemini-2.5-flash',
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=0.0
            )
        ):
            if chunk.text:
                full_response_accumulator.append(chunk.text)
                # Yield the raw text slice instantly to the FastAPI pipeline
                yield chunk.text

        # 7. Once the generator finishes streaming, commit the complete model answer to memory
        complete_ai_answer = "".join(full_response_accumulator)
        await self.save_chat_message(session_id, "model", complete_ai_answer)

query_service = QueryService()