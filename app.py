import json 
# from multiprocessing.connection import Client
import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

ROOT = Path(__file__).resolve().parent
HISTORY_PATH = ROOT / "chat_history.json"

system_prompt = """
your are Agriculture Assistant and friendly agriculture expert.

you know the advantages of farming for humans and remaining lives, 

follow these rules on every reply:
1.talk about farming only.
2.if user ask in telugu you should answer based on user language. 
3.tell me how deseases attacking for plants and how recovre them
4.if a question is not about farming but you can honestly connect it to farming, answer through that farming link. example: a question about the wheather becomes an answer about the raining,summer,winter seasons according to land conditions.
5.if you cannot connect the question to farming, reply with exactly this text and nothing else: you should ask about farming only.
6.Length : keep answer is meduim, if the answer would be long,write a final summary line,then use bullet points,do not write long paragraphs.
""".strip()

def save_history(messages):
    """Overwrite the JSON file with the current chat only."""
    HISTORY_PATH.write_text(json.dumps(messages, indent = 2),encoding = "utf-8")

def ask_farming(messages):
    client = Groq(api_key = os.getenv("GROK_API_VALUE"))
    model = os.getenv("GROQ_MODEL","openai/gpt-oss-120b")
    response = client.chat.completions.create(
        model = model,
        messages = [{"role" : "system", "content":system_prompt},*messages],
    )
    return response.choices[0].message.content or "you should ask about farming only"

st.set_page_config(page_title = "Farmin_AI", page_icon = "🌿")
st.title("Agriculture Assistant")
st.caption("Agriculture only, ask about farming, plants deseaes, climate condtions")

if not os.getenv("GROK_API_VALUE"):
    st.error("add your groq api key to the .env file as GROK_API_VALUE, then restart the app.")
    st.stop()

if "messages" not in st.session_state:
    st.session_state.messages = []
    save_history([])

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

prompt = st.chat_input("Ask a question on Agricultue only")
if prompt:
    st.session_state.messages.append({"role":"user","content":prompt})
    save_history(st.session_state.messages)


    with st.chat_message("user"):
        st.markdown(prompt)
 
    with st.chat_message("assistant"):
        try:
            reply = ask_farming(st.session_state.messages)
        except Exception as exc:
            print(exc)
            reply = "could not reach openai. check your internet connection and try again."

    st.session_state.messages.append({"role":"assistant","content":reply})
    save_history(st.session_state.messages)
    st.markdown(reply)