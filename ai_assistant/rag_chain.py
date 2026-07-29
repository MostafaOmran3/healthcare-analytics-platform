import os
import chromadb
from chromadb.utils import embedding_functions
import requests

script_dir = os.path.dirname(os.path.abspath(__file__))

multilingual_ef = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="paraphrase-multilingual-MiniLM-L12-v2"
)

client = chromadb.PersistentClient(path=os.path.join(script_dir, "chroma_db"))
collection = client.get_collection(
    "hospital_kpi_reports",
    embedding_function=multilingual_ef
)


def call_llm(prompt):
    """
    طبقة فاصلة (Provider Abstraction) بين منطق الـ RAG وبين مزود الـ LLM.
    حاليًا بتستخدم Ollama المحلي، وممكن تتغير لـ Claude API بتعديل هذه الدالة فقط.
    """
    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": "llama3.2",
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": 0.2}
        }
    )
    return response.json()["response"]


def ask_question(user_question):
    results = collection.query(query_texts=[user_question], n_results=2)
    retrieved_docs = results["documents"][0]

    print("=== المستندات اللي رجعت من Chroma ===")
    for doc in retrieved_docs:
        print(doc[:100])
        print("---")

    context = "\n\n---\n\n".join(retrieved_docs)

    prompt = f"""أنت مساعد تحليل بيانات لمستشفيات Andalusia. أجب على السؤال التالي بناءً على التقارير المرفقة فقط. إذا لم تجد إجابة كافية في التقارير، قل ذلك صراحة بدلاً من التخمين.

التقارير:
{context}

السؤال: {user_question}
"""
    return call_llm(prompt)


if __name__ == "__main__":
    answer = ask_question("إيه متوسط رضا المرضى في قسم القلب؟")
    print("\n=== الإجابة النهائية ===")
    print(answer)