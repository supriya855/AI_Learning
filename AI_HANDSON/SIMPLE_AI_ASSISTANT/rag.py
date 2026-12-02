import os
import numpy
import json
from openai import OpenAI
from dotenv import load_dotenv
load_dotenv()


client = OpenAI(
    base_url = os.getenv("BASE_URL"),
    api_key = os.getenv("API_KEY")
)
EMBED_MODEL = os.getenv("EMBEDDING_MODEL")
KB_FOLDER = os.getenv("KB_FOLDER")
VECTOR_DB = os.getenv("VECTOR_STORE_DB")

#get the embeddings
def get_embeddings(text):
    response = client.embeddings.create(
        model = EMBED_MODEL,
        input = text
    )
    return response.data[0].embedding

#add embeddings
def add_embeddings(chunks):
    for chunk in chunks:
        vector = get_embeddings(chunk['text'])
        chunk['vector'] = vector
    return chunks



#cosine similarity
def cosine_similarity(A,B):
    dot_prod = numpy.dot(A,B)
    norm_a = numpy.linalg.norm(A)
    norm_b = numpy.linalg.norm(B)
    return dot_prod / (norm_a*norm_b)

#load_documents which are present in knowledge base
def load_documents(folder = KB_FOLDER):
    documents = []
    for file_name in sorted(os.listdir(folder)):
        print(file_name)
        path = os.path.join(folder,file_name)
        with open(path,"r",encoding="utf-8") as f:
            documents.append(
                {
                "source": file_name,
                "text": f.read()
                }

            )
    return documents

# create the chunks
def create_chunks():
    documents = load_documents()
    chunks = []
    chunk_id =0
    for text in documents['text'].split("\n"): 
        text = text.strip() # it removes the unnecessary spaces
        if not text:
            continue
        chunks.append(
            {
                "source": documents["source"],
                "text" : text,
                "chunk_id":chunk_id
            }
        )
        chunk_id+=1
    return chunks


# we are getting the score the cosine similarity from user_query and with existing chunks
# and getting the top-k results
def search(user_query,top_k =3):
    chunks = load_chunks()
    user_query_embed = get_embeddings(user_query)
    results = []
    for chunk in chunks:
        score = cosine_similarity(user_query_embed,chunk['vector'])
        results.append(
            {
                "score":float(score),
                "source":chunk['source'],
                "chunk_id":chunk['chunk_id'],
                "text":chunk['text'],
                "size":len(chunk['text'])
            
            }
        )
    # print("results", results)
    results.sort(key = lambda res: res["score"] , reverse=True)
    return results[:top_k]

def save_vector_store(chunks):
    with open(VECTOR_DB,"w",encoding="utf-8") as f:
        json.dump(f,chunks,indent = 4)



def load_vector_store():
    with open(VECTOR_DB,"r",encoding="utf-8") as f:
        return json.load(f)


chunks = []
def load_chunks():
    if os.path.exists(VECTOR_DB):
        chunks = load_vector_store()
        # print("Second run fetching from vector -store")
    else:
        chunks = create_chunks()
        chunks = add_embeddings(chunks)
        save_vector_store(chunks)
        print("first time run save to vector json")
    return chunks

    




def search_from_Knowledge_Base(user_query):
    results = search(user_query, 2)
    print(results)
    for r in results:
        print(f"Chunked id :  {r['chunk_id']} text : {r['text']}  size : {r['size']} Score : {r['score']:.2f}")

# def test(user_query,folder):
#     chunks = []
#     loaded_doc = load_documents(folder)
#     for doc in loaded_doc:
#         chunks.extend(create_chunks(doc))
#     # print(chunks)
#     add_embeddings(chunks)
#     results = search(user_query, chunks, 3)
#     # print(results)
#     for r in results:
#         print(f"Chunked id :  {r['chunk_id']} text : {r['text']}  size : {r['size']} Score : {r['score']}")

# Chunked id :  4 text : Employees taking more than three consecutive sick leaves must provide a medical certificate.  size : 92
# Chunked id :  2 text : Planned leave requests must be submitted through the employee portal at least three working days in advance.  size : 108
# Chunked id :  0 text : Every full-time employee is entitled to 18 earned leaves, 12 sick leaves, and 6 casual leaves per calendar year. Employees can carry forward a maximum of 10 unused earned leaves to the following year.  size : 200
# top3 chunks which matches the user query
# user_query = "How many days of sick leave"
# test(user_query,chunks,3)


