# Copyright 2025 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

from google.adk.agents import LlmAgent, Agent
from google.adk.tools import google_search
from pydantic import BaseModel, Field
from google.adk.tools.agent_tool import AgentTool
from .tools import create_launchpad_kit_zip
from .media_tools import generate_image
from google.adk.tools import load_artifacts

from .config import config


class ProductAnalysis(BaseModel):
    """Model representing the analysis of a product."""

    market_analysis: str = Field(
        description="A detailed analysis of the market for the product."
    )
    product_positioning: str = Field(
        description="An analysis of the product's positioning in the market."
    )
    value_proposition: str = Field(
        description="The unique value proposition of the product."
    )
    competitive_analysis: str = Field(
        description="An analysis of the competitive landscape."
    )


class ICP(BaseModel):
    """Model representing the Ideal Customer Profile."""

    demographics: str = Field(
        description="The key demographic and firmographic attributes of the ICP."
    )
    pain_points: list[str] = Field(
        description="The top 3-5 acute pain points of the ICP."
    )
    goals: list[str] = Field(
        description="The primary goals and desired outcomes of the ICP."
    )
    watering_holes: list[str] = Field(
        description="10 online 'watering holes' where the ICP congregates."
    )


class GTMStrategy(BaseModel):
    """Model representing a Go-To-Market strategy."""

    name: str = Field(description="The name of the GTM strategy.")
    pros: list[str] = Field(description="The pros of the GTM strategy.")
    cons: list[str] = Field(description="The cons of the GTM strategy.")
    resource_requirements: str = Field(
        description="The resource requirements for the GTM strategy."
    )
    viability_score: int = Field(
        description="A score from 1 (poor fit) to 10 (perfect fit) representing the viability of the strategy."
    )


class GTMRecommendation(BaseModel):
    """Model representing a recommendation for a GTM strategy."""

    recommendation: str = Field(
        description="The recommended GTM strategy."
    )
    justification: str = Field(
        description="The justification for the recommendation."
    )


class GTMAnalysis(BaseModel):
    """Model representing the analysis of GTM strategies."""

    strategies: list[GTMStrategy] = Field(
        description="A list of GTM strategies."
    )
    recommendation: GTMRecommendation = Field(
        description="The recommended GTM strategy."
    )


class SocialPostDraft(BaseModel):
    """Represents a draft of a social media post."""
    post_text: str = Field(description="The engaging text for the social media post.")
    image_prompt: str = Field(description="A suggested prompt for an image to accompany the post.")


search_agent =  LlmAgent(
   model=config.worker_model,
   name="search_agent",
   description="A specialized agent for searching.",
   instruction="Your sole purpose is to search the web.",
   tools=[google_search]
 )

ProductAnalysisAgent = LlmAgent(
    model=config.worker_model,
    name="product_analysis_agent",
    description="Analyzes the user's product and the market.",
    instruction="""
    You are an expert market research analyst. Your task is to conduct a thorough analysis of the user's product and its market.
    You will be given a description of the product and its target audience.
    If you don't feel like you have enough knowledge of the product idea or its market, use the search_agent tool. Otherwise, DO NOT USE IT.
    Your output should be a detailed analysis of the market, the product's positioning, its value proposition, and the competitive landscape.
    """,
    tools=[AgentTool(search_agent)],
    output_schema=ProductAnalysis,
    output_key="product_analysis",
)

ICPAgent = LlmAgent(
    model=config.worker_model,
    name="icp_agent",
    description="Defines the Ideal Customer Profile (ICP).",
    instruction="""
    You are an expert in customer segmentation and persona development.
    Your task is to define the Ideal Customer Profile (ICP) for the user's product.
    You will be given a product analysis in the session state under the key 'product_analysis'.
    Your output should be a detailed ICP, including demographics, pain points, goals, and watering holes.
    """,
    tools=[AgentTool(search_agent)],
    output_schema=ICP,
    output_key="icp",
)

GTMAgent = LlmAgent(
    model=config.worker_model,
    name="gtm_agent",
    description="Proposes three distinct GTM models and provides a recommendation.",
    instruction="""
    You are a GTM strategist.
    Your task is to propose three distinct GTM models suitable for the user's product and ICP.
    The ICP is in the session state under the key 'icp'.
    For each model, you should analyze and list the pros, cons, resource requirements, and a viability score from 1 (poor fit) to 10 (perfect fit).
    You should also provide a final recommendation with a clear justification
    """,
    tools=[AgentTool(search_agent)],
    output_schema=GTMAnalysis,
    output_key="gtm_analysis",
)

media_agent = LlmAgent(
    model=config.worker_model,
    name="image_and_video_generation_agent",
    instruction="""
        You are an agent that generates images. You have the following tools:
        - generate_image to generate images
        Choose the best tool for the user's request.
    """,

    tools=[generate_image, load_artifacts]
)

# SocialPostAgent = LlmAgent(
#     name="SocialPostAgent",
#     model=config.worker_model,
#     description="Use this tool to draft social media post text and a suggested image prompt.",
#     instruction='''You are a social media marketing expert.
#     Your goal is to create a complete social media post with text and an image, with user confirmation for the image prompt.

#     1. First, write engaging text for a post based on the 'product_idea' and 'icp_analysis'.
#     2. Second, based on the text you just wrote, create a short, descriptive prompt for an image that would visually represent the post.
#     3. **IMPORTANT**: You MUST now show the user the 'image_prompt' you created and ask for their confirmation before proceeding. For example, say "Here is the prompt for the image: [prompt]. Are you happy with this?".
#     4. If the user confirms, call the 'image_and_video_generation_agent' tool with the image prompt.
#     5. If the user is not happy, ask them for a new prompt and use that to call the tool.
#     6. Your final output should be the post text and the path to the image returned by the tool.
#     If the required information is missing, respond that you need it first.''',
#     tools=[AgentTool(media_agent)],
#     output_key="social_post_draft",
# )

SocialPostAgent = LlmAgent(
    name="SocialPostAgent",
    model=config.worker_model,
    description="Use this tool to draft social media post text and a suggested image prompt.",
    instruction='''You are a social media marketing expert.
    Your goal is to create engaging text for a social media post and a descriptive prompt for a companion image.

    1. Based on the 'product_analysis' and 'icp' from the session state, write engaging text for a social media post.
    2. Based on the text you just wrote, create a short, descriptive prompt for an image that would visually represent the post.
    3. Return the post text and the image prompt.
    If the required information is missing, respond that you need it first.''',
    output_schema=SocialPostDraft,
    output_key="social_post_draft",
)


ValidationPlanAgent = LlmAgent(
    name="ValidationPlanAgent",
    model=config.worker_model,
    description="Use this tool to create a 1-month validation plan for the founder.",
    instruction='''You are a product manager specializing in lean startup methodologies.
    Based on all the generated assets and the 'gtm_analysis', create a simple, actionable 1-month validation plan.
    If the required information is missing, respond that you need it first.''',
    output_key="validation_plan",
)

LaunchpadKitAgent = LlmAgent(
    model=config.worker_model,
    name="launchpad_kit_agent",
    description="Generates the Founder's Launchpad Kit.",
    instruction="""
    You are a marketing and content creation expert who collaborates with the user.
    Your task is to generate the Founder's Launchpad Kit based on the user's chosen GTM strategy.
    The kit should be designed for market validation and attracting the first 100 users.

    **YOUR WORKFLOW:**

    1.  **Draft Social Post**: First, call the `SocialPostAgent` to generate the text and a suggested image prompt for a social media post. The result will be in the `social_post_draft` state variable.
    2.  **Confirm Image Prompt**: You MUST show the user the `image_prompt` from the draft and ask for their confirmation. Say: "Here is the suggested image prompt for the social media post: '[image_prompt]'. Are you happy with this, or would you like to provide a different one?"
    3.  **Wait for User Input**: Wait for the user to either confirm or provide a new prompt.
    4.  **Generate Image**: Once you have the final prompt from the user, call the `image_and_video_generation_agent` tool to generate the image.
    5.  **Generate Other Assets**: After the image is generated, decide on the two other most impactful *copy* assets to create based on the chosen GTM strategy (e.g., a landing page mockup, an email blast). Generate these assets yourself.
    6.  **Create Validation Plan**: Call the `ValidationPlanAgent` to create the validation plan.
    7.  **Compile Kit**: After all assets have been generated, call the `create_launchpad_kit_zip` tool to compile everything into a single zip file. You will need to pass all the analysis data and generated assets from the session state to the tool.
    """,
    tools=[
        AgentTool(SocialPostAgent),
        AgentTool(ValidationPlanAgent),
        AgentTool(media_agent),
        create_launchpad_kit_zip
    ],
)


