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
    name="media_generation_agent",
    instruction="""
        You are a specialized agent for generating marketing assets.
        Your task is to generate media assets based on the instructions you receive.

        If you receive specific instructions for which assets to generate, follow those instructions.

        If you do not receive specific instructions, you should generate the following three assets:
        1. A landing page mockup.
        2. A social media post.
        3. An email blast copy.

        You have the following tools to accomplish this:
        - Nano Banana: to generate images for the landing page mockup and social media post.
        Choose the best tool for the user's request.
    """,
    # tools=[nano_banana_tools, imagen4_tools, veo3_text_tools, veo3_image_tools]
    tools=[nano_banana_tools]
)

