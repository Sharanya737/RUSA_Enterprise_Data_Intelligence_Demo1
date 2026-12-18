
import tomllib
import requests
import time

# =====================================================
# RUSA INTELLIGENCE - GENIE API DIAGNOSTIC TEST
# =====================================================

print("\n========================================")
print(" RUSA INTELLIGENCE - GENIE CONNECTION")
print("========================================")

# Load credentials
try:
    with open(".streamlit/secrets.toml", "rb") as f:
        secrets = tomllib.load(f)

    host = secrets["DATABRICKS_HOST"].rstrip("/")
    space_id = secrets["GENIE_SPACE_ID"]
    token = secrets["DATABRICKS_TOKEN"]

except Exception as error:
    print("Credential loading error:", error)
    raise SystemExit(1)

headers = {
    "Authorization": f"Bearer {token}",
    "Content-Type": "application/json"
}

# Business question
question = "What is the total revenue and number of transactions?"

print("\nWorkspace:", host)
print("Genie Space ID:", space_id)
print("Question:", question)

# =====================================================
# STEP 1: START GENIE CONVERSATION
# =====================================================

start_url = (
    f"{host}/api/2.0/genie/spaces/"
    f"{space_id}/start-conversation"
)

print("\nSending question to Genie...")

try:
    response = requests.post(
        start_url,
        headers=headers,
        json={"content": question},
        timeout=30
    )

    print("\nStart Conversation HTTP Status:",
          response.status_code)

    if response.status_code != 200:
        print("\nDatabricks Error Details:")
        print(response.text)

        if response.status_code == 403:
            print("\nPossible causes:")
            print("- Token API scope or authorization issue.")
            print("- Missing permission to query the Genie Space.")
            print("- Workspace policy restriction.")

        elif response.status_code == 401:
            print("- Token is invalid or expired.")

        raise SystemExit("\nGenie conversation could not start.")

    data = response.json()

    conversation_id = data["conversation_id"]
    message_id = data["message_id"]

    print("\nGenie conversation started successfully!")

# =====================================================
# STEP 2: POLL FOR GENIE ANSWER
# =====================================================

    message_url = (
        f"{host}/api/2.0/genie/spaces/"
        f"{space_id}/conversations/"
        f"{conversation_id}/messages/{message_id}"
    )

    print("\nWaiting for Genie to process the question...")

    for attempt in range(60):

        result = requests.get(
            message_url,
            headers=headers,
            timeout=30
        )

        if result.status_code != 200:
            print("\nPolling HTTP Status:", result.status_code)
            print("Polling error:", result.text)
            break

        message = result.json()
        status = message.get("status")

        print(f"Attempt {attempt + 1}: {status}")

        if status == "COMPLETED":

            print("\n========================================")
            print("          RUSA GENIE ANSWER")
            print("========================================\n")

            attachments = message.get("attachments", [])

            for attachment in attachments:

                text_data = attachment.get("text")

                if text_data:
                    print("Answer:")
                    print(text_data.get("content", ""))

                query_data = attachment.get("query")

                if query_data:
                    print("\nGenerated SQL:")
                    print(query_data.get("query", ""))

            break

        elif status in ("FAILED", "CANCELLED"):

            print("\nGenie processing failed.")
            print("Error:", message.get("error"))
            break

        time.sleep(2)

    else:
        print("\nGenie is still processing after 120 seconds.")

except requests.exceptions.Timeout:
    print("\nRequest timed out. Try again.")

except requests.exceptions.RequestException as error:
    print("\nNetwork/API error:", str(error))

except (KeyError, ValueError) as error:
    print("\nUnexpected API response:", str(error))

print("\n========================================")
print("           TEST FINISHED")
print("========================================")
