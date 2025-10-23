from google.adk.agents.llm_agent import LlmAgent
from google.adk.tools.mcp_tool.mcp_session_manager import StreamableHTTPServerParams
from google.adk.tools.mcp_tool.mcp_toolset import McpToolset

from dotenv import load_dotenv




load_dotenv()

# Connect to the local MCP servers
nano_banana_tools = McpToolset(
    connection_params=StreamableHTTPServerParams(url='http://localhost:3001/mcp'),
)

# veo3_text_tools = McpToolset(
#     connection_params=StreamableHTTPServerParams(url='http://localhost:3003/mcp'),
# )
# veo3_image_tools = McpToolset(
#     connection_params=StreamableHTTPServerParams(url='http://localhost:3004/mcp'),
# )


# Define the agent that will use the MCP server tools
root_agent = LlmAgent(
    model="gemini-2.5-flash",
    name="image_and_video_generation_agent",
    instruction="""
        You are an agent that generates images. You have the following tools:
        - Nano Banana: to generate images 
        Choose the best tool for the user's request.
    """,
    # tools=[nano_banana_tools, imagen4_tools, veo3_text_tools, veo3_image_tools]
    tools=[nano_banana_tools]
)

