from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma
from langchain_core.documents import Document
import os


class RAGService:

    def __init__(self):
        self.embedding = OpenAIEmbeddings(
            openai_api_key=os.getenv("OPENAI_API_KEY")
        )

        self.vectorstore = Chroma(
            persist_directory="./chroma_db",
            embedding_function=self.embedding,
            collection_name="cv_documents"
        )

    def store_document(self, text, cv_id):

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=50
        )

        chunks = splitter.split_text(text)

        # 🔥 CLEAN TEXT
        cleaned_chunks = [
            ' '.join(chunk.split())
            for chunk in chunks
        ]

        # 🔥 Convert to LangChain Documents (IMPORTANT)
        documents = [
            Document(
                page_content=chunk,
                metadata={"cv_id": cv_id}
            )
            for chunk in cleaned_chunks
        ]

        # 🔥 Add to Chroma
        self.vectorstore.add_documents(
            documents=documents,
            ids=[f"{cv_id}_{i}" for i in range(len(documents))]
        )