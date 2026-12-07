import os
from operator import itemgetter

from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_chroma import Chroma
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnableLambda
from langchain_core.output_parsers import JsonOutputParser

class EvaluatorService:

    def __init__(self):
        self.questionsCounter = 0
        self.scoreCounter = 0
        self.batchCounter = 0
        
        self.embedding = OpenAIEmbeddings(
            openai_api_key=os.getenv("OPENAI_API_KEY")
        )

        self.vectorstore = Chroma(
            persist_directory="./chroma_db",
            embedding_function=self.embedding,
            collection_name="cv_documents"
        )

        self.chat = ChatOpenAI(
            model="gpt-4o-mini",
            max_tokens=500,
            max_retries=3,
            timeout=60
        )

        self.prompt = PromptTemplate.from_template("""
            You are given requirements and a context.

            Requirements:
            {question}

            Context:
            {context}

            For each requirement, assign a score:

            * 0 = not present
            * 1 = minimal evidence
            * 2 = sufficient evidence

            Rules:

            * Use only the context.
            * Do not assume anything.
            * Evaluate each requirement independently.
            * Return only a JSON list with:

            * requirement
            * score
            * No explanations.
        """)

    def accumulate_scores(self, chunk):
        for item in chunk:
            self.questionsCounter = self.questionsCounter + 1
            self.scoreCounter = self.scoreCounter + item["score"]


    def get_score_percentage(self):
        if self.questionsCounter == 0:
            return 0.0

        max_score = self.questionsCounter * 2
        percentage = (self.scoreCounter / max_score) * 100

        return round(percentage, 2)

    def debug_prompt(self, x):
        # print(f"\n🔥 ----- PROMPT INPUT TO LLM: ----- \n{self.batchCounter}")
        # self.batchCounter += 1
        # print(x)
        return x

    def retrieve_docs(self, batch, retriever):
        all_docs = []

        # Search ChromaDB separately for each requirement
        for requirement in batch:
            print(" @@@@@@@@@@@@@ requirement: ", requirement)

            docs = retriever.invoke(requirement)

            print(" ############# docs found: ", docs)

            all_docs.extend(docs)

        # Deduplicate documents using their ChromaDB IDs
        unique_docs = {}

        for doc in all_docs:
            unique_docs[doc.id] = doc

        print(f"Total retrieved documents: {len(all_docs)}")
        print(f"Unique documents after deduplication: {len(unique_docs)}")

        return list(unique_docs.values())

    def get_context_from_docs(self, docs):
        return "\n\n".join(
            doc.page_content for doc in docs
        )

    def get_question_from_batch(self, batch):
        return "\n".join(
            f"{i + 1}. {requirement}"
            for i, requirement in enumerate(batch)
        )

    def evaluate_batches(self, batches, cv_id):

        cv_id = cv_id.strip()

        retriever = self.vectorstore.as_retriever(
            search_type="mmr",
            search_kwargs={
                "k": 3,
                "lambda_mult": 0.7,
                "filter": {"cv_id": cv_id}
            }
        )

        chain = (
            {
                "context": (
                    itemgetter("batch")
                    | RunnableLambda(
                        lambda batch: self.retrieve_docs(batch, retriever)
                    )
                    | RunnableLambda(self.get_context_from_docs)
                ),

                "question": (
                    itemgetter("batch")
                    | RunnableLambda(self.get_question_from_batch)
                )
            }
            | self.prompt
            | RunnableLambda(self.debug_prompt)
            | self.chat
            | JsonOutputParser()
        )

        results = []

        for batch in batches:
            try:                
                result = chain.invoke({"batch": batch})

                self.accumulate_scores(result)
                results.append(result)
            except Exception as exc:
                print(
                    f"CV evaluation failed. "
                    f"CV ID: {cv_id}. "
                    f"Error type: {type(exc).__name__}. "
                    f"Error: {exc}"
                )

                raise RuntimeError(
                    f"CV evaluation failed for CV ID {cv_id}, "
                    f"batch: {batch}"
                ) from exc

        return self.get_score_percentage()
