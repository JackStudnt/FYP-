import requests
import time
from pathlib import Path

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "qwen2.5:1.5b"
logs = Path("scenario_01.txt").read_text(encoding="utf-8")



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
output_file = output_dir / "baseline_scenario_01.txt"

output_file.write_text(
     f'Model: {MODEL}\n'
     f'Scenario: scenario_01\n'
     f"Response time: {elapsed_time:.2f} seconds\n"
     f"Response:\n{result['message']['content']}\n",
     encoding="utf-8"
 )

print(f'Results saved to {output_file}')