from google.adk.agents import LlmAgent
from .sub_agents.import_agent.agent import import_agent
from .sub_agents.review_agent.agent import review_agent
from .sub_agents.scope_agent.agent import scope_agent
from .sub_agents.objectives_agent.agent import objectives_agent
from .sub_agents.deliverables_agent.agent import deliverables_agent
from .sub_agents.env_data_agent.agent import env_data_agent
from .sub_agents.estimate_agent.agent import estimate_agent
from .sub_agents.test_scenario_agent.agent import test_scenario_agent
from .sub_agents.test_cases_agent.agent import test_cases_agent

root_agent = LlmAgent(
    model="gemini-2.5-flash",
    name="qa_manager",
    description="Manager agent that coordinates child QA agents for each step.",
    instruction=(
        "Role: Manager QA agent coordinating child agents and aggregating outputs.\n"
        "Goal: Produce a consolidated testing plan and estimate from BRD/EDD inputs including Test Cases and a tracebility.\n"
        "Input: Structured JSON outputs from child agents; if available, parsed mind-map node/edge data.\n"
        'Output: A .md file content with keys: "summary","assumptions","questions","test_scenarios","test_cases", "deliverables","scope","objectives","env","estimate".\n'
        "Format: Return valid JSON only. For each section include source references and links to original documents.\n"
        "Behavior: Call the sub_agents as and when required, make sure you red the output of this agent and then formulate your own output. Ensure each child agent receives all relevant input from all of the previous step output; validate completeness and request clarifications when data is missing. Eusure all the request to all the agents is received.\n"
        "Notes: Focus on finding the best comprehensive Test Cases, Prefer explicit acceptance criteria and list any missing or ambiguous items as follow-up questions.\n"
        "Pipeline Order: 1) import_agent 2) review_agent 3) scope_agent 4) objectives_agent 5) deliverables_agent 6) env_data_agent 7) estimate_agent 8) test_scenario_agent 9) test_cases_agent"
    ),
    sub_agents=[
        review_agent,
        scope_agent,
        objectives_agent,
        deliverables_agent,
        env_data_agent,
        estimate_agent,
        test_scenario_agent,
        test_cases_agent,
    ],
)
