from pydantic import BaseModel
from typing import List
import tiktoken

class ChildChunk(BaseModel):
    chunk_index: int
    content: str

class DocumentPartition(BaseModel):
    parent_content: str
    children: List[ChildChunk]

class TokenDocumentParser:
    def __init__(self, chunk_size: int = 200, chunk_overlap: int = 50):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.encoder = tiktoken.get_encoding("cl100k_base")

    def process_document(self, content: str) -> List[DocumentPartition]:
        tokens = self.encoder.encode(content)
        partitions = []
        children = []
        chunk_idx = 0
        
        for i in range(0, len(tokens), self.chunk_size - self.chunk_overlap):
            window_tokens = tokens[i : i + self.chunk_size]
            chunk_text = self.encoder.decode(window_tokens)
            children.append(ChildChunk(chunk_index=chunk_idx, content=chunk_text))
            chunk_idx += 1
            if len(window_tokens) < self.chunk_size:
                break

        partitions.append(DocumentPartition(parent_content=content, children=children))
        return partitions

parser = TokenDocumentParser()