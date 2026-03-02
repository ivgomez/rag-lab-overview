import warnings
warnings.filterwarnings('ignore')

import os
import requests

from langchain_community.document_loaders import TextLoader
from langchain.text_splitter import CharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_ollama import OllamaEmbeddings
from langchain_ollama import ChatOllama
from langchain.chains import ConversationalRetrievalChain
from langchain.memory import ConversationBufferMemory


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
llama_3_llm = ChatOllama(
    model="llama3.2:latest",
    base_url="http://localhost:11434",
    temperature=0.5,
    num_predict=256,
)

# CELDA 90 — Definición del agente
def qa():
    memory = ConversationBufferMemory(memory_key="chat_history", return_messages=True)

    qa = ConversationalRetrievalChain.from_llm(llm=llama_3_llm,
                                               chain_type="stuff",
                                               retriever=docsearch.as_retriever(),
                                               memory=memory,
                                               get_chat_history=lambda h: h,
                                               return_source_documents=False)
    history = []

    while True:
        query = input("Question: ")

        if query.lower() in ["quit", "exit", "bye"]:
            print("Answer: Goodbye!")
            break

        result = qa({"question": query}, {"chat_history": history})

        history.append((query, result["answer"]))

        print("Answer: ", result["answer"])
qa()
