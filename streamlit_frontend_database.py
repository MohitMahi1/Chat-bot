import streamlit as st
from langgraph_backend_database import chatbot, retrieve_all_thread
from langchain_core.messages import HumanMessage
import uuid

# *************************************************utility functions*******************************
# here we generate the thread id dynamically instead of static
def generate_thread_id():
    thread_id = uuid.uuid4()
    return thread_id

# when user click new chat button then the chat is reset or clean and generate a new thread id.
# also add thread id in sidebar when user click new chat button
def reset_chat():
    # Generate new thread id
    # thread_id = generate_thread_id()
    st.session_state["thread_id"] = generate_thread_id()
    add_thread(st.session_state["thread_id"])
    st.session_state["message_history"] = [] # it is for clean all the message history for new chat
    
# we create a function to add thread id in the side bar, we add 2 times, when user reload the page and 
# 2nd time is when user click new chat button
def add_thread(thread_id):
    if thread_id not in st.session_state["chat_threads"]:
        st.session_state["chat_threads"].append(thread_id)

# it load the all the conversation.
def load_conversation(thread_id):

    state = chatbot.get_state(
        config={
            "configurable": {
                "thread_id": thread_id
            }
        }
    )

    # print("State:", state)
    # print("Values:", state.values)

    if "messages" not in state.values:
        return []

    return state.values["messages"]

# **************************************************session setup********************************
if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []

# adding the thread_id into the session id
if "thread_id" not in st.session_state:
    st.session_state["thread_id"] = generate_thread_id()

# if the there is no thread id then it is empty list
if "chat_threads" not in st.session_state:
    st.session_state["chat_threads"] = retrieve_all_thread()
    
# we call the add_thread function to add thread id when it is reload
add_thread(st.session_state["thread_id"])
    

# ***********************************************sidebar ui*************************************
st.sidebar.title("LangGraph Chatbot")

# if user click the new chat then chat is reset.
if st.sidebar.button("New chat"):
    reset_chat()

st.sidebar.header("My Conversation")

# then showing the thread id in the side bar
# also showing all the thread ids
for thread_id in st.session_state["chat_threads"][::-1]:
    if st.sidebar.button(str(thread_id)):
        st.session_state["thread_id"] = thread_id
        messages = load_conversation(thread_id)
        
        temp_messages = []
        
        for msg in messages:
            if isinstance(msg, HumanMessage):
                role = "user"
            else:
                role = "assistant"
            temp_messages.append({"role" : role, "content" : msg.content})
            
        st.session_state["message_history"] = temp_messages

# ************************************************main UI*****************************************
# loading the conversation history
for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
        st.text(message['content'])

#{'role': 'user', 'content': 'Hi'}
#{'role': 'assistant', 'content': 'Hi=ello'}

user_input = st.chat_input('Type here')

if user_input:

    # first add the message to message_history
    st.session_state['message_history'].append({'role': 'user', 'content': user_input})
    with st.chat_message('user'):
        st.text(user_input)
        
    CONFIG = {'configurable': {'thread_id': st.session_state["thread_id"]}}

    # first add the message to message_history
    with st.chat_message('assistant'):

        ai_message = st.write_stream(
            message_chunk.content for message_chunk, metadata in chatbot.stream(
                {'messages': [HumanMessage(content=user_input)]},
                config= CONFIG,
                stream_mode= 'messages'
            )
        )

    st.session_state['message_history'].append({'role': 'assistant', 'content': ai_message})