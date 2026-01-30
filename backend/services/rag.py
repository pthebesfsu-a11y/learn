import os
from typing import List
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from rank_bm25 import BM25Okapi
import re

class RAGService:
    def __init__(self):
        self.chunks = []
        self.bm25 = None
        self.persist_directory = "./data/textbook_cache"
        if not os.path.exists(self.persist_directory):
            os.makedirs(self.persist_directory)

    async def process_pdf(self, file_path: str):
        # 1. Load PDF
        loader = PyPDFLoader(file_path)
        documents = loader.load()

        # 2. Split into chapters and chunks
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=2000,  # Increased chunk size for better context
            chunk_overlap=200
        )
        
        raw_chunks = text_splitter.split_documents(documents)
        
        # 3. Add metadata (Chapter Group ID) and consolidate
        current_chapter = "General"
        self.chunks = []
        
        for chunk in raw_chunks:
            # Enhanced heuristic for chapter detection
            # Looks for "Chapter X" or "Unit X" at the start of the chunk
            content_start = chunk.page_content[:50].strip()
            if re.match(r"^(Chapter|Unit|Section)\s+\d+", content_start, re.IGNORECASE):
                current_chapter = content_start.split('\n')[0].strip()
            
            chunk.metadata["chapter_id"] = current_chapter
            self.chunks.append(chunk)

        # 4. Initialize BM25 (Pure Python, no C-extensions needed like Chroma)
        tokenized_corpus = [self._tokenize(doc.page_content) for doc in self.chunks]
        self.bm25 = BM25Okapi(tokenized_corpus)
        
        return {"status": "success", "chunks": len(self.chunks), "chapters": self.get_chapters()}

    def _tokenize(self, text: str):
        return re.sub(r'[^\w\s]', '', text.lower()).split()

    def get_chapters(self) -> List[str]:
        """Returns a list of unique chapter IDs found."""
        return sorted(list(set(c.metadata["chapter_id"] for c in self.chunks)))
    
    def get_chapter_content(self, chapter_id: str) -> str:
        """Retrieves all text content for a specific chapter."""
        chapter_chunks = [c for c in self.chunks if c.metadata.get("chapter_id") == chapter_id]
        # sort by some method if possible, but documents list order usually preserves checks
        return "\n\n".join([c.page_content for c in chapter_chunks])

    def query(self, text: str, chapter_id: str = None):
        if not self.bm25:
            return []
        
        tokenized_query = self._tokenize(text)
        
        # Filter chunks by chapter if provided
        filtered_indices = [i for i, c in enumerate(self.chunks) 
                            if not chapter_id or chapter_id == "General" or c.metadata.get("chapter_id") == chapter_id]
            
        if not filtered_indices:
            return []

        # Get scores for all docs
        scores = self.bm25.get_scores(tokenized_query)
        
        # Filter scores and chunks together
        scored_chunks = []
        for i in filtered_indices:
            scored_chunks.append((self.chunks[i], scores[i]))
            
        # Sort by score descending
        scored_chunks.sort(key=lambda x: x[1], reverse=True)
        
        # Return top 4 chunks
        return [chunk for chunk, score in scored_chunks[:4]]
