from strands import Agent, tool
from strands_tools import calculator
import json
from bedrock_agentcore.runtime import BedrockAgentCoreApp
from strands.models import BedrockModel
from datetime import datetime
from bedrock_agentcore.memory.integrations.strands.config import AgentCoreMemoryConfig
from bedrock_agentcore.memory.integrations.strands.session_manager import AgentCoreMemorySessionManager

app = BedrockAgentCoreApp()

@tool
def weather():
    """ Get weather """
    return "sunny"

@tool
def get_time():
    """ Get current time """
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

model_id = "global.anthropic.claude-haiku-4-5-20251001-v1:0"
model = BedrockModel(
    model_id=model_id,
)

@app.entrypoint
async def strands_agent_bedrock_streaming(payload):
    """
    Invoke the agent with streaming capabilities and automatic memory management
    """
    user_input = payload.get("prompt")
    memory_id = payload.get("memory_id", "KimAgentMemory-2J68x8BsL6")
    actor_id = payload.get("actor_id", "dummy_app")
    session_id = payload.get("session_id", "dummy_app")
    
    print(f"User input: {user_input}")
    print(f"Memory ID: {memory_id}, Actor ID: {actor_id}, Session ID: {session_id}")
    
    # Configure memory for this invocation
    agentcore_memory_config = AgentCoreMemoryConfig(
        memory_id=memory_id,
        session_id=session_id,
        actor_id=actor_id
    )
    
    # Create session manager with memory config
    session_manager = AgentCoreMemorySessionManager(
        agentcore_memory_config=agentcore_memory_config,
        region_name="us-east-1"
    )
    
    # Create agent with memory-enabled session manager
    agent = Agent(
        model=model,
        tools=[calculator, weather, get_time],
        system_prompt="""You're a helpful assistant. You can do simple math calculations, 
        tell the weather, and provide the current time. Use all you know about the user 
        from past conversations to provide helpful and personalized responses.""",
        session_manager=session_manager
    )
    
    try:
        # Stream each chunk as it becomes available
        # The agent saves the conversation to memory
        async for event in agent.stream_async(user_input):
            if "data" in event:
                yield event["data"]
                
    except Exception as e:
        error_response = {"error": str(e), "type": "stream_error"}
        print(f"Streaming error: {error_response}")
        yield error_response

if __name__ == "__main__":
    app.run()
