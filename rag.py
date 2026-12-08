import requests
import time
from pathlib import Path
import chromadb


OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "qwen2.5:1.5b"
logs = Path("scenario_01.txt").read_text(encoding="utf-8")

def embedding(text):
    response = requests.post(
        "http://localhost:11434/api/embed",
        json={
            "model": "all-minilm", "input": text},
            timeout=300
    )
    response.raise_for_status()
    return response.json()["embeddings"][0]

client =chromadb.PersistentClient(path="./chroma_db")


collection = client.get_or_create_collection(
    name = "nist_guidance",
    embedding_function = None)

notes = Path("nist_guidance.txt").read_text(encoding="utf-8").strip().split("\n\n")

stored_embeddings = [embedding(note) for note in notes]
collection.upsert(
    documents = notes,
    embeddings = stored_embeddings,
    ids = [f"note_{i}" for i in range(len(notes))]
)

log_embedding = embedding(logs)
results = collection.query(
    query_embeddings = [log_embedding],
    n_results = 2
)

guidance = "\n".join(results["documents"][0])
print("Retrieved guidance:\n", guidance)



messages = [
    {
        "role": "system", 
             "content": ( 
                 "you are a cybersecurity incident response expert."
                 "DO NOT assume suspicious activty confirms ransomeware."
                 "Explain uncertainty and provide a range of possible causes for the suspicious activity.")
},
{       "role": "user",
        "content": logs
    }

]

messages[0]["content"] += (
    "\n Provide your answer by using these headings: \n"
    "1. Assessment\n"
    "2. Containment Decision\n"
    "3. Targeted Host / Account\n"
    "4. Supporting logs and evidence\n"
    "5. Uncertainty\n"
    "Clearly state if containment is justified or not, "
    "and if further investigation is required."
    
)

messages[1]["content"] += (
    f"\nRetrieved guidance:\n{guidance}"
    "\nUse this guidance when providing your assessment when it's relevant."
)

messages[0]["content"] += (
    "\n Do not claim events occured unless they appear in the logs."
    "Provide separate containment reccomednations from recovery actions"
    )

start_time = time.perf_counter()
response = requests.post(
    OLLAMA_URL,
    json={
        "model": MODEL,
        "messages": messages,
        "stream": False,
        "options": {
        "temperature": 0
        }
        
    },
    timeout=180
)

response.raise_for_status()
result = response.json()

elapsed_time = time.perf_counter() - start_time

print("MODEL:", MODEL)
print("\nRESPONSE:\n")
print(result["message"]["content"])
print(f"\nTotal request time: {elapsed_time:.2f} seconds" )

#creating a folder to store output of the model
output_dir = Path("results")
output_dir.mkdir(exist_ok=True)

#writing the model output to a file
output_file = output_dir / "rag_scenario_01.txt"

output_file.write_text(
     f'Model: {MODEL}\n'
     f'Scenario: scenario_01\n'
     f"Response time: {elapsed_time:.2f} seconds\n"
     f"Response:\n{result['message']['content']}\n",
     encoding="utf-8"
 )

print(f'Results saved to {output_file}')
