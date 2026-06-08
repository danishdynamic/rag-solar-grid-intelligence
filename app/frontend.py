import streamlit as st
import requests
import uuid

# 1. Page Configuration and Styling
st.set_page_config(
    page_title="Solar Grid Operations Intelligence",
    page_icon="☀️",
    layout="centered"
)

st.title("☀️ Solar Grid Fleet Intelligence")
st.caption("Enterprise RAG Engine featuring Hybrid Search, Conversational Memory, and Token Streaming.")

# 2. Setup Persistent Session States
# We generate a unique Session UUID so that multi-turn history stays completely bound to this user
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

if "messages" not in st.session_state:
    # Initialize the visual UI display stack with a welcoming system message
    st.session_state.messages = [
        {"role": "assistant", "content": "System connection operational. Ask me anything about the Bakersfield or solar asset fleet operations logs."}
    ]

# 3. Render Historical Messages on Every Script Rerun
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 4. Handle Inbound User Prompts
if user_input := st.chat_input("Type your operational fleet query..."):
    
    # Render user bubble immediately
    with st.chat_message("user"):
        st.markdown(user_input)
    
    # Save user message to persistent local UI history
    st.session_state.messages.append({"role": "user", "content": user_input})

    # Prepare outbound API payload targeting our FastAPI /query/stream gateway
    BACKEND_URL = "http://127.0.0.1:8000/api/v1/query/stream"
    payload = {
        "question": user_input,
        "limit": 3,
        "metadata_filter": {
            "session_id": st.session_state.session_id # Bound context to our DB table indexes
        }
    }

    # Render assistant placeholder to stream into
    with st.chat_message("assistant"):
        response_placeholder = st.empty()
        full_response = ""
        
        try:
            # Trigger a HTTP POST request with streaming connections active
            with requests.post(BACKEND_URL, json=payload, stream=True) as response:
                if response.status_code == 200:
                    # Iterate through incoming data tokens directly as they leave FastAPI/Gemini
                    for chunk in response.iter_content(chunk_size=None, decode_unicode=True):
                        if chunk:
                            if isinstance(chunk, memoryview):
                                chunk_text = chunk.tobytes().decode("utf-8")
                            elif isinstance(chunk, (bytes, bytearray)):
                                chunk_text = chunk.decode("utf-8")
                            else:
                                chunk_text = chunk
                            full_response += chunk_text
                            # Update the visual UI element live token-by-token
                            response_placeholder.markdown(full_response + "▌")
                    
                    # Lock in the final complete response without the text cursor
                    response_placeholder.markdown(full_response)
                else:
                    error_msg = f"Backend structural fault error: HTTP {response.status_code}"
                    response_placeholder.error(error_msg)
                    full_response = error_msg
        
        except Exception as e:
            error_msg = f"Could not connect to the FastAPI gateway: {str(e)}"
            response_placeholder.error(error_msg)
            full_response = error_msg

    # Add the model's finalized response into the historical UI render array
    st.session_state.messages.append({"role": "assistant", "content": full_response})