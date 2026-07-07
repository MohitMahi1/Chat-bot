from langgraph.graph import StateGraph, START, END
from langchain.chat_models import init_chat_model
from typing import TypedDict, Literal, Annotated
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from langchain_core.messages import BaseMessage, HumanMessage
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph.message import add_messages
from langchain_mistralai import ChatMistralAI


load_dotenv()

# llm = init_chat_model("google_genai:gemini-2.5-flash-lite")
llm = ChatMistralAI(model="mistral-small-latest")


class ChatState(TypedDict):
    messages : Annotated[list[BaseMessage], add_messages]



def chat_node(state :ChatState):
    # take user query from state
    messages = state["messages"]
    
    # send to llm
    response = llm.invoke(messages)
    
    # response store state
    return {"messages" : [response]}

# check pointer
checkPointer = MemorySaver()

graph = StateGraph(ChatState)

graph.add_node("chat_node", chat_node)

# edges
graph.add_edge(START, "chat_node")
graph.add_edge("chat_node", END)

# compile
chatbot = graph.compile(checkpointer=checkPointer)