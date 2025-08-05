import requests
import os
import yaml
import re
import uuid
from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance, PointStruct

client = QdrantClient(url="http://localhost:6333")
if not client.collection_exists(collection_name="articles"):
    client.create_collection(
        collection_name="articles",
        vectors_config=VectorParams(size=1024, distance=Distance.COSINE),
    )

def generate_response(prompt: str):
    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "gemma3:12b-it-qat",
                "prompt": prompt,
                "stream": False,
                "options": {
                    "num_ctx": 10000
                }
            }
        )
        
        # Check if request was successful
        response.raise_for_status()
        
        # Debug: Print the actual response to see its structure
        response_data = response.json()
        print(f"DEBUG - API Response keys: {list(response_data.keys())}")
        print(f"DEBUG - Full response: {response_data}")
        
        # Handle different possible response formats
        if "response" in response_data:
            return response_data["response"]
        elif "message" in response_data:
            return response_data["message"]
        elif "content" in response_data:
            return response_data["content"]
        elif "text" in response_data:
            return response_data["text"]
        else:
            print(f"Unexpected response format: {response_data}")
            return str(response_data)
            
    except requests.exceptions.RequestException as e:
        print(f"Error making request to Ollama: {e}")
        return "Error: Could not connect to Ollama server"
    except KeyError as e:
        print(f"KeyError: {e}")
        print(f"Response content: {response.text}")
        return "Error: Unexpected response format"
    except Exception as e:
        print(f"Unexpected error: {e}")
        return "Error: Something went wrong"

def generate_embeddings(text: str):
    try:
        response = requests.post(
            "http://localhost:11434/api/embed",
            json={"model": "mxbai-embed-large", "input": text},
        )
        response.raise_for_status()
        
        response_data = response.json()
        if "embeddings" in response_data and len(response_data["embeddings"]) > 0:
            return response_data["embeddings"][0]
        else:
            print(f"No embeddings found in response: {response_data}")
            return None
    except Exception as e:
        print(f"Error generating embeddings: {e}")
        return None

def store_article(metadata: dict, chunks: list[str]):
    for chunk in chunks:
        # Skip empty chunks
        if not chunk.strip():
            continue
            
        # Generate a unique ID for each chunk
        chunk_id = str(uuid.uuid4())
        adjusted_metadata = {
            **metadata,
            "content": chunk
        }
        embeddings = generate_embeddings(chunk)
        
        if embeddings is not None:
            client.upsert(
                collection_name="articles",
                wait=True,
                points=[PointStruct(
                    id=chunk_id, 
                    vector=embeddings,
                    payload=adjusted_metadata
                )],
            )

def extract_metadata_from_mdx(file_path: str):
    with open(file_path, "r", encoding="utf-8") as file:
        content = file.read()
    
    parts = content.split('---')
    if len(parts) < 3:
        # No frontmatter found or malformed
        return {}, content
    
    raw_metadata = parts[1]
    article_content = '---'.join(parts[2:]).strip()
    
    try:
        metadata = yaml.safe_load(raw_metadata)
        # Ensure metadata is a dict
        if metadata is None:
            metadata = {}
    except yaml.YAMLError as e:
        print(f"Error parsing YAML metadata: {e}")
        return {}, article_content
    
    return metadata, article_content

def create_chunks(article_content: str):
    chunks = []
    current_chunk = ""
    
    for line in article_content.split("\n\n"):
        if line.startswith("#"):
            # Add the previous chunk if it exists
            if current_chunk.strip():
                chunks.append(current_chunk.strip())
            current_chunk = line + "\n"
        else:
            current_chunk += line + "\n"
    
    # Don't forget the last chunk
    if current_chunk.strip():
        chunks.append(current_chunk.strip())
    
    return chunks

def clean_article_content(article_content: str):
    # Remove import statements
    cleaned_content = re.sub(r"^import .*\n?", "", 
                            article_content, flags=re.MULTILINE)
    # Remove XML/HTML tags but keep content
    cleaned_content = re.sub(r"<[^>]+>", "", cleaned_content)
    return cleaned_content.strip()

def read_and_store_article():
    # Check if articles directory exists
    if not os.path.exists("articles"):
        print("Articles directory not found!")
        return
    
    article_files = [f for f in os.listdir("articles") if f.endswith(".mdx")]
    
    if not article_files:
        print("No .mdx files found in articles directory!")
        return
    
    for article_file in article_files:
        try:
            file_path = os.path.join("articles", article_file)
            metadata, article_content = extract_metadata_from_mdx(file_path)
            cleaned_article_content = clean_article_content(article_content)
            chunks = create_chunks(cleaned_article_content)
            metadata["slug"] = article_file.replace(".mdx", "")
            store_article(metadata=metadata, chunks=chunks)
            print(f"Processed: {article_file}")
        except Exception as e:
            print(f"Error processing {article_file}: {e}")

def test_ollama_connection():
    """Test if Ollama is running and accessible"""
    try:
        # Test if Ollama is running
        response = requests.get("http://localhost:11434/api/tags")
        if response.status_code == 200:
            print("✅ Ollama server is running")
            models = response.json().get("models", [])
            model_names = [model["name"] for model in models]
            print(f"Available models: {model_names}")
            
            # Check if required models are available
            required_models = ["gemma3:12b-it-qat", "mxbai-embed-large"]
            for model in required_models:
                if any(model in name for name in model_names):
                    print(f"✅ Model {model} is available")
                else:
                    print(f"❌ Model {model} is NOT available")
            return True
        else:
            print("❌ Ollama server responded with error")
            return False
    except Exception as e:
        print(f"❌ Cannot connect to Ollama: {e}")
        print("Make sure Ollama is running with: ollama serve")
        return False

def ask_questions_to_rag_embedding():
    # Test connection first
    if not test_ollama_connection():
        return
    
    prompt = input("Enter a prompt: ")
    adjusted_prompt = f"Represent this sentence for searching relevant passages: {prompt}"

    try:
        response = requests.post(
            "http://localhost:11434/api/embed",
            json={"model": "mxbai-embed-large", "input": adjusted_prompt},
        )
        response.raise_for_status()
        
        data = response.json()
        print(f"DEBUG - Embedding response keys: {list(data.keys())}")
        
        if "embeddings" not in data or len(data["embeddings"]) == 0:
            print("Error: No embeddings generated")
            return
            
        embeddings = data["embeddings"][0]

        results = client.query_points(
            collection_name="articles",
            query=embeddings,
            with_payload=True,
            limit=10
        )

        if not results.points:
            print("No relevant articles found. Make sure you've run read_and_store_article() first.")
            return

        relevant_passages = "\n".join(
            [f"- Article Title: {point.payload.get('title', 'Unknown')} -- Article Slug: {point.payload.get('slug', 'Unknown')} -- Article Content: {point.payload.get('content', '')}" 
             for point in results.points])

        print(f"DEBUG - Found {len(results.points)} relevant passages")

        augmented_prompt = f"""
          The following are relevant passages:
          <retrieved-data>
          {relevant_passages}
          </retrieved-data>

          Here's the original user prompt, answer with help of the retrieved passages:
          <user-prompt>
          {prompt}
          </user-prompt>
        """

        response = generate_response(augmented_prompt)
        print("\n" + "="*50)
        print("ANSWER:")
        print("="*50)
        print(response)
        
    except Exception as e:
        print(f"Error in RAG pipeline: {e}")
    
def main():
    print("RAG System with Ollama and Qdrant")
    print("=" * 40)
    
    while True:
        print("\nOptions:")
        print("1. Store articles (run first time)")
        print("2. Ask questions")
        print("3. Test Ollama connection")
        print("4. Exit")
        
        choice = input("\nEnter your choice (1-4): ").strip()
        
        if choice == "1":
            read_and_store_article()
            print("Articles have been processed and stored in Qdrant.")
        elif choice == "2":
            ask_questions_to_rag_embedding()
        elif choice == "3":
            test_ollama_connection()
        elif choice == "4":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main()