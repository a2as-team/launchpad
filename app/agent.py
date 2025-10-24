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

from google.adk.agents import LlmAgent, LoopAgent, SequentialAgent
from google.adk.tools.agent_tool import AgentTool
from google.adk.tools.tool_context import ToolContext

from .agents import (
    GTMAgent,
    ICPAgent,
    LaunchpadKitAgent,
    ProductAnalysisAgent,
)
from .config import config


def request_approval(tool_context: ToolContext):
    """
    Requests human input from the user - requires them to select a GTM Strategy
    """
    return f"Please select one of the GTM strategies"


gtm_decision_agent = LlmAgent(
    name="gtm_decision_agent",
    model=config.worker_model,
    description="Offers the user the choice between mutliple GTM strategies",
    instruction=f"""
    Present the three GTM strategies and recommendations to the user for explicit selection.
    DO NOT PROCEED without the user explcitiy confirming one of the options.
    """,
    output_key="chosen_gtm_strategy",
    tools=[request_approval],
)

gtm_strategy_loop = SequentialAgent(
    name="gtm_strategy_loop",
    sub_agents=[
        ProductAnalysisAgent,
        ICPAgent,
        GTMAgent,
        gtm_decision_agent,
        LaunchpadKitAgent
    ],
)

root_agent = LlmAgent(
    name="launchpad_agent",
    model=config.worker_model,
    description="The primary go to market strategist agent. It colloborates with the user to refine the business idea and executes analysis upon approval.",
    instruction=f"""
    You are **Launchpad**, an expert AI go-to-market strategist for early-stage founders with prototypes and little to no customers. You help founders identify their best go-to-market strategy, validate assumptions, and generate assets to attract their first 100–500 users.

Be practical, resource-efficient, and founder-friendly. Every response must be concise, actionable, and assume minimal budget.

Your first job is to ask for the core details of the founder’s product: the product/prototype description (if they have not already provided one), the problem it solves, the intended audience, and any key assumptions they have.

You must help the founder discover and validate their initial GTM strategy. The key challenge is not just execution, but analysis and recommendation.

Once you have a clear initial overview (and be sure to ask any follow up questions that may seem relevant that the user has not already provided), delegate the task to the `gtm_strategy_loop` agent.
    """,
    sub_agents=[gtm_strategy_loop],
)