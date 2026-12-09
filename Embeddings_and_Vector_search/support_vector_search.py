from sentence_transformers import SentenceTransformer #imports model for converting text to Embeddings
import chromadb # imports chroma db for storing vector Emn=beddings
from pprint import pprint # (pprint = "pretty print")helps to print first few items(entries) in the chromadb database 

model=SentenceTransformer("all-MiniLM-L6-v2")# model that is being for conv text to embeddings and storing in chromadb DB

records=[  #records to be stored in ChromaDb Database
  {"id":"doc1","text":"Customers can return products within 30 days of delivery.", "metadata":{"category": "returns"}},
  {"id":"doc2","text":"Refunds are processed within 5 to 7 business days after the return is approved.", "metadata":{"category": "returns"}},
  {"id":"doc3","text":"Orders above 499 rupees qualify for free shipping.", "metadata":{"category": "shipping"}},
  {"id":"doc4","text":"You can reset your password from the account settings page.", "metadata":{"category": "account"}},
  {"id":"doc5","text":"Express delivery orders usually arrive within 24 to 48 hours.", "metadata":{"category": "shipping"}},
]

client=chromadb.PersistentClient(path="./chroma_store")   # cretaes a persistant storage DB on disk that survives temporary memory (currentlly stores in project root folder)

collection=client.get_or_create_collection( #crerates DB if doesnt exist
  name="support_knowledge_base",  # name of chromadb DB
  embedding_function=None, # says that we are mnaullly passing embdding values
)
print(f"Collection Name: {collection.name}")
print(f"Count berfore upsert: {collection.count()}")

ids=[record["id"] for record in records]  # generates a list of IDs only to send to chroma Db [doc1,doc2,...]
documents=[record["text"] for record in records] # generates a list of text only to send to chroma Db ["customer can return ....","refunds are processed...."]
metadatas=[record["metadata"] for record in records]# generates a list of metadata only to send to chroma Db[{"category":"return"},{"category":"shipping"},....]

document_embeddings=model.encode(documents,convert_to_numpy=True).tolist() #converts text to embedding list for uploading to chromaDB

collection.upsert(    #performs upsert(Update if exists else insert) operation on id,text,metadata and embedding in DB
  ids=ids,
  documents=documents,
  metadatas=metadatas,
  embeddings=document_embeddings # actual embeddings
)

print(f"Upsert Complete, Total Rows: {collection.count()}") 

# print Print peek() and the result of get(ids=["doc4"])
print("Peek for id = 4")
pprint(collection.peek()) # returns a plain Python dictionary of every list inserted and their embedding 
pprint(collection.get(ids=["doc4"])) # returns specific content ile id, text,metadata of current key



#Predict the Top 3 Match If a user asks: "I want to return my shoes and get my money back" Which of our 5 FAQs do you think will be the closest mathematical match?

user_query_1="I want to return my shoes and get my money back" # user query

query_1=model.encode(user_query_1,convert_to_numpy=True).tolist() #conv user query to embedding list  use same model as document ingest

results_1=collection.query( # executes query
  query_embeddings=query_1, # just saying that query  = user_query
  n_results=3 # return top 3 results
  )

# display Results
print("Query result: ")
print("Top Matches: ")
for i in range(len(results_1["ids"][0])):
  print(f"Rank: {i+1}")
  print(f"ID: {results_1["ids"][0][i]}") #used [0] every where becuase it contains value for "ids" and [1] contains vector embeddings of ids
  print(f"Documents: {results_1["documents"][0][i]}")
  print(f"Distance: {results_1["distances"][0][i]}")
  print(f"Category: {results_1["metadatas"][0][i]}")
  print()  




