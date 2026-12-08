from sentence_transformers import SentenceTransformer # import the already made Scentence Transformer

model=SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")# performs the embedding

#Scentenes to be embedded
sentences=[
  "How do I return a product?",
  "What is the refund policy?",
  "When is the Module 3 capstone viva?",
  "Refunds are processed within seven working days."
]

#Actually embedding the scentences
embeddings=model.encode(sentences)

for sentences,embeddings in zip(sentences,embeddings):
  print(f"Sentence: {sentences}")
  print(f"Embedding length: {embeddings.shape}")# Prints length of embedding
  print(f"First 5 values of vector: {embeddings[:5]}\n") #Prints first 5 values
  

