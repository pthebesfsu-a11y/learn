import os
from typing import List
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings
import re

class RAGService:
    def __init__(self):
        self.chunks = []
        self.vectorstore = None
        self.persist_directory = "./data/textbook_cache"
        if not os.path.exists(self.persist_directory):
            os.makedirs(self.persist_directory)

        # Initialize OpenAI embeddings
        self.embeddings = OpenAIEmbeddings(
            model="text-embedding-3-small"  # Cost-effective, high quality
        )

        # Load existing vectorstore from disk if it exists
        self._load_vectorstore()

    def _load_vectorstore(self):
        """Load persisted Chroma vectorstore from disk."""
        if os.path.exists(self.persist_directory) and os.listdir(self.persist_directory):
            try:
                self.vectorstore = Chroma(
                    persist_directory=self.persist_directory,
                    embedding_function=self.embeddings,
                    collection_name="textbook_chunks"
                )
                # Load chunks metadata from the collection
                collection = self.vectorstore._collection
                metadatas = collection.get(include=["metadatas"])["metadatas"]
                self.chunks = []
                for meta in metadatas:
                    from langchain.schema import Document
                    doc = Document(page_content="", metadata=meta)
                    self.chunks.append(doc)
                print(f"Loaded existing vectorstore with {len(self.chunks)} chunks from disk")
            except Exception as e:
                print(f"Failed to load vectorstore: {e}")
                self.vectorstore = None

    async def process_pdf(self, file_path: str):
        # 0. Clear existing data for fresh processing
        self.vectorstore = None
        self.chunks = []
        if os.path.exists(self.persist_directory):
            import shutil
            shutil.rmtree(self.persist_directory)
        os.makedirs(self.persist_directory)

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
        # Pass 1: Discover all chapters with full titles
        chapter_registry = []
        for idx, chunk in enumerate(raw_chunks):
            first_lines = '\n'.join(chunk.page_content.split('\n')[:5]).strip()
            match = re.match(r"^(Chapter|Unit|Section)\s+(\d+)[\s:]*(.*)$",
                           first_lines, re.IGNORECASE | re.MULTILINE)
            if match:
                prefix = match.group(1)
                number = int(match.group(2))
                subtitle = match.group(3).strip()
                full_title = f"{prefix} {number}"
                if subtitle:
                    full_title += f": {subtitle}"
                chapter_registry.append({
                    'title': full_title,
                    'number': number,
                    'chunk_index': idx
                })

        # Sort by chapter number
        chapter_registry.sort(key=lambda c: c['number'])

        # Pass 2: Assign chunks to chapters
        # Create a mapping of chunk index to chapter title
        index_to_chapter = {}
        for chapter in chapter_registry:
            index_to_chapter[chapter['chunk_index']] = chapter['title']

        self.chunks = []
        current_chapter = "General"
        for idx, chunk in enumerate(raw_chunks):
            # Check if this chunk starts a new chapter
            if idx in index_to_chapter:
                current_chapter = index_to_chapter[idx]
            chunk.metadata["chapter_id"] = current_chapter
            self.chunks.append(chunk)

        # 4. Create Chroma vector store with semantic embeddings
        print(f"Creating embeddings for {len(self.chunks)} chunks...")
        self.vectorstore = Chroma.from_documents(
            documents=self.chunks,
            embedding=self.embeddings,
            persist_directory=self.persist_directory,
            collection_name="textbook_chunks"
        )
        print("Embeddings created and stored in Chroma!")

        return {"status": "success", "chunks": len(self.chunks), "chapters": self.get_chapters()}

    def get_chapters(self) -> List[str]:
        """Returns a list of unique chapter IDs found."""
        chapter_set = set(c.metadata["chapter_id"] for c in self.chunks)
        chapters = [ch for ch in chapter_set if ch != "General"]

        # Extract numeric value for sorting
        def extract_number(chapter_str):
            match = re.search(r'\d+', chapter_str)
            return int(match.group()) if match else 0

        chapters.sort(key=extract_number)

        # Add General at end if exists
        if "General" in chapter_set:
            chapters.append("General")

        return chapters

    def get_chapter_content(self, chapter_id: str) -> str:
        """Retrieves all text content for a specific chapter."""
        chapter_chunks = [c for c in self.chunks if c.metadata.get("chapter_id") == chapter_id]
        chapter_chunks.sort(key=lambda c: c.metadata.get('page', 0))
        return "\n\n".join([c.page_content for c in chapter_chunks])

    def query(self, text: str, chapter_id: str = None):
        """
        Semantic search using Chroma vector store.
        Returns top 4 most relevant chunks based on semantic similarity.
        """
        if not self.vectorstore:
            return []

        # Build metadata filter for chapter if provided
        filter_dict = None
        if chapter_id and chapter_id != "General":
            filter_dict = {"chapter_id": chapter_id}

        # Perform semantic search
        # similarity_search_with_score returns (Document, score) tuples
        results = self.vectorstore.similarity_search_with_score(
            text,
            k=4,
            filter=filter_dict
        )

        # Extract just the documents (not scores)
        return [doc for doc, score in results]
