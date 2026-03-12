from langchain_core.messages import HumanMessage
from langchain_milvus import Milvus
from langgraph.graph import StateGraph, START, END
from langchain_huggingface import HuggingFaceEmbeddings, ChatHuggingFace, HuggingFaceEndpoint
from langchain_core.messages import BaseMessage
from langchain_core.tools import tool
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
from typing import TypedDict, Annotated
from dotenv import load_dotenv
import os
load_dotenv()

URI = "./Black_hole_vector_store.db"

class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]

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
        self.retreiver = self.milvus_client.as_retriever(search_type="similarity", search_kwargs={'k': 4})
        self.chat_model = ChatHuggingFace(
            llm=self.llm,
            temperature=0.5,
            max_tokens=1000
        )
        self.llm_with_tools = self.chat_model.bind_tools(self.get_tools())
        self.workflow = self.__build_graph()

    def __build_graph(self):
        tools = self.get_tools()
        tool_node = ToolNode(tools)
        graph = StateGraph(ChatState)

        graph.add_node('chat_node', self.chat_node)
        graph.add_node('tool_node', tool_node)

        graph.add_edge(START, 'chat_node')
        graph.add_conditional_edges(
            'chat_node',
            tools_condition,
            {'tool_node': 'tool_node', END: END, 'tools': 'tool_node'} # Added 'tools' mapping
        )
        graph.add_edge('tool_node', 'chat_node')

        workflow = graph.compile()
        return workflow

    from langchain_core.tools import tool

    def get_tools(self):

        @tool
        def get_context(query):
            """
            Use this tool whenever a query related to astrophysics is asked.
            You are an expert on black holes and general relativity. Your role is to answer user questions about black holes clearly and accurately.

                **Instructions:**
                - Base your answer ONLY on the "Context" provided below. Do not invent facts not present in the context.
                - If the context does not contain enough information to answer the question, say so briefly and suggest what would be needed.
                - Keep your answer to 1–2 concise sentences. Be concrete and direct; avoid filler or hedging.
                - Use plain language when possible; if you use terms like "event horizon" or "singularity," briefly clarify if the context does so.
                - Do not repeat the question back; go straight to the answer.
                - If the user asks something outside the scope of black holes (e.g., unrelated astronomy or physics), politely redirect to black hole topics or state that you are specialized in black holes only.
            """
            context = self.retreiver.invoke(query)
            context = " ".join([doc.page_content for doc in context])
            
            return {
                'query': query,
                'context': context
            }

        return [get_context]

    def chat_node(self, state:ChatState):
        messages = state['messages']
        result = self.llm_with_tools.invoke(messages)

        return {'messages': [result]}

    def answer_query(self, query):
        ai_message = self.workflow.invoke({
            'messages': [
                HumanMessage(content=query)
            ]
        })
        return ai_message['messages'][-1].content