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

from google.adk.agents import LlmAgent
from google.adk.tools import google_search
from pydantic import BaseModel, Field
from genmedia.agent import root_agent as genmedia_agent
from google.adk.tools.agent_tool import AgentTool
from .tools import create_launchpad_kit_zip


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

LaunchpadKitAgent = LlmAgent(
    model=config.worker_model,
    name="launchpad_kit_agent",
    description="Generates the Founder's Launchpad Kit.",
    instruction="""
    You are a marketing and content creation expert.
    Your task is to generate the Founder's Launchpad Kit based on the user's chosen GTM strategy.
    The kit should be designed for market validation and attracting the first 100 users.

    First, based on the chosen GTM strategy, decide on the three most impactful media assets to create. Examples include a landing page mockup, a social media post, or an email blast.

    Next, delegate the generation of these three specific assets to the `genmedia_agent`. You must provide clear instructions to the `genmedia_agent` on what to create.

    After all the assets have been generated, you must call the `create_launchpad_kit_zip` tool to compile all the assets and analysis data into a single zip file.
    You will need to pass the product analysis, ICP, and GTM analysis from the session state to the tool.
    """,
    tools=[AgentTool(genmedia_agent), create_launchpad_kit_zip],
)
