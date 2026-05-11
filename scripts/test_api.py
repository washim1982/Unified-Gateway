from openai import OpenAI
import sys

def test_gateway():
    print("Testing Unified Local AI Gateway...")
    
    client = OpenAI(
        base_url="http://localhost:4000/v1",
        api_key="sk-1234"
    )

    try:
        print("Fetching models...")
        models = client.models.list()
        print(f"Available models: {[m.id for m in models.data]}")
        
        print("\nSending chat completion request...")
        response = client.chat.completions.create(
            model="local-assistant",
            messages=[
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": "Say 'Gateway is Online!'"}
            ]
        )
        
        print(f"\nResponse: {response.choices[0].message.content}")
        
    except Exception as e:
        print(f"\n[ERROR] Connection failed: {e}")
        print("Ensure launcher.py is running and backend is reachable.")

if __name__ == "__main__":
    test_gateway()
