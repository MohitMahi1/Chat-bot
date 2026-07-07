from langgraph.graph import StateGraph, START, END
from langchain.chat_models import init_chat_model
from typing import TypedDict, Literal, Annotated
from dotenv import load_dotenv
from langchain_core.messages import BaseMessage, HumanMessage
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph.message import add_messages
from langchain_mistralai import ChatMistralAI
import sqlite3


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

# now we build the database in sqlite
conn = sqlite3.connect(database="chatbot.db", check_same_thread=False)
# check pointer
checkPointer = SqliteSaver(conn=conn)

graph = StateGraph(ChatState)

graph.add_node("chat_node", chat_node)

# edges
graph.add_edge(START, "chat_node")
graph.add_edge("chat_node", END)

# compile
chatbot = graph.compile(checkpointer=checkPointer)

# test
# CONFIG = {'configurable': {'thread_id':"thread-1"}}
# response = chatbot.invoke(
#                 {'messages': [HumanMessage(content="what is my name")]},
#                 config= CONFIG
#             )

# print(response)

# We simply do extract the no. of thread
def retrieve_all_thread():
    all_thread = set()
    for checkpoint in checkPointer.list(None): 
        # None means I dont want to checkpointer of a particular thread, I want to all the checkpointer of all the threads
        all_thread.add(checkpoint.config["configurable"]["thread_id"])

    return list(all_thread)
    