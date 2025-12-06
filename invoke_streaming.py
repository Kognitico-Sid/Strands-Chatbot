
import boto3
import json
import argparse

# Parse command line arguments
parser = argparse.ArgumentParser(description='Invoke Bedrock AgentCore with a prompt')
parser.add_argument('prompt', nargs='?', default=None, help='The prompt to send to the agent')
parser.add_argument('-p', '--prompt-arg', dest='prompt_arg', help='Alternative way to specify the prompt')
args = parser.parse_args()

# Get the prompt from command line or use default
prompt = args.prompt or args.prompt_arg or "How are you?"

agent_arn = "arn:aws:bedrock-agentcore:us-east-1:911260824006:runtime/strands_claude_streaming-lTaOCn44lt"
memory_id = "KimAgentMemory-2J68x8BsL6"
actor_id = "dummy_app"
session_id = "dummy_app"

agentcore_client = boto3.client(
    'bedrock-agentcore',
    region_name="us-east-1"
)

print(f"Sending prompt: {prompt}")
print(f"Using Memory ID: {memory_id}, Actor ID: {actor_id}, Session ID: {session_id}\n")

# Invoke agent with memory parameters
# The agent will automatically handle memory retrieval and storage
boto3_response = agentcore_client.invoke_agent_runtime(
    agentRuntimeArn=agent_arn,
    qualifier="DEFAULT",
    payload=json.dumps({
        "prompt": prompt,
        "memory_id": memory_id,
        "actor_id": actor_id,
        "session_id": session_id
    })
)

# Check if the response is streaming
if "text/event-stream" in boto3_response.get("contentType", ""):
    print("Processing streaming response:\n")
    content = []
    for line in boto3_response["response"].iter_lines(chunk_size=1):
        if line:
            line = line.decode("utf-8")
            print(line)
            if line.startswith("data: "):
                data = line[6:].strip().strip('"')
                content.append(data)
    
    full_response = "".join(content)
    print(f"\n\nComplete response:\n{full_response}")
    print("\n(Memory events saved)")
else:
    # Handle non-streaming response
    try:
        events = []
        for event in boto3_response.get("response", []):
            events.append(event)
    except Exception as e:
        events = [f"Error reading EventStream: {e}"]
    
    if events:
        try:
            response_data = json.loads(events[0].decode("utf-8"))
            print(f"Response: {response_data}")
            print("\n(Memory events saved)")
        except:
            print(f"Raw response: {events[0]}")