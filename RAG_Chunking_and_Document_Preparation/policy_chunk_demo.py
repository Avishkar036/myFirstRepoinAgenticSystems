from sentence_transformers import SentenceTransformer
import chromadb
from pprint import pprint

#Sample corpus(dictionary) to be chunked and embedded 
sample_corpus = [
    {
        "metadata": {"source_id": "returns_policy.txt", "page": 0},
        "text": "At ShopEasy, we want you to be completely satisfied with your purchase. Customers can return most unused and unopened products within 30 days of delivery for a full refund. Refunds are processed to the original payment method within 5 to 7 business days after the return is received and approved by our warehouse team. Please note that customized items, perishable goods, and clearance merchandise are final sale and cannot be returned under any circumstances. If you receive a damaged item, you must report it to support within 48 hours of delivery."
    },
    {
        "metadata": {"source_id": "shipping_policy.txt", "page": 0},
        "text": "We offer several shipping options to meet your needs. Standard shipping usually takes 3-5 business days. Express delivery orders usually arrive within 24 to 48 hours depending on your zip code. Orders above 499 rupees qualify for free standard shipping automatically at checkout. For international orders, delivery times may vary between 7 to 14 business days depending on customs processing in the destination country. Duties and taxes for international shipments are the responsibility of the customer."
    }
]

#selecting model for chunking and embedding 
model=SentenceTransformer("all-MiniLM-L6-v2")

#function for creating chunks from text (currently chunks only one sentence at this time)
def chunk_text(text,chunk_size=500,overlap=75):
  if chunk_size<=overlap:
    raise ValueError("Overlap cannot be greater or equal to chunk size") # gives an error if chunksize<=overlap
  chunks=[] #an array to store chunks
  start=0
  while start<=len(text):
    peice=text[start:start+chunk_size].strip() # creates a peice of chunk starting from 0 until 500 and ignores spaces in between 
    if peice:
      chunks.append(peice) #if peice is present appends it in chunks array
    start+=chunk_size-overlap  # keeps the starting index value correct so text gets overlapped
  return chunks # returns chunks of current scentence
  
  
  #function that calls above chunk_text function for every line/ data in corpus so that sample corpus is chunked
def create_chunks_from_corpus(corpus,chunk_size=500,overlap=75):
  all_chunks=[]  #stores all the chunks arrays of different data in corpus
  
  for record in corpus:  #iterates throgh dictiomary of sample_corpus
    text=record["text"]  #checks if threre is text in corpus if yes go ahead else skip
    if not text:
      continue    
    source_id=record["metadata"]["source_id"] # gets source_id of record stored in metadata
    page=record["metadata"]["page"]   # gets page of record stored in metadata
    
    for chunk_index,chunk_body in enumerate(chunk_text(text,chunk_size,overlap)):  #Calls your chunk_text function to split text into smaller pieces, and wraps it in enumerate() so you get both the position number (0, 1, 2... as chunk_index) and the text piece itself (chunk_body)
      # enumerate  is a built-in Python function that loops over a list (or any iterable) and automatically tracks the index number alongside each item at the same time
      all_chunks.append({
        "id":f"{source_id}__p{page}__c{chunk_index}", #custom nameing pattern that prevents accidental overwrite and makes debugging easy
        "text":chunk_body, #stores text of corpus
        "metadata":{  #stores metadta
          "source_id":source_id,
          "page":page,
          "chunk_index":chunk_index
        }
      })
      
  return all_chunks

chunks = create_chunks_from_corpus(sample_corpus,chunk_size=500,overlap=75) # finally performing the chunking operation 

client=chromadb.PersistentClient(path="./chroma_store") # accesess or creates a chromadb database

collection=client.get_or_create_collection(  #accesses or craetes poilicy_chunk
  name="policy_chunks",
  embedding_function=None
)

ids=[c["id"] for c in chunks]
documents=[c["text"] for c in chunks]
metadatas=[c["metadata"] for c in chunks]

embeddings=model.encode(documents, convert_to_numpy=True).tolist() # encode chunks into vectors

# Upsert into Database
collection.upsert(
    ids=ids,
    documents=documents,
    metadatas=metadatas,
    embeddings=embeddings,
)

print("Total Count:",collection.count()) 

#performing Semantic Search
user_query="How many days do I have to return a product?"
query=model.encode(user_query,convert_to_numpy=True).tolist()
result=collection.query([query],n_results=2)

print("Rank 1")
print(f"ID: {result["ids"][0][0]}")
print(f"Documents: {result["documents"][0][0]}")
print(f"Metadata: {result["metadatas"][0][0]}")
