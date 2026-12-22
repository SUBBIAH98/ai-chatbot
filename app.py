import streamlit as st
from chatbot import ChatBot
from config import load_settings

DEFAULT_SYSTEM_PROMPT = "You are a concise, helpful engineering assistant."

st.set_page_config(page_title="AI Chatbot", page_icon="🤖")
st.title("🤖 AI Chatbot")
st.caption("Step 3: System prompt, history trimming, Clear Chat & streaming")

@st.cache_resource
def get_bot() -> ChatBot:
    settings = load_settings()
    return ChatBot(settings)

if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.header("Controls")
    system_prompt = st.text_area(
        "System prompt",
        value=DEFAULT_SYSTEM_PROMPT,
        height=120
    )
    max_history = st.slider("Max recent messages sent", min_value=4, max_value=40, value=20, step=2)
    if st.button("Clear conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Ask me Anything..."):
    with st.chat_message("user"):
        st.markdown(prompt)

    candidate_history = [*st.session_state.messages, {"role": "user", "content": prompt}]

    try:
        bot = get_bot()
        with st.chat_message("assistant"):
            reply_text = st.write_stream(
                bot.stream_reply(
                    candidate_history,
                    system_prompt=system_prompt,
                    max_history=max_history
                )
            )
    except Exception as exc:
        st.error(f"Request failed: {exc}")
    else:
        final_reply = reply_text if isinstance(reply_text, str) else "".join(map(str, reply_text))
        st.session_state.messages.append({"role": "user", "content": prompt})
        st.session_state.messages.append({"role": "assistant", "content": final_reply})
