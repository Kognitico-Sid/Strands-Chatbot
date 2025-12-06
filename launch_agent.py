from bedrock_agentcore_starter_toolkit import Runtime
from boto3.session import Session

boto_session = Session()
region = boto_session.region_name

agentcore_runtime = Runtime()

print(f"Configuring agent for region: {region}")
config_response = agentcore_runtime.configure(
    entrypoint="strands_claude_streaming.py",
    auto_create_execution_role=True,
    auto_create_ecr=True,
    requirements_file="requirements.txt",
    region=region,
    agent_name="strands_claude_streaming",
    execution_role= "arn:aws:iam::911260824006:role/MarketplaceAccessRole"

)
print("Configuration complete")

print("\nLaunching agent to Bedrock AgentCore...")
launch_result = agentcore_runtime.launch()

print("\nLaunch result:")
print(launch_result)


#invoke_response = agentcore_runtime.invoke({
#   "prompt": 
#    "what the weather is like?"
#})



#print("\nInvoke response:")
#print(invoke_response)
