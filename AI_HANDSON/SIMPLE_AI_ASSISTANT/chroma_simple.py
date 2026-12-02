import chromadb
import os
from openai import OpenAI
from dotenv import load_dotenv
load_dotenv()



client = OpenAI(
    base_url = os.getenv("BASE_URL"),
    api_key = os.getenv("API_KEY")
)
EMBED_MODEL = os.getenv("EMBEDDING_MODEL")

chroma = chromadb.PersistentClient(path ="./chroma_db")#folder banano sab kuch store karlo here


def get_embeddings(text):
    response = client.embeddings.create(
        model = EMBED_MODEL,
        input = text
    )
    return response.data[0].embedding

chunks = {
    "c0": "Leave Policy - Employees are entitled to 20 days of paid leave per year. Leave requests must be submitted at least 2 weeks in advance and approved by the manager.",
    "c1": "Expense Reimbursement - Employees can submit expense reimbursement requests for business-related expenses. Receipts must be provided, and requests should be submitted within 30 days of the expense.",
    "c2": "Code of Conduct - All employees are expected to adhere to the company's code of conduct, which includes guidelines on professional behavior, ethics, and workplace etiquette. Violations may result in disciplinary action.",
    "c3": "Remote Work Policy - Employees may work remotely up to 2 days per week with manager approval. Remote work arrangements should be documented, and employees are expected to maintain productivity and communication while working remotely."
}

ids = list(chunks.keys())
documents = list(chunks.values())
embeddings = []
for s in documents:
    embeddings.append(get_embeddings(s))

zenyst_collection = chroma.get_or_create_collection("zenyst_knowledge_base",
                                             configuration= {"hnsw:space": "cosine"})

zenyst_collection.upsert(
    ids = ids,
    documents = documents,
    embeddings = embeddings
)
   
query = "What is the leave policy?"
query_embedding = get_embeddings(query)
results = zenyst_collection.query(
    query_embeddings = [query_embedding],
    n_results = 1
)
print(results['documents'][0])

# {'ids': [['c0']], 'embeddings': None, 'documents': [['Leave Policy - Employees are entitled to 20 days of paid leave per year. Leave requests must be submitted at least 2 weeks in advance and approved by the manager.']], 'uris': None, 'included': ['metadatas', 'documents', 'distances'], 'data': None, 'metadatas': [[None]], 'distances': [[0.7315686941146851]]}
