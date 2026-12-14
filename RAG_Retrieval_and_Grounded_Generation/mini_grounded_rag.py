import shutil
from sentence_transformers import  SentenceTransformer
import os
from dotenv import load_dotenv, find_dotenv
from groq import Groq
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

load_dotenv(find_dotenv())
api_key=os.getenv("GROQ_API_KEY")
client=Groq(api_key=api_key)

CORPUS = [
    {
        "text": (
            "NovaTech Annual Report 2022 — Financial Highlights. "
            "Total revenue for fiscal year 2022 was 48.2 billion dollars, "
            "representing 19 percent year-over-year growth."
        ),
        "metadata": {"source_id": "novatech_2022.pdf", "page": 12},
    },
    {
        "text": (
            "NovaTech Annual Report 2022 — Operating Income. "
            "Operating income reached 6.1 billion dollars in 2022. "
            "Cloud services contributed the largest share of margin improvement."
        ),
        "metadata": {"source_id": "novatech_2022.pdf", "page": 18},
    },
    {
        "text": (
            "NovaTech Annual Report 2023 — Outlook. "
            "Management expects continued investment in AI infrastructure through 2024. "
            "No weather or macro-forecast data is included in this document."
        ),
        "metadata": {"source_id": "novatech_2023.pdf", "page": 4},
    },
    {
        "text": (
            "NovaTech Annual Report 2022 — Employee Count. "
            "NovaTech employed 124000 people worldwide at the end of 2022."
        ),
        "metadata": {"source_id": "novatech_2022.pdf", "page": 31},
    },
]

# conerting the corpus into LangChain Doc
documents=[
    Document(
        page_content=item["text"],
        metadata=item["metadata"]
    )
    for item in CORPUS   #loops through corpus and marks pageconent as text and metadata as metadata
]

#converting the document into embeddings
embeddings=HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

if os.path.exists("./mini_report_db"):
    shutil.rmtree("./mini_report_db")

#store the embeddings into chroma DB
vectorstore = Chroma.from_documents(
    documents=documents,
    embedding=embeddings,
    persist_directory="./mini_report_db"
)


print("Total documents stored:", vectorstore._collection.count())


#Turn vectorstore into a LangChain retriever using .as_retriever()
retriever=vectorstore.as_retriever(
    search_type="similarity",
   search_kwargs={"k": 3}
)

SYSTEM_MESSAGE="""You are a grounded financial analyst assistant for FinSight Analytics.
The user message contains two delimited sections:
- #context: Excerpts retrieved from official company annual reports.
- #question: The analyst's question to answer.

Rules:
1. Answer the #question using ONLY the facts explicitly stated in #context.
2. Do not use outside knowledge, assumptions, or extrapolation.
3. Cite the source_id and page number when answering.
4. If the #context does not contain enough information to answer the #question, reply exactly: "I don't know based on the provided report excerpts."
"""

# used to biuld user_messagereturn context and user query
def build_user_message(user_query, retrieved_chunks):
    context_parts=[]
    for idx,chunk in enumerate(retrieved_chunks, start=1):
        source_id=chunk.metadata.get("source_id","unknown")
        page=chunk.metadata.get("page","N/A")
        context_parts.append(f"[Chunk {idx} | source_id: {source_id}, page: {page}]\n{chunk.page_content}")
    context_text="\n\n".join(context_parts)
    return f"#context\n{context_text}\n\n#question\n{user_query}"

#actual function that calls LLM after getting retrieved chunks from the RAG and combines it with user queries 
def generate_answer(user_message):
    response=client.chat.completions.create(
        model="openai/gpt-oss-120b",
        temperature=0,
        messages=[
            {
                "role":"system",
                "content":SYSTEM_MESSAGE
            },
            {
                "role":"user",
                "content":user_message
            }
        ],
    )
    return response.choices[0].message.content.strip()

#for every user query retrieves relevant embeddings and returns them after generating answer
def rag_answer(user_query,retriever):
    retrieved_chunks=retriever.invoke(user_query)
    user_message=build_user_message(user_query,retrieved_chunks)
    answer=generate_answer(user_message)
    return answer,retrieved_chunks,user_message

#MAin function for calling all the fuction so that we execute program 
def main():
    queries=[  #user queries to bes asked
        ("Query A","What was NovaTech's total revenue in 2022?"),
        ("Query B","What is the weather in Mumbai tomorrow?")
    ]
    for label, query in queries:
        print("\n" + "=" * 60)
        print(f"{label}: {query}")
        print("-" * 60)

        answer, retrieved_chunks, _ = rag_answer(query, retriever)  #Calling rag_answer function inside  a for loop for each query

        print("Retrieval Trace:")
        for idx, chunk in enumerate(retrieved_chunks, start=1):
            preview = chunk.page_content[:80] + "..."
            print(f"  [{idx}] Metadata: {chunk.metadata} | Preview: {preview}")

        print("\nAnswer:")
        print(f"  {answer}")

if __name__ == "__main__":
    main()






