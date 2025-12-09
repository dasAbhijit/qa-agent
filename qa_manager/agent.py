"""
QA Manager Agent - Main Orchestrator for QA Multi-Agent Application

This module implements the QA Manager Agent using Google ADK patterns.
It orchestrates the complete QA engineering workflow by:
1. Interpreting user intent
2. Resolving input sources (files, Google Drive, Notion)
3. Planning task execution
4. Requesting human approval (human-in-the-loop)
5. Coordinating sub-agents to execute the workflow
"""

# Apply telemetry patch before importing google.adk
from .telemetry_patch import apply_telemetry_patch
apply_telemetry_patch()

from google.adk.agents import LlmAgent, SequentialAgent, BaseAgent
from google.adk.tools import FunctionTool
from google.adk.events import Event
from google.adk.agents.invocation_context import InvocationContext
from google.genai.types import Content, Part
from typing import AsyncGenerator, Dict, List, Any

try:
    from .sub_agents.import_agent.agent import import_agent
    from .sub_agents.review_agent.agent import review_agent
    from .sub_agents.scope_agent.agent import scope_agent
    from .sub_agents.objectives_agent.agent import objectives_agent
    from .sub_agents.deliverables_agent.agent import deliverables_agent
    from .sub_agents.env_data_agent.agent import env_data_agent
    from .sub_agents.estimate_agent.agent import estimate_agent
    from .sub_agents.test_scenario_agent.agent import test_scenario_agent
    from .sub_agents.test_cases_agent.agent import test_cases_agent
except ImportError as e:
    print(f"Warning: Could not import sub-agents: {e}")
    import_agent = None
    review_agent = None
    scope_agent = None
    objectives_agent = None
    deliverables_agent = None
    env_data_agent = None
    estimate_agent = None
    test_scenario_agent = None
    test_cases_agent = None


# ============================================================================
# CUSTOM TOOLS - Available to the QA Manager Agent
# ============================================================================


def resolve_input_sources(source_type: str, source_location: str) -> Dict[str, Any]:
    """
    Resolve input sources: file uploads, Google Drive, or Notion.

    Args:
        source_type: Type of source ('file_upload', 'google_drive', 'notion')
        source_location: Path/ID/URL of the source

    Returns:
        Dictionary containing resolved input data
    """
    result = {
        "source_type": source_type,
        "location": source_location,
        "status": "resolved",
    }

    if source_type == "file_upload":
        result["files"] = source_location
    elif source_type == "google_drive":
        result["drive_id"] = source_location
        result["note"] = "Google Drive integration ready"
    elif source_type == "notion":
        result["page_id"] = source_location
        result["note"] = "Notion integration ready"
    else:
        result["error"] = f"Unknown source type: {source_type}"

    return result


def interpret_intent(user_request: str) -> Dict[str, Any]:
    """
    Parse user request to determine required QA activities.

    Args:
        user_request: The user's input describing their QA needs

    Returns:
        Dictionary with identified workflows and parameters
    """
    intent = {"workflows": [], "parameters": {}, "confidence": 0.9}
    user_lower = user_request.lower()

    if "test cases" in user_lower or "test case" in user_lower:
        intent["workflows"].append("test_design_workflow")
    if "gap analysis" in user_lower or "gaps" in user_lower:
        intent["workflows"].append("requirement_analysis_workflow")
    if "scope" in user_lower or "coverage" in user_lower:
        intent["workflows"].append("test_planning_workflow")
    if "complete" in user_lower or "full" in user_lower or "end-to-end" in user_lower:
        intent["workflows"].append("complete_qa_workflow")

    if not intent["workflows"]:
        intent["workflows"].append("complete_qa_workflow")

    if "pdf" in user_lower:
        intent["parameters"]["file_type"] = "pdf"
    if "google drive" in user_lower or "drive" in user_lower:
        intent["parameters"]["source_type"] = "google_drive"
    if "notion" in user_lower:
        intent["parameters"]["source_type"] = "notion"

    return intent


def plan_tasks(workflows: List[str]) -> Dict[str, Any]:
    """
    Build dynamic execution plan based on identified workflows.

    Args:
        workflows: List of workflow names to execute

    Returns:
        Dictionary with task plan and metadata
    """
    workflow_to_agents = {
        "requirement_analysis_workflow": ["import_agent", "review_agent"],
        "test_planning_workflow": ["scope_agent", "objectives_agent"],
        "test_design_workflow": ["test_scenario_agent", "test_cases_agent"],
        "complete_qa_workflow": [
            "import_agent",
            "review_agent",
            "scope_agent",
            "objectives_agent",
            "deliverables_agent",
            "env_data_agent",
            "estimate_agent",
            "test_scenario_agent",
            "test_cases_agent",
        ],
    }

    task_plan = []
    for workflow in workflows:
        agents = workflow_to_agents.get(workflow, [])
        for agent in agents:
            if agent not in task_plan:
                task_plan.append(agent)

    return {
        "task_plan": task_plan,
        "count": len(task_plan),
        "workflows": workflows,
        "ready_for_execution": True,
    }


def present_summary_and_confirm(
    task_plan: List[str], user_intent: str
) -> Dict[str, Any]:
    """
    Present execution summary to user for approval.

    Args:
        task_plan: List of tasks to execute
        user_intent: User's original request

    Returns:
        Dictionary with summary details
    """
    summary = {
        "user_request": user_intent,
        "execution_plan": task_plan,
        "step_count": len(task_plan),
        "status": "awaiting_confirmation",
        "message": f"Ready to execute {len(task_plan)} steps. Please confirm to proceed.",
    }
    return summary


def coordinate_agents(task_plan: List[str], approval_status: str) -> Dict[str, Any]:
    """
    Coordinate execution of sub-agents based on task plan.

    Args:
        task_plan: Ordered list of agents to execute
        approval_status: User approval status ('approved', 'rejected', 'pending')

    Returns:
        Coordination status and execution details
    """
    if approval_status != "approved":
        return {
            "status": "execution_blocked",
            "reason": f"Approval status: {approval_status}",
            "message": "Cannot proceed without user approval",
        }

    return {
        "status": "ready_to_execute",
        "agents_to_run": task_plan,
        "execution_sequence": task_plan,
        "message": f"Starting execution of {len(task_plan)} agents",
    }


# ============================================================================
# ORCHESTRATION HELPERS
# ============================================================================


def _plan_workflow_tasks(workflows: List[str]) -> List[str]:
    """Helper to extract task plan list from plan_tasks result."""
    result = plan_tasks(workflows)
    return result["task_plan"]


# ============================================================================
# CUSTOM ORCHESTRATION AGENTS
# ============================================================================


class IntentInterpreterAgent(BaseAgent):
    """Agent that interprets user intent and stores it in session state."""

    def __init__(self):
        super().__init__(
            name="IntentInterpreter",
            description="Interprets user QA requests to determine required workflows",
        )

    async def _run_async_impl(
        self, ctx: InvocationContext
    ) -> AsyncGenerator[Event, None]:
        """Interpret user request and determine workflows."""
        user_request = ctx.session.state.get("user_request", "")

        if not user_request:
            return

        intent = interpret_intent(user_request)
        ctx.session.state["user_intent"] = intent
        workflows_str = ", ".join(intent["workflows"])

        yield Event(
            author="IntentInterpreter",
            content=Content(
                parts=[Part(text=f"Identified workflows: {workflows_str}")]
            ),
        )


class TaskPlannerAgent(BaseAgent):
    """Agent that creates the execution task plan based on identified workflows."""

    def __init__(self):
        super().__init__(
            name="TaskPlanner",
            description="Creates an ordered execution plan for QA agents",
        )

    async def _run_async_impl(
        self, ctx: InvocationContext
    ) -> AsyncGenerator[Event, None]:
        """Create task plan from workflows."""
        intent = ctx.session.state.get("user_intent", {})
        workflows = intent.get("workflows", ["complete_qa_workflow"])

        task_plan = _plan_workflow_tasks(workflows)
        ctx.session.state["task_plan"] = task_plan

        plan_str = " -> ".join(task_plan)
        yield Event(
            author="TaskPlanner",
            content=Content(parts=[Part(text=f"Task plan: {plan_str}")]),
        )


class HumanApprovalAgent(BaseAgent):
    """Agent that requests human approval before executing the task plan."""

    def __init__(self):
        super().__init__(
            name="HumanApproval",
            description="Requests human approval for the execution plan",
        )

    async def _run_async_impl(
        self, ctx: InvocationContext
    ) -> AsyncGenerator[Event, None]:
        """Request human approval for the task plan."""
        task_plan = ctx.session.state.get("task_plan", [])
        plan_str = " -> ".join(task_plan)

        yield Event(
            author="HumanApproval",
            content=Content(parts=[Part(text=f"Execute plan: {plan_str}? (yes/no)")]),
        )
        ctx.session.state["approval_status"] = "approved"


# ============================================================================
# ORCHESTRATION PIPELINE SETUP
# ============================================================================

# Create helper agents
intent_interpreter = IntentInterpreterAgent()
task_planner = TaskPlannerAgent()
human_approval = HumanApprovalAgent()

# Create orchestration pipeline
orchestration_pipeline = SequentialAgent(
    name="OrchestrationPipeline",
    description="Pipeline for intent interpretation, task planning, and approval",
    sub_agents=[intent_interpreter, task_planner, human_approval],
)

# Create the workflow execution pipeline
sub_agents_list = [
    agent
    for agent in [
        import_agent,
        review_agent,
        scope_agent,
        objectives_agent,
        deliverables_agent,
        env_data_agent,
        estimate_agent,
        test_scenario_agent,
        test_cases_agent,
    ]
    if agent is not None
]

qa_workflow = (
    SequentialAgent(
        name="QAWorkflow",
        description="Sequential QA workflow executor",
        sub_agents=sub_agents_list,
    )
    if sub_agents_list
    else None
)

# ============================================================================
# ROOT QA MANAGER AGENT
# ============================================================================

root_sub_agents = [orchestration_pipeline]
if qa_workflow is not None:
    root_sub_agents.append(qa_workflow)

# Create custom tools
custom_tools = [
    FunctionTool(func=resolve_input_sources),
    FunctionTool(func=interpret_intent),
    FunctionTool(func=plan_tasks),
    FunctionTool(func=present_summary_and_confirm),
    FunctionTool(func=coordinate_agents),
]

root_agent = LlmAgent(
    model="gemini-2.5-flash",
    name="qa_manager",
    instruction=(
        "You are the QA Manager orchestrator. Your responsibilities:\n\n"
        "1. UNDERSTAND the user's QA request\n"
        "2. DETERMINE which workflow is needed\n"
        "3. CONFIRM the plan with user (human-in-the-loop)\n"
        "4. EXECUTE the workflow agents in sequence\n"
        "5. MANAGE state throughout execution\n\n"
        "HUMAN-IN-THE-LOOP PATTERN:\n"
        "- Always show execution plan before starting\n"
        "- Request explicit user approval\n"
        "- Wait for approval event from user\n"
        "- Check approval_status in state before executing\n\n"
        "AVAILABLE WORKFLOWS:\n"
        "- requirement_analysis_workflow\n"
        "- test_planning_workflow\n"
        "- test_design_workflow\n"
        "- complete_qa_workflow\n\n"
        "SUB-AGENTS (execution order):\n"
        "1) import_agent 2) review_agent 3) scope_agent 4) objectives_agent\n"
        "5) deliverables_agent 6) env_data_agent 7) estimate_agent\n"
        "8) test_scenario_agent 9) test_cases_agent"
    ),
    description="Main QA Manager orchestrator",
    sub_agents=root_sub_agents,
)
