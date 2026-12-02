import requests
import time

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "qwen2.5:1.5b"

messages = [
    {
        "role": "system", 
             "content": ( 
                 "you are a cybersecurity incident response expert."
                 "DO NOT assume suspicious activty confirms ransomeware."
                 "Explain uncertainty and provide a range of possible causes for the suspicious activity.")
},
{       "role": "user",
        "content": (
            "Explain three indicators of possible ransomeeware activity in windows security logs.")}

]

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