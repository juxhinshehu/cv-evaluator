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
        
        self.embedding = OpenAIEmbeddings(
            openai_api_key=os.getenv("OPENAI_API_KEY")
        )

        self.vectorstore = Chroma(
            persist_directory="./chroma_db",
            embedding_function=self.embedding,
            collection_name="cv_documents"
        )

        self.chat = ChatOpenAI(
            model="gpt-4",
            max_tokens=500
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

    def evaluate_chunk(self, chunk):
        print(' ---------------- ')
        for item in chunk:
            print(type(item))
            print(item)
            self.questionsCounter = self.questionsCounter + 1
            self.scoreCounter = self.scoreCounter + item["score"]


    def get_score_percentage(self):
        if self.questionsCounter == 0:
            return 0.0

        max_score = self.questionsCounter * 2
        percentage = (self.scoreCounter / max_score) * 100

        return round(percentage, 2)

    def debug_prompt(self, x):
        print("\n🔥 PROMPT INPUT TO LLM:\n")
        print(x)
        return x

    def evaluate_question(self, batches, cv_id):
        cv_id = cv_id.strip()

        retriever = self.vectorstore.as_retriever(
            search_type="mmr",
            search_kwargs={
                "k": 3,
                "lambda_mult": 0.7,
                "filter": {"cv_id": cv_id}
            }
        )

        # 🔧 helpers
        def build_query(batch):
            return " ; ".join(batch)

        def format_batch(batch):
            return "\n".join(f"{i+1}. {q}" for i, q in enumerate(batch))

        def format_docs(docs):
            return "\n\n".join(doc.page_content for doc in docs)

        chain = (
            {
                "context": itemgetter("batch")
                           | RunnableLambda(build_query)
                           | retriever
                           | RunnableLambda(format_docs),

                "question": itemgetter("batch")
                           | RunnableLambda(format_batch)
            }
            | self.prompt
            | RunnableLambda(self.debug_prompt)
            | self.chat
            | JsonOutputParser()
        )

        # 🔥 SEQUENTIAL execution (no rate limit spikes)
        results = []

        for batch in batches:
            result = chain.invoke({"batch": batch})
            self.evaluate_chunk(result)
            results.append(result)
        
        return self.get_score_percentage()