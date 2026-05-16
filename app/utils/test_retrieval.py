import os
import sys
from google import genai

# Add the parent directory to sys.path to allow importing 'services'
current_dir = os.path.abspath(os.path.dirname(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, parent_dir)

import numpy as np
from services.loader import chunks, embeddings, model as embedding_model
from services.vector_store import create_faiss_index, search

index = create_faiss_index(embeddings)
chat_history = []

print("Welcome to ChatBot 🤖🤖🤖🤖, to exit please type bye, exit, quit, end \n")
while True:
    recent_history = chat_history[-6:]
    user_query = input("Ask your question: \n")
    if user_query.lower() in ["exit","quit","bye","end"]:
     print("chat ended")
     break

    chat_history.append(f"User: {user_query}")

    query_embedding = embedding_model.encode([user_query])
    query_embedding = np.array(query_embedding).astype("float32")

    results = search(index, query_embedding)

    if not results:
     assistant_reply = "Sorry, I don't have enough information."
     chat_history.append(f"Assistant: {assistant_reply}")
     print(assistant_reply) 
     continue

    context = []
    sources = []
    
    for result in results:
        retrieved_chunk = chunks[result["index"]]
        context.append(retrieved_chunk["text"])
        sources.append(retrieved_chunk["source"])
    unique_sources = list(set(sources))
    context_text = "\n".join(context)


    client = genai.Client(api_key="AIzaSyB-Aif9UkEkrWLLV8SQgLBqLbqnMNt3GlI")

    system_prompt = f"""
    You are a smart customer support AI.

    Use only given context to answer:
    {context_text}

    Conversation History:
    {recent_history}

    Rules:
    - Answer only from context
    - keep answer short and clear
    - Reply in the same language as the user.
    - If answer not found, say: "Sorry, I don’t have enough information."
    """


    response = client.models.generate_content(
        model="gemini-3-flash-preview",
        contents=system_prompt + "\nUser Question: " + user_query
)
    chat_history.append(f"Assistant: {response.text}")
    print(response.text)
    print("\nSource:")

    for source in unique_sources:
     print("-", source)


























# while True:
#     print("Welcome to ChatBot 🤖🤖🤖🤖, to exit please type bye, exit, quit, end")
#     query = input("Ask your query: ")
    
#     if query.lower() in ["exit","quit","bye","end"]:
#      print("chat ended")
#      break

#     query_embedding = model.encode([query])
#     query_embedding = np.array(query_embedding).astype("float32")

#     results = search(index, query_embedding)

#     context = []
#     for i in results[0]:
#        context.append(chunks[i])
    


