import os
import chromadb
from chromadb.utils import embedding_functions

script_dir = os.path.dirname(os.path.abspath(__file__))
reports_dir = os.path.normpath(os.path.join(script_dir, "..", "reports"))

multilingual_ef = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="paraphrase-multilingual-MiniLM-L12-v2"
)

client = chromadb.PersistentClient(path=os.path.join(script_dir, "chroma_db"))

# نحذف الـ collection القديمة (كانت مبنية بالموديل الإنجليزي الغلط) ونعمل واحدة جديدة
try:
    client.delete_collection("hospital_kpi_reports")
except Exception:
    pass

collection = client.get_or_create_collection(
    "hospital_kpi_reports",
    embedding_function=multilingual_ef
)

for filename in os.listdir(reports_dir):
    if filename.endswith(".md"):
        filepath = os.path.join(reports_dir, filename)
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
        collection.add(documents=[content], ids=[filename])
        print(f"Added to Chroma: {filename}")

print("Total documents in collection:", collection.count())