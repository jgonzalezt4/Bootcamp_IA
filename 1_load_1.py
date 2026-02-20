import os
import time
from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_core.documents import Document


def preparar_base_datos_md(ruta_md):

    if not os.path.exists(ruta_md):
        print(f"❌ Error: No se encontró el archivo {ruta_md}")
        return

    print(f"\n--- Procesando {ruta_md} con Gemini Embeddings + ChromaDB ---\n")

    # 1️⃣ Leer archivo
    with open(ruta_md, 'r', encoding='utf-8') as f:
        content = f.read()

    # 2️⃣ Dividir por headers
    headers_to_split_on = [
        ("#", "Header 1"),
        ("##", "Header 2"),
        ("###", "Header 3"),
    ]

    md_splitter = MarkdownHeaderTextSplitter(headers_to_split_on=headers_to_split_on)
    md_header_splits = md_splitter.split_text(content)

    # 3️⃣ Subdividir
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=100
    )

    final_chunks = text_splitter.split_documents(md_header_splits)

    print(f"📦 Total fragmentos: {len(final_chunks)}\n")

    # 4️⃣ Configurar embeddings
    embeddings = GoogleGenerativeAIEmbeddings(
        model="models/gemini-embedding-001",
        google_api_key="AIzaSyDneX_Uc9TvOa-m6kIdn52mlhSWG3Enfmo"
    )


    # 5️⃣ Crear base
    vector_db = Chroma(
        persist_directory="./chroma_db_md",
        embedding_function=None  # 👈 IMPORTANTE
    )

    # 6️⃣ Generar embeddings uno por uno (control total)
    documents = []

    for i, chunk in enumerate(final_chunks):

        try:
            print(f"🔹 Embedding {i+1}/{len(final_chunks)}")

            embedding = embeddings.embed_query(chunk.page_content)

            documents.append(
                Document(
                    page_content=chunk.page_content,
                    metadata=chunk.metadata
                )
            )

            vector_db._collection.add(
                ids=[f"doc_{i}"],
                documents=[chunk.page_content],
                metadatas=[chunk.metadata],
                embeddings=[embedding]
            )

            time.sleep(1.2)  # 🔥 1 request por segundo = seguro

        except Exception as e:
            print(f"⚠ Error en fragmento {i+1}: {e}")
            print("⏳ Esperando 20 segundos...")
            time.sleep(20)

    print("\n🎉 Base creada correctamente en ./chroma_db_md")

    return vector_db


if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.abspath(__file__))
    ruta_md = os.path.join(base_dir, "natural_ia.md")
    preparar_base_datos_md(ruta_md)


