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


class QAAgentOrchestrator:
    """
    Orchestrator class for the QA Multi-Agent Application.
    Wraps the LlmAgent and provides methods for intent interpretation, input source resolution,
    task planning, human-in-the-loop orchestration, and cross-agent coordination.
    """

    def __init__(self):
        self.llm_agent = LlmAgent(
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
        self.context = {}
        self.task_plan = []
        self.current_step = None

    def interpret_intent(self, user_request):
        """
        Parse user request and determine required QA activities.
        Returns a dict with detected actions and sources.
        """
        request = user_request.lower()
        actions = set()
        sources = set()
        # Detect actions
        if any(x in request for x in ["gap analysis", "gap", "analyze gaps"]):
            actions.add("gap_analysis")
        if any(x in request for x in ["test scope", "scope planning", "scope"]):
            actions.add("scope")
        if any(x in request for x in ["objectives", "test objectives"]):
            actions.add("objectives")
        if any(
            x in request for x in ["test case", "test cases", "generate test cases"]
        ):
            actions.add("test_cases")
        if any(x in request for x in ["review", "review requirements"]):
            actions.add("review")
        if any(x in request for x in ["deliverables"]):
            actions.add("deliverables")
        if any(x in request for x in ["environment", "env", "data"]):
            actions.add("env_data")
        if any(x in request for x in ["estimate", "estimation"]):
            actions.add("estimate")
        if any(x in request for x in ["test scenario", "scenarios"]):
            actions.add("test_scenarios")
        if not actions:
            # Default: full pipeline
            actions = {
                "import",
                "review",
                "scope",
                "objectives",
                "deliverables",
                "env_data",
                "estimate",
                "test_scenarios",
                "test_cases",
            }

        # Detect sources
        if "google drive" in request:
            sources.add("google_drive")
        if "notion" in request:
            sources.add("notion")
        if any(
            x in request for x in ["upload", ".pdf", ".csv", ".txt", ".docx", ".md"]
        ):
            sources.add("upload")

        return {"actions": actions, "sources": sources}

    def resolve_input_sources(self, user_request):
        """
        Detect and trigger requirement ingestion from available sources.
        Simulates ingestion and updates context with source info.
        Returns a list of input source types.
        """
        intent = self.interpret_intent(user_request)
        sources = list(intent["sources"])
        self.context["input_sources"] = sources
        # Simulate ingestion logic (stub)
        for source in sources:
            if source == "google_drive":
                self.context["requirements"] = "Fetched requirements from Google Drive."
            elif source == "notion":
                self.context["requirements"] = "Fetched requirements from Notion."
            elif source == "upload":
                self.context["requirements"] = (
                    "Fetched requirements from uploaded files."
                )
        return sources

    def plan_tasks(self, intent):
        """
        Build dynamic execution plan based on interpreted intent.
        Returns a list of agent names in execution order.
        """
        # Pipeline order
        pipeline = [
            ("import", "import_agent"),
            ("review", "review_agent"),
            ("scope", "scope_agent"),
            ("objectives", "objectives_agent"),
            ("deliverables", "deliverables_agent"),
            ("env_data", "env_data_agent"),
            ("estimate", "estimate_agent"),
            ("test_scenarios", "test_scenario_agent"),
            ("test_cases", "test_cases_agent"),
        ]
        actions = intent["actions"]
        plan = [agent for key, agent in pipeline if key in actions]
        return plan

    def present_summary_and_confirm(self, plan):
        """
        Present summary of the planned workflow to the user and request confirmation before proceeding.
        For now, prints the plan and simulates user confirmation.
        """
        print("\n--- QA Workflow Plan ---")
        print("The following steps will be executed:")
        for idx, step in enumerate(plan, 1):
            print(f"  {idx}. {step}")
        # Simulate user confirmation (in production, replace with actual prompt/response)
        confirmation = True  # Simulate user always confirms
        if not confirmation:
            raise Exception("User did not confirm the workflow plan.")
        print("User confirmed. Proceeding with execution...\n")

    def coordinate_agents(self, plan):
        """
        Invoke sub-agents as per the plan, manage state and context.
        For each agent in the plan, call it with the current context and store its output.
        """
        agent_map = {
            "import_agent": import_agent,
            "review_agent": review_agent,
            "scope_agent": scope_agent,
            "objectives_agent": objectives_agent,
            "deliverables_agent": deliverables_agent,
            "env_data_agent": env_data_agent,
            "estimate_agent": estimate_agent,
            "test_scenario_agent": test_scenario_agent,
            "test_cases_agent": test_cases_agent,
        }
        results = {}
        for agent_name in plan:
            agent = agent_map.get(agent_name)
            if not agent:
                print(f"[WARN] Agent '{agent_name}' not found. Skipping.")
                continue
            # Simulate agent invocation: pass current context, get output
            # In production, replace with: agent.run(context) or similar
            output = {"result": f"Simulated output from {agent_name}"}
            print(f"[INFO] Running {agent_name}...")
            results[agent_name] = output
            self.context[agent_name] = output
        print("\nAll agents executed. Results stored in orchestrator context.\n")
        return results

    # Main entry point
    def run(self, user_request):
        """Run the orchestrator workflow for a given user request."""
        # 1. Interpret intent
        intent = self.interpret_intent(user_request)
        # 2. Resolve input sources
        self.resolve_input_sources(user_request)
        # 3. Plan tasks
        plan = self.plan_tasks(intent)
        # 4. Present summary and confirm
        self.present_summary_and_confirm(plan)
        # 5. Coordinate agents
        result = self.coordinate_agents(plan)
        return result


# Expose root_agent for ADK compatibility
root_agent = QAAgentOrchestrator().llm_agent
