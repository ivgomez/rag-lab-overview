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
from langchain.chains import ConversationalRetrievalChain
from langchain.prompts import PromptTemplate
from langchain.memory import ConversationBufferMemory


# ------------------------------------------------------------
# SETUP — Reconstruir docsearch y llms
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
llama_3_llm = ChatOllama(
    model="llama3.2:latest",
    base_url="http://localhost:11434",
    temperature=0.5,
    num_predict=256,
)

# Reconstruir el prompt del ejercicio anterior para tener el qa listo
prompt_template = """Use the information from the document to answer the question at the end. If you don't know the answer, just say that you don't know, definately do not try to make up an answer.

{context}

Question: {question}
"""
PROMPT = PromptTemplate(
    template=prompt_template, input_variables=["context", "question"]
)
chain_type_kwargs = {"prompt": PROMPT}

qa = RetrievalQA.from_chain_type(llm=llama_3_llm,
                                 chain_type="stuff",
                                 retriever=docsearch.as_retriever(),
                                 chain_type_kwargs=chain_type_kwargs,
                                 return_source_documents=False)


# ------------------------------------------------------------
# CELDA 73 — Sin memoria: el LLM no entiende "it"
# ------------------------------------------------------------
# "it" debería referirse a "company vehicles" de la pregunta anterior.
# Sin memoria, el LLM no tiene contexto previo y responde mal.
query = "What I cannot do in it?"
qa.invoke(query)

# CELDA 76 — Crear la memoria
memory = ConversationBufferMemory(
    memory_key="chat_history",
    return_messages=True,
    output_key="answer"
)

# Crear el ConversationalRetrievalChain
qa = ConversationalRetrievalChain.from_llm(llm=llama_3_llm,
                                           chain_type="stuff",
                                           retriever=docsearch.as_retriever(),
                                           memory=memory,
                                           get_chat_history=lambda h: h,
                                           return_source_documents=False)

# Crear la lista de historial
history = []

# CELDA 81 — Primera pregunta
query = "What is mobile policy?"
result = qa.invoke({"question": query, "chat_history": history})
print(result["answer"])

# Guardar en historial
history.append((query, result["answer"]))

# Segunda pregunta (usa "it" → referencia a mobile policy)
query = "List points in it?"
result = qa.invoke({"question": query, "chat_history": history})
print(result["answer"])

# Guardar en historial
history.append((query, result["answer"]))

# Tercera pregunta (sigue usando "it")
query = "What is the aim of it?"
result = qa.invoke({"question": query, "chat_history": history})
print(result["answer"])
