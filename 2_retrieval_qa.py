import warnings
warnings.filterwarnings('ignore')
import os
import requests
from langchain_community.document_loaders import TextLoader
from langchain.text_splitter import CharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_ollama import OllamaEmbeddings
from langchain.chains import RetrievalQA
from langchain_ollama import ChatOllama
os.environ["ANONYMIZED_TELEMETRY"] = "False"

filename = 'companyPolicies.txt'
url = 'https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/6JDbUb_L3egv_eOkouY71A.txt'

# Descargar el documento
if not os.path.exists(filename):
    response = requests.get(url)
    response.raise_for_status()
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(response.text)

loader = TextLoader(filename)
documents = loader.load()
text_splitter = CharacterTextSplitter(chunk_size=1000, chunk_overlap=0)
texts = text_splitter.split_documents(documents)

embeddings = OllamaEmbeddings(
    model="nomic-embed-text:latest",
    base_url="http://localhost:11434"
)
docsearch = Chroma.from_documents(texts, embeddings)

# Construir el LLM
flan_ul2_llm = ChatOllama(
    model="llama3.2:latest",
    base_url="http://localhost:11434",
    temperature=0.5,   # equivalente a GenParams.TEMPERATURE: 0.5
    num_predict=256,   # equivalente a GenParams.MAX_NEW_TOKENS: 256
)

# RetrievalQA: pregunta específica
qa = RetrievalQA.from_chain_type(llm=flan_ul2_llm,
                                 chain_type="stuff",
                                 retriever=docsearch.as_retriever(),
                                 return_source_documents=False)
query = "what is mobile policy?"
qa.invoke(query)

# RetrievalQA: pregunta de resumen
qa = RetrievalQA.from_chain_type(llm=flan_ul2_llm,
                                 chain_type="stuff",
                                 retriever=docsearch.as_retriever(),
                                 return_source_documents=False)
query = "Can you summarize the document for me?"
qa.invoke(query)

# Cambiar a otro modelo y reintentar
# Instanciamos ChatOllama con otro modelo disponible

llama_3_llm = ChatOllama(
    model="gpt-oss:20b",
    # Equivalente al segundo modelo del original
    # Puedes cambiarlo por "glm-4.7-flash:latest" si lo tienes disponible
    base_url="http://localhost:11434",
    temperature=0.5,
    num_predict=256,
)

qa = RetrievalQA.from_chain_type(llm=llama_3_llm,
                                 chain_type="stuff",
                                 retriever=docsearch.as_retriever(),
                                 return_source_documents=False)
query = "Can you summarize the document for me?"
print(qa.invoke(query))
