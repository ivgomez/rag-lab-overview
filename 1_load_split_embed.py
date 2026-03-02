import warnings
warnings.filterwarnings('ignore')
import logging
logging.getLogger("chromadb").setLevel(logging.ERROR)
import os
import requests
# CAMBIO: langchain.document_loaders → langchain_community.document_loaders
from langchain_community.document_loaders import TextLoader
from langchain.text_splitter import CharacterTextSplitter
# CAMBIO: langchain.vectorstores → langchain_community.vectorstores
from langchain_community.vectorstores import Chroma
# CAMBIO: HuggingFaceEmbeddings (descarga ~438MB de internet)
#      → OllamaEmbeddings   (usa nomic-embed-text ya instalado localmente)
from langchain_ollama import OllamaEmbeddings
os.environ["ANONYMIZED_TELEMETRY"] = "False"
os.environ["CHROMA_TELEMETRY"] = "False"

# Descargar el documento
filename = 'companyPolicies.txt'
url = 'https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/6JDbUb_L3egv_eOkouY71A.txt'

if not os.path.exists(filename):
    response = requests.get(url)
    response.raise_for_status()
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(response.text)
    print('file downloaded')
else:
    print(f'{filename} already exists, skipping download')

# Leer y mostrar el contenido del documento
with open(filename, 'r') as file:
    contents = file.read()
    print(contents)

# Cargar y dividir el documento en chunks
loader = TextLoader(filename)
documents = loader.load()

text_splitter = CharacterTextSplitter(chunk_size=1000, chunk_overlap=0)
texts = text_splitter.split_documents(documents)

print(len(texts))
# Output esperado: 16
# El documento se dividió en 16 chunks de ~1000 caracteres

# Crear embeddings y almacenar en ChromaDB
embeddings = OllamaEmbeddings(
    model="nomic-embed-text:latest",
    base_url="http://localhost:11434"
)

docsearch = Chroma.from_documents(texts, embeddings)
print('document ingested')
