import warnings
warnings.filterwarnings('ignore')

import os
import requests

from langchain_community.document_loaders import TextLoader
from langchain.text_splitter import CharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_ollama import OllamaEmbeddings
from langchain_ollama import ChatOllama
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate


# ------------------------------------------------------------
# SETUP — Reconstruir docsearch y llm
# ------------------------------------------------------------

filename = 'companyPolicies.txt'
url = 'https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/6JDbUb_L3egv_eOkouY71A.txt'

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

# CAMBIO: WatsonxLLM → ChatOllama
flan_ul2_llm = ChatOllama(
    model="llama3.2:latest",
    base_url="http://localhost:11434",
    temperature=0.5,
    num_predict=256,
)

llama_3_llm = ChatOllama(
    model="gpt-oss:20b",
    base_url="http://localhost:11434",
    temperature=0.5,
    num_predict=256,
)


# ------------------------------------------------------------
# CELDA 62 — Sin prompt: el LLM alucina
# ------------------------------------------------------------
# Pregunta sobre algo que NO está en el documento.
# El LLM sin prompt personalizado intentará responder
# aunque no tenga la información — esto se llama "alucinación".
# SIN CAMBIOS en la lógica.

qa = RetrievalQA.from_chain_type(llm=flan_ul2_llm,
                                 chain_type="stuff",
                                 retriever=docsearch.as_retriever(),
                                 return_source_documents=False)
query = "Can I eat in company vehicles?"
qa.invoke(query)


# ------------------------------------------------------------
# CELDA 66 — Crear el PromptTemplate
# ------------------------------------------------------------
# SIN CAMBIOS — PromptTemplate es parte de LangChain puro.
# {context} y {question} son palabras clave reservadas
# que RetrievalQA reconoce automáticamente.

prompt_template = """Use the information from the document to answer the question at the end. If you don't know the answer, just say that you don't know, definately do not try to make up an answer.

{context}

Question: {question}
"""

PROMPT = PromptTemplate(
    template=prompt_template, input_variables=["context", "question"]
)

chain_type_kwargs = {"prompt": PROMPT}


# ------------------------------------------------------------
# CELDA 68 — Con prompt: el LLM responde honestamente
# ------------------------------------------------------------
# Misma pregunta, pero ahora con el PromptTemplate.
# El LLM debería responder "I don't know" en vez de inventar.
# SIN CAMBIOS en la lógica.

qa = RetrievalQA.from_chain_type(llm=llama_3_llm,
                                 chain_type="stuff",
                                 retriever=docsearch.as_retriever(),
                                 chain_type_kwargs=chain_type_kwargs,
                                 return_source_documents=False)

query = "Can I eat in company vehicles?"
print(qa.invoke(query))
