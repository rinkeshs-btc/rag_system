# from groq import Groq
# from embedder import get_embedding
# from faiss_db import similarity_search, insert_user_fact, get_user_facts
#
# client = Groq(api_key="")
#
# USER_ID = "default_user"   # replace with real userId later
#
# def extract_user_facts(text: str):
#     t = text.lower().strip()
#
#     if t.startswith("my name is "):
#         name = t.replace("my name is ", "").strip()
#         insert_user_fact(USER_ID, "name", name)
#         return f"Nice to meet you, {name} 😊"
#
#     return None
#
# def ask_rag(question: str) -> str:
#
#     # 1️⃣ Store memory
#     memory_response = extract_user_facts(question)
#     if memory_response:
#         return memory_response
#
#     # 2️⃣ Recall memory
#     user_facts = get_user_facts(USER_ID)
#     if "name" in user_facts and question.lower() in {"hi", "hello"}:
#         return f"Hey {user_facts['name']} 👋"
#
#     # 3️⃣ RAG search
#     emb = get_embedding(question)
#     contexts = similarity_search(emb)
#
#     prompt = f"""
# You are a professional banking assistant.
#
# Context:
# {chr(10).join(contexts)}
#
# Question:
# {question}
# """
#
#     response = client.chat.completions.create(
#         model="llama-3.1-8b-instant",
#         messages=[{"role": "user", "content": prompt}],
#         temperature=0.2
#     )
#
#     return response.choices[0].message.content.strip()
from flask.cli import load_dotenv
# -----------------------------------------------------------------------------------------------------------------------

import os
from groq import Groq
from embedder import get_embedding
from faiss_db import (
    similarity_search,
    insert_user_fact,
    get_user_facts,
    insert_conversation,
    search_conversation
)
load_dotenv()
client = Groq(api_key="GROQ_API_KEY")
USER_ID = "default_user"


def extract_user_facts(text: str):
    t = text.lower().strip()

    if t.startswith("my name is "):
        name = t.replace("my name is ", "").strip()
        insert_user_fact(USER_ID, "name", name)
        return f"Nice to meet you, {name} 😊"

    return None


#
# def ask_rag(question: str) -> str:
#
#     # 1️⃣ Save USER message
#     user_embedding = get_embedding(question)
#     insert_conversation(USER_ID, "user", question, user_embedding)
#
#     # 2️⃣ Store & recall explicit facts
#     memory_response = extract_user_facts(question)
#     if memory_response:
#         return memory_response
#
#     user_facts = get_user_facts(USER_ID)
#
#     if "name" in user_facts:
#         q = question.lower()
#         if "my name" in q or "do you know my name" in q or "what is my name" in q:
#             return f"Yes 😊 Your name is {user_facts['name']}."
#
#     # 3️⃣ Search PDF memory
#     pdf_context = similarity_search(user_embedding, k=3)
#
#     # 4️⃣ Search CONVERSATION memory
#     convo_context = search_conversation(USER_ID, user_embedding, k=5)
#
#     # 5️⃣ Build final prompt
#     prompt = f"""
# You are a helpful professional banking assistant.
#
# Use the following memories to answer.
# If the question is NOT related to the PDF, use conversation memory.
# If answer is still unknown, reply honestly.
#
# User Facts:
# {user_facts}
#
# Conversation Memory:
# {chr(10).join(convo_context)}
#
# PDF Context:
# {chr(10).join(pdf_context)}
#
# User Question:
# {question}
# """
#
#     response = client.chat.completions.create(
#         model="llama-3.1-8b-instant",
#         messages=[{"role": "user", "content": prompt}],
#         temperature=0.2
#     )
#
#     answer = response.choices[0].message.content.strip()
#
#     # 6️⃣ Save ASSISTANT reply
#     assistant_embedding = get_embedding(answer)
#     insert_conversation(USER_ID, "assistant", answer, assistant_embedding)
#
#     return answer


def ask_rag(question: str) -> str:
    # 1️⃣ Save user message
    user_embedding = get_embedding(question)
    insert_conversation(USER_ID, "user", question, user_embedding)

    # 2️⃣ Extract explicit facts
    memory_response = extract_user_facts(question)
    if memory_response:
        return memory_response

    user_facts = get_user_facts(USER_ID)

    if "name" in user_facts:
        q = question.lower()
        if "my name" in q or "do you know my name" in q:
            return f"Yes ,Your name is {user_facts['name']} how can i help you."

    # 3️⃣ SEARCH PDF FIRST (AUTHORITATIVE)
    pdf_context = similarity_search(user_embedding, k=5, memory_type="pdf")

    # 4️⃣ SEARCH CONVERSATION SECOND
    convo_context = search_conversation(USER_ID, user_embedding, k=5)

    # 5️⃣ DECIDE RESPONSE STRATEGY
    if pdf_context:
        knowledge_source = "PDF"
    else:
        knowledge_source = "MEMORY"

    #     prompt = f"""
    # You are a professional SBI banking assistant.
    #
    # CRITICAL RULES:
    # - PDF content is authoritative and must be used when available
    # - Conversation memory is only for personal context or follow-ups
    # - Do NOT say "I don't know" if PDF context is present
    # - If PDF context is empty, then rely on conversation memory
    # - Never hallucinate banking facts
    #
    # User Facts:
    # {user_facts}
    #
    # Conversation Memory:
    # {chr(10).join(convo_context)}
    #
    # PDF Context:
    # {chr(10).join(pdf_context)}
    #
    # User Question:
    # {question}
    #
    # Answer using ONLY the most reliable source.
    # Primary Source: {knowledge_source}
    # """

    prompt = f"""
    You are a professional banking assistant for SBI customers.

    INSTRUCTIONS (STRICT):
    - Respond in a clear, formal, and professional banking tone.
    - Do NOT mention conversation history, memory, context, or sources.
    - Do NOT explain how you know the answer.
    - Do NOT say phrases like:
      "based on our conversation"
      "from the above context"
      "according to the memory"
    - Answer directly and concisely.

    SOURCE RULES:
    - If relevant information exists in the document, answer ONLY from it.
    - If the document does not contain the answer, use user-provided information if available.
    - If neither source contains the answer, respond exactly with:
      "I’m sorry, but the requested information is not available."

    CONTENT RULES:
    - Do NOT add assumptions or external knowledge.
    - Do NOT provide legal or financial advice.
    - Use bullet points only if it improves clarity.
    - Keep answers factual and precise.

    User Information:
    {user_facts}

    Relevant Previous Statements:
    {chr(10).join(convo_context)}

    Document Information:
    {chr(10).join(pdf_context)}

    User Question:
    {question}
    """

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages= [{"role": "user", "content": prompt}],
        temperature=0.1
    )

    answer = response.choices[0].message.content.strip()

    # 6️⃣ Save assistant reply
    assistant_embedding = get_embedding(answer)
    insert_conversation(USER_ID, "assistant", answer, assistant_embedding)

    return answer
