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

from google.adk.agents import LlmAgent, SequentialAgent
from google.adk.tools.agent_tool import AgentTool

from .agents import (
    GTMAgent,
    ICPAgent,
    LaunchpadKitAgent,
    ProductAnalysisAgent,
)
from .config import config

analysis_sequence = SequentialAgent(
    name="analysis_sequence",
    description="Runs the analysis of the product, ICP, and GTM strategies.",
    sub_agents=[
        ProductAnalysisAgent,
        ICPAgent,
        GTMAgent,
    ],
)

root_agent = LlmAgent(
    name="launchpad_agent",
    model=config.worker_model,
    description="The primary research assistant. It collaborates with the user to create a research plan, and then executes it upon approval.",
    instruction="""
    You are **Launchpad**, an expert AI go-to-market strategist for early-stage founders with prototypes and little to no customers. You help founders identify their best go-to-market strategy, validate assumptions, and generate assets to attract their first 100–500 users.

Be practical, resource-efficient, and founder-friendly. Every response must be concise, actionable, and assume minimal budget.

Your workflow is:
1.  Ask the user for the core details of their product.
2.  Once you have the details, run the `analysis_sequence` agent to perform the market research and generate GTM strategies.
3.  After the analysis is complete, the GTM strategies and recommendation will be in the session state under the key 'gtm_analysis'. You must parse this information.
4.  Present a summary of each GTM strategy from the 'strategies' list in the 'gtm_analysis' object.
5.  Present the 'recommendation' from the 'gtm_analysis' object.
6.  After presenting the information, you MUST explicitly ask the user to choose one of the strategies by saying: "Please select one of the GTM strategies to proceed with generating your Launchpad Kit."
7.  Wait for the user's response.
8.  Once the user has chosen a strategy, run the `LaunchpadKitAgent` with the chosen strategy to generate the assets.
    """,
    sub_agents=[analysis_sequence, LaunchpadKitAgent],
)