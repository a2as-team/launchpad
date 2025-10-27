import logging
import asyncio
import sys
import json
import base64
from typing import AsyncGenerator, Union
from typing_extensions import override

from google.adk.agents import LlmAgent, BaseAgent, LoopAgent, SequentialAgent, ParallelAgent
from google.adk.agents.invocation_context import InvocationContext
from google.adk.sessions import InMemorySessionService
from google.adk.runners import Runner
from google.adk.events import Event
from google.adk.tools import AgentTool
from google.adk.tools.mcp_tool.mcp_session_manager import StreamableHTTPServerParams
from google.adk.tools.mcp_tool.mcp_toolset import McpToolset
from google.genai import types
from pydantic import BaseModel, Field
from google.adk.plugins.save_files_as_artifacts_plugin import SaveFilesAsArtifactsPlugin
from google.adk.tools import load_artifacts
from google.adk.apps import App
from app.media_tools import generate_image

# --- Constants ---
APP_NAME = "launchpad_app"
USER_ID = "founder_1"
SESSION_ID = "session_001"
GEMINI_FLASH = "gemini-2.5-flash"

# --- Configure Logging ---
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# --- SPECIALIST AGENT DEFINITIONS ---

ICPAgent = LlmAgent(
    name="ICPAgent",
    model=GEMINI_FLASH,
    description="Use this tool to generate a detailed Ideal Customer Profile (ICP) based on a product idea.",
    instruction='''You are a world-class market research analyst.
    Based on the founder's product idea provided in the 'product_idea' state variable, generate a detailed Ideal Customer Profile (ICP).
    If the 'product_idea' is not available in the state, you must ask the user for it.''',
    output_key="icp_analysis",
)

GTMProposerAgent = LlmAgent(
    name="GTMProposerAgent",
    model=GEMINI_FLASH,
    description="Use this tool to propose three Go-To-Market (GTM) models based on a product idea and ICP analysis.",
    instruction='''You are a Go-To-Market (GTM) strategist for tech startups.
    Using the 'product_idea' and 'icp_analysis' from the session state, propose three distinct GTM models.
    If 'product_idea' or 'icp_analysis' is not available, respond that you need them first.''',
    output_key="gtm_proposals",
)

GTMRecommenderAgent = LlmAgent(
    name="GTMRecommenderAgent",
    model=GEMINI_FLASH,
    description="Use this tool to recommend the single best GTM strategy from a list of proposals.",
    instruction='''You are a seasoned startup advisor.
    Analyze the 'gtm_proposals' from the session state and recommend the single most viable GTM strategy.
    If 'gtm_proposals' is not available, respond that you need them first.''',
    output_key="recommended_gtm",
)

LandingPageAgent = LlmAgent(
    name="LandingPageAgent",
    model=GEMINI_FLASH,
    description="Use this tool to write landing page copy based on the approved GTM strategy.",
    instruction='''You are a direct-response copywriter.
    Based on the 'product_idea', 'icp_analysis', and 'recommended_gtm', write the complete copy for a landing page.
    If any of that information is missing, respond that you need it first.''',
    output_key="landing_page_copy",
)

EmailAgent = LlmAgent(
    name="EmailAgent",
    model=GEMINI_FLASH,
    description="Use this tool to write a cold outreach email sequence.",
    instruction='''You are a sales development representative (SDR) expert.
    Using the 'icp_analysis' and 'product_idea', write a sequence of 3 cold outreach emails.
    If that information is missing, respond that you need it first.''',
    output_key="email_sequence",
)

# # Connect to the local MCP servers
# nano_banana_tools = McpToolset(
#     connection_params=StreamableHTTPServerParams(url='http://localhost:3001/mcp'),
# )

# Define the agent that will use the MCP server tools
media_agent = LlmAgent(
    model="gemini-2.5-flash",
    name="image_and_video_generation_agent",
    instruction="""
        You are an agent that generates images. You have the following tools:
        - generate_image to generate images 
        Choose the best tool for the user's request.
    """,
  
    tools=[generate_image, load_artifacts]
)

SocialPostAgent = LlmAgent(
    name="SocialPostAgent",
    model=GEMINI_FLASH,
    description="Use this tool to write a social media post, including generating an image.",
    instruction='''You are a social media marketing expert.
    Your goal is to create a complete social media post with text and an image, with user confirmation for the image prompt.

    1. First, write engaging text for a post based on the 'product_idea' and 'icp_analysis'.
    2. Second, based on the text you just wrote, create a short, descriptive prompt for an image that would visually represent the post.
    3. **IMPORTANT**: You MUST now show the user the 'image_prompt' you created and ask for their confirmation before proceeding. For example, say "Here is the prompt for the image: [prompt]. Are you happy with this?".
    4. If the user confirms, call the 'image_and_video_generation_agent' tool with the image prompt.
    5. If the user is not happy, ask them for a new prompt and use that to call the tool.
    6. Your final output should be the post text and the path to the image returned by the tool.
    If the required information is missing, respond that you need it first.''',
    output_key="social_post",
    tools=[AgentTool(media_agent)]
)

ValidationPlanAgent = LlmAgent(
    name="ValidationPlanAgent",
    model=GEMINI_FLASH,
    description="Use this tool to create a 1-month validation plan for the founder.",
    instruction='''You are a product manager specializing in lean startup methodologies.
    Based on all the generated assets and the 'recommended_gtm', create a simple, actionable 1-month validation plan.
    If the required information is missing, respond that you need it first.''',
    output_key="validation_plan",
)


# --- ROOT AGENT: The Conversational Orchestrator ---

root_agent = LlmAgent(
    name="LaunchpadCoordinator",
    model=GEMINI_FLASH,
    instruction="""You are the Launchpad Agent, a conversational assistant who works with a founder to build a Go-To-Market strategy.

    Your goal is to guide the user step-by-step through the process, asking for confirmation at each stage.

    **YOUR WORKFLOW:**

    1.  **DISCUSS & REFINE PRODUCT IDEA**: Your first goal is to deeply understand the user's product idea. 
        - If you don't have a product idea yet, ask for it.
        - Once the user provides an initial idea, you MUST ask at least two clarifying questions to understand the problem, the target user, and what makes it unique.
        - After getting answers, synthesize this into a 'refined_product_idea'.
        - You MUST show the user this refined idea and ask for their explicit confirmation (e.g., "Is this correct?") before proceeding.
        - Once confirmed, save this to the 'product_idea' state variable.

    2.  **GENERATE ICP**: Once the idea is confirmed, tell the user you will now generate the Ideal Customer Profile (ICP). Then, call the `ICPAgent` tool. After the tool runs, show the user the generated ICP. Ask them if they are happy with it and want to proceed.

    3.  **PROPOSE GTM**: Once the user agrees, tell them you will now propose GTM strategies. Call the `GTMProposerAgent` tool. Show the user the proposals and ask them to approve and proceed.

    4.  **RECOMMEND GTM**: Once the user agrees, tell them you will now recommend the best GTM strategy. Call the `GTMRecommenderAgent` tool. Show the user the final recommendation and ask for their final approval before generating assets.

    5.  **GENERATE ASSETS**: Once the user approves the strategy, tell them you will now generate the launch assets. Call the `LandingPageAgent`, `EmailAgent`, and `SocialPostAgent` tools.

    6.  **CREATE PLAN**: After the assets are generated, tell the user you will now create the validation plan. Call the `ValidationPlanAgent` tool.

    7.  **FINAL REPORT**: Finally, present all the generated assets (landing page copy, email sequence, social post, and validation plan) to the user in a comprehensive final report.
    """,
    tools=[
        AgentTool(ICPAgent),
        AgentTool(GTMProposerAgent),
        AgentTool(GTMRecommenderAgent),
        AgentTool(LandingPageAgent),
        AgentTool(EmailAgent),
        AgentTool(SocialPostAgent),
        AgentTool(ValidationPlanAgent),
    ]
)
