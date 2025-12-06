import boto3
import json

# Setup client
client = boto3.client('bedrock-agentcore', region_name='us-east-1')

# Configuration
memory_id = "KimAgentMemory-2J68x8BsL6"
actor_id = "dummy_app"
session_id = "dummy_app"

# List events
response = client.list_events(
    memoryId=memory_id,
    actorId=actor_id,
    sessionId=session_id,
    maxResults=10
)

# Display results
events = response['events']
print(f"\n=== Last {len(events)//2} Conversation Turns ===\n")

for event in events:
    role = event['payload'][0]['conversational']['role']
    content_json = event['payload'][0]['conversational']['content']['text']
    content_data = json.loads(content_json)
    message = content_data['message']['content'][0]['text']
    timestamp = event['eventTimestamp']
    
    print(f"[{role}] ({timestamp})")
    print(f"{message}\n")
    print("-" * 80)
