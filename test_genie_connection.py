
import tomllib
import requests
import time

# Load credentials
with open(".streamlit/secrets.toml", "rb") as f:
    secrets = tomllib.load(f)

host = secrets["DATABRICKS_HOST"]
space_id = secrets["GENIE_SPACE_ID"]
token = secrets["DATABRICKS_TOKEN"]

headers = {
    "Authorization": f"Bearer {token}",
    "Content-Type": "application/json"
}

# Test question
question = "What is the total revenue and number of transactions?"

# Start a Genie conversation
start_url = (
    f"{host}/api/2.0/genie/spaces/"
    f"{space_id}/start-conversation"
)

response = requests.post(
    start_url,
    headers=headers,
    json={"content": question},
    timeout=30
)

response.raise_for_status()
data = response.json()

conversation_id = data["conversation_id"]
message_id = data["message_id"]

print("Question submitted successfully!")

# Poll for Genie response
message_url = (
    f"{host}/api/2.0/genie/spaces/{space_id}/"
    f"conversations/{conversation_id}/messages/{message_id}"
)

for attempt in range(60):
    result = requests.get(
        message_url,
        headers=headers,
        timeout=30
    )
    result.raise_for_status()

    message = result.json()
    status = message.get("status")

    print("Genie status:", status)

    if status == "COMPLETED":
        print("\nGENIE ANSWER:\n")

        for attachment in message.get("attachments", []):
            text_attachment = attachment.get("text")
            if text_attachment:
                print(text_attachment.get("content", ""))

        break

    if status in ("FAILED", "CANCELLED"):
        print("Genie error:", message.get("error"))
        break

    time.sleep(2)

else:
    print("Genie is still processing. Please check again.")