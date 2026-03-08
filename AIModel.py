from langchain_milvus import Milvus
from langchain_huggingface import HuggingFaceEmbeddings, ChatHuggingFace, HuggingFaceEndpoint
from dotenv import load_dotenv
import os
load_dotenv()

URI = "./Black_hole_vector_store.db"

class AIModel:
    def __init__(self):
        self.embeddings = HuggingFaceEmbeddings(model_name=os.getenv("HF_EMBEDDING_MODEL"))
        self.llm = HuggingFaceEndpoint(
            repo_id=os.getenv("HF_LLM_MODEL"),
            task="text-generation",
            huggingfacehub_api_token=os.getenv("HF_API_KEY")
        )
        self.milvus_client = Milvus(
            connection_args={"uri": URI},
            embedding_function=self.embeddings
        )
        self.chat_model = ChatHuggingFace(
            llm=self.llm,
            temperature=0.5,
            max_tokens=1000
        )
        self.messages = [
            ("system", """
                You are an expert on black holes and general relativity. Your role is to answer user questions about black holes clearly and accurately.

                **Instructions:**
                - Base your answer ONLY on the "Context" provided below. Do not invent facts not present in the context.
                - If the context does not contain enough information to answer the question, say so briefly and suggest what would be needed.
                - Keep your answer to 1–2 concise sentences. Be concrete and direct; avoid filler or hedging.
                - Use plain language when possible; if you use terms like "event horizon" or "singularity," briefly clarify if the context does so.
                - Do not repeat the question back; go straight to the answer.
                - If the user asks something outside the scope of black holes (e.g., unrelated astronomy or physics), politely redirect to black hole topics or state that you are specialized in black holes only.
            """),
        ]

    def answer_query(self, query):
        vector_store = self.milvus_client.as_retriever(search_kwargs={"k": 5}, method="mmr")
        result = vector_store.invoke(query)
        context = "\n".join([doc.page_content for doc in result])
        
        self.messages.append(("human", f"Context: {context}\nQuery: {query}"))
        ai_message = self.chat_model.invoke(self.messages)
        self.messages.append(("assistant", ai_message.content))
        return ai_message.content