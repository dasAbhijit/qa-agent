"""
QA Multi-Agent Application

A sophisticated QA engineering automation system that orchestrates multiple specialized agents
to handle requirement gathering, gap analysis, test planning, and test case design.

Main Components:
- QA Manager Agent: Central orchestrator that implements human-in-the-loop patterns
- Sub-agents: 9 specialized agents for each QA function (import, review, scope, objectives, deliverables, env_data, estimate, test_scenario, test_cases)
- Custom Tools: 5 function tools for orchestration (resolve_input_sources, interpret_intent, plan_tasks, present_summary_and_confirm, coordinate_agents)

Architecture:
- Agent.py: Single consolidated module with QA Manager + tools + orchestration
- Sub_agents/: 9 independent LlmAgent instances
- Workflows: 4 workflow types (requirement_analysis, test_planning, test_design, complete_qa_workflow)
"""

__version__ = "0.1.0"
__author__ = "QA Engineering Team"

# Import main QA Manager components
try:
    from .agent import (
        root_agent,
        orchestration_pipeline,
        qa_workflow,
        custom_tools,
        interpret_intent,
        plan_tasks,
        resolve_input_sources,
        present_summary_and_confirm,
        coordinate_agents,
        IntentInterpreterAgent,
        TaskPlannerAgent,
        HumanApprovalAgent,
    )

    __all__ = [
        "root_agent",
        "orchestration_pipeline",
        "qa_workflow",
        "custom_tools",
        "interpret_intent",
        "plan_tasks",
        "resolve_input_sources",
        "present_summary_and_confirm",
        "coordinate_agents",
        "IntentInterpreterAgent",
        "TaskPlannerAgent",
        "HumanApprovalAgent",
    ]
except ImportError as e:
    print(f"Warning: Could not import QA Manager components: {e}")
    __all__ = []
