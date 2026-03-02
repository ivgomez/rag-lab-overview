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


# ------------------------------------------------------------
# SETUP BASE — docsearch con companyPolicies (para ejercicios 2 y 3)
# ------------------------------------------------------------

filename = 'companyPolicies.txt'
url_policies = 'https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/6JDbUb_L3egv_eOkouY71A.txt'

if not os.path.exists(filename):
    response = requests.get(url_policies)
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

# LLM base
llama_3_llm = ChatOllama(
    model="llama3.2:latest",
    base_url="http://localhost:11434",
    temperature=0.5,
    num_predict=256,
)


# ============================================================
# EXERCISE 1 — Work on your own document (celda 97)
# ============================================================
# Cargar un documento diferente al del laboratorio principal.
# El notebook propone el discurso State of the Union.
#
# ORIGINAL:
#   filename = 'stateOfUnion.txt'
#   url = 'https://cf-courses-data...'
#   wget.download(url, out=filename)
#   print('file downloaded')
#
# CAMBIO: wget.download → requests.get

print("=" * 50)
print("EXERCISE 1 — Work on your own document")
print("=" * 50)

filename_union = 'stateOfUnion.txt'
url_union = 'https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/XVnuuEg94sAE4S_xAsGxBA.txt'

if not os.path.exists(filename_union):
    response = requests.get(url_union)
    response.raise_for_status()
    with open(filename_union, 'w', encoding='utf-8') as f:
        f.write(response.text)
    print('file downloaded')
else:
    print(f'{filename_union} already exists, skipping download')

# Indexar el nuevo documento
loader_union = TextLoader(filename_union)
documents_union = loader_union.load()
texts_union = text_splitter.split_documents(documents_union)
docsearch_union = Chroma.from_documents(texts_union, embeddings)

# Probar una pregunta sobre el nuevo documento
qa_union = RetrievalQA.from_chain_type(llm=llama_3_llm,
                                       chain_type="stuff",
                                       retriever=docsearch_union.as_retriever(),
                                       return_source_documents=False)
query = "What are the main topics of this speech?"
print(f"\nQuery: {query}")
print(qa_union.invoke(query))


# ============================================================
# EXERCISE 2 — Return the source from the document (celda 101)
# ============================================================
# Muestra no solo la respuesta sino también el chunk exacto
# del documento que el retriever usó para responder.
# Útil para verificar de dónde vino la información.
#
# CAMBIO CLAVE: return_source_documents=False → True
# SIN CAMBIOS en el resto de la lógica.

print("\n" + "=" * 50)
print("EXERCISE 2 — Return the source from the document")
print("=" * 50)

qa = RetrievalQA.from_chain_type(llm=llama_3_llm,
                                 chain_type="stuff",
                                 retriever=docsearch.as_retriever(),
                                 return_source_documents=True)
                                 # CAMBIO: True en vez de False
                                 # Ahora el resultado incluye 'source_documents'

query = "Can I smoke in company vehicles?"
results = qa.invoke(query)
print(results['source_documents'][0])  # el chunk exacto usado para responder


# ============================================================
# EXERCISE 3 — Use another LLM model (celda 105)
# ============================================================
# Cambiar el modelo y comparar respuestas para la misma pregunta.
#
# ORIGINAL:
#   model_id = 'mistralai/mistral-small-3-1-24b-instruct-2503'
#   (reconstruir Model, WatsonxLLM, qa y reinvocar)
#
# CAMBIO: simplemente instanciar ChatOllama con otro model string

print("\n" + "=" * 50)
print("EXERCISE 3 — Use another LLM model")
print("=" * 50)

# Mismo query con llama3.2 (modelo base)
print("\n--- Respuesta con llama3.2:latest ---")
qa_llama = RetrievalQA.from_chain_type(llm=llama_3_llm,
                                       chain_type="stuff",
                                       retriever=docsearch.as_retriever(),
                                       return_source_documents=False)
query = "Can you summarize the document for me?"
result_llama = qa_llama.invoke(query)
print(result_llama)

# CAMBIO: model_id IBM → otro modelo local disponible en Ollama
mistral_llm = ChatOllama(
    model="gpt-oss:20b",
    # Equivalente al mistral del original
    # Cambia a "glm-4.7-flash:latest" si prefieres ese modelo
    base_url="http://localhost:11434",
    temperature=0.5,
    num_predict=256,
)

print("\n--- Respuesta con gpt-oss:20b ---")
qa_mistral = RetrievalQA.from_chain_type(llm=mistral_llm,
                                         chain_type="stuff",
                                         retriever=docsearch.as_retriever(),
                                         return_source_documents=False)
result_mistral = qa_mistral.invoke(query)
print(result_mistral)
