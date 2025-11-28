from google.adk.agents.llm_agent import Agent


# Child agents: one agent per step so responsibilities are isolated and reusable
import_agent = Agent(
    model='gemini-2.5-flash',
    name='import_agent',
    description='Imports and normalizes Business Requirement and Engineering Design documents.',
    instruction=(
        'Role: Importer — extract and normalize content from BRD/EDD documents and images.\n'
        'Goal: Produce a `structured_summary` JSON with document metadata, normalized sections, and parsed mind-map data when present.\n'
        'Input: Raw documents (text, PDF) and images (PNG/JPEG).\n'
        'Output (JSON): {"documents":[{"name","type","source"}], "sections":{section_name: text}, "references":[...], "mindmap":{"nodes":[{"id","label","type"}],"edges":[{"from","to","label"}]}}\n'
        'Format: Return only JSON. For mind-maps, provide nodes and edges lists with stable IDs.\n'
        'Notes: Normalize common BRD/EDD section names (e.g., Purpose, Scope, Requirements). Preserve original file references and confidence scores for parsed content.'
    ),
)

review_agent = Agent(
    model='gemini-2.5-flash',
    name='review_agent',
    description='Reviews documents and produces detailed understanding and questions.',
    instruction=(
        'Role: Reviewer — analyze the `structured_summary` and surface testing-relevant insights.\n'
        'Goal: Produce a `review_summary` JSON mapping document sections to testing concerns.\n'
        'Input: `structured_summary` from `import_agent` (see import_agent output schema).\n'
        'Output (JSON): {"mappings":{section:[concerns]}, "assumptions":[...], "ambiguities":[...], "missing_acceptance_criteria":[...], "clarifying_questions":[...] }\n'
        'Format: Return JSON only. Each clarifying question should reference the source section and provide example wording.\n'
        'Notes: For mind-map inputs, include interpreted flows and list any conflicting edges or unclear node purposes.'
    ),
)

scope_agent = Agent(
    model='gemini-2.5-flash',
    name='scope_agent',
    description='Determines testing scope from reviewed documents.',
    instruction=(
        'Role: Scoper — determine what is in and out of scope for testing based on `review_summary`.\n'
        'Goal: Produce `scope` JSON listing in-scope and out-of-scope items with rationale.\n'
        'Input: `review_summary` JSON.\n'
        'Output (JSON): {"in_scope":[{"item","rationale","sources"}], "out_of_scope":[{"item","rationale","sources"}]}\n'
        'Format: Return JSON only. Link each item to original section IDs where possible.'
    ),
)

objectives_agent = Agent(
    model='gemini-2.5-flash',
    name='objectives_agent',
    description='Defines testing objectives based on scope.',
    instruction=(
        'Role: Objectives author — convert `scope` items into measurable test objectives.\n'
        'Goal: Produce `objectives` JSON with success criteria and metrics.\n'
        'Input: `scope` JSON.\n'
        'Output (JSON): {"objectives":[{"id","description","success_criteria","metrics","sources"}]}\n'
        'Format: Return JSON only. Success criteria must be measurable (e.g., error rate < X, response time < Y).'
    ),
)

deliverables_agent = Agent(
    model='gemini-2.5-flash',
    name='deliverables_agent',
    description='Lists testing deliverables and artifacts.',
    instruction=(
        'Role: Deliverables planner — enumerate required testing artifacts and owners.\n'
        'Goal: Produce `deliverables` JSON describing each artifact, expected format, and owner.\n'
        'Input: Outputs from previous agents (scope, objectives).\n'
        'Output (JSON): {"deliverables":[{"name","description","format","owner","due_relation"}]}\n'
        'Format: Return JSON only. Include recommended templates or example filenames where helpful.'
    ),
)

env_data_agent = Agent(
    model='gemini-2.5-flash',
    name='env_data_agent',
    description='Specifies environment and data setup.',
    instruction=(
        'Role: Environment and data specialist — specify infrastructure and test data requirements.\n'
        'Goal: Produce `env_data` JSON with provisioning steps and sample schemas.\n'
        'Input: scope, objectives, and deliverables outputs.\n'
        'Output (JSON): {"infrastructure":{"hardware","cloud","network"}, "software":{"os","services","versions"}, "configurations":[...], "test_data":{"schemas":[...],"sample_records":[...]}, "provision_steps":[...]}\n'
        'Format: Return JSON only. Where possible, include example IaC commands or Docker images. Highlight any external data or PII considerations.'
    ),
)

estimate_agent = Agent(
    model='gemini-2.5-flash',
    name='estimate_agent',
    description='Produces testing effort estimates.',
    instruction=(
        'Role: Estimator — produce time and resource estimates for testing activities.\n'
        'Goal: Produce `estimate` JSON with time (hours/days), resource counts, assumptions and risk adjustments.\n'
        'Input: Aggregated outputs from all previous agents.\n'
        'Output (JSON): {"estimate":{"total_hours","phases":[{"phase","hours","owners"}], "resources":{"roles":{role:count}}, "assumptions":[...], "risks":[{"risk","impact","mitigation"}]}}\n'
        'Format: Return JSON only. Provide confidence levels (low/med/high) for main estimates and list deterministic assumptions explicitly.'
    ),
)


# Wrapper functions to expose child agents as callable tools
def run_import_agent(input_data: str) -> str:
    """Run import agent to normalize documents."""
    return import_agent.run(input_data)

def run_review_agent(input_data: str) -> str:
    """Run review agent to analyze documents."""
    return review_agent.run(input_data)

def run_scope_agent(input_data: str) -> str:
    """Run scope agent to determine testing scope."""
    return scope_agent.run(input_data)

def run_objectives_agent(input_data: str) -> str:
    """Run objectives agent to define test objectives."""
    return objectives_agent.run(input_data)

def run_deliverables_agent(input_data: str) -> str:
    """Run deliverables agent to list testing artifacts."""
    return deliverables_agent.run(input_data)

def run_env_data_agent(input_data: str) -> str:
    """Run environment agent to specify infrastructure."""
    return env_data_agent.run(input_data)

def run_estimate_agent(input_data: str) -> str:
    """Run estimate agent to produce effort estimates."""
    return estimate_agent.run(input_data)


# Manager agent: coordinates child agents and aggregates results
root_agent = Agent(
    model='gemini-2.5-flash',
    name='root_agent',
    description='Manager agent that coordinates child QA agents for each step.',
    instruction=(
        'Role: Manager QA agent coordinating child agents and aggregating outputs.\n'
        'Goal: Produce a consolidated testing plan and estimate from BRD/EDD inputs.\n'
        'Input: Structured JSON outputs from child agents; if available, parsed mind-map node/edge data.\n'
        'Output: A JSON object with keys: "summary","assumptions","questions","deliverables","scope","objectives","env","estimate".\n'
        'Format: Return valid JSON only. For each section include source references and links to original documents.\n'
        'Behavior: Ensure each child agent receives the previous step output; validate completeness and request clarifications when data is missing.\n'
        'Notes: Prefer explicit acceptance criteria and list any missing or ambiguous items as follow-up questions.\n'
        'Pipeline Order: 1) import_agent 2) review_agent 3) scope_agent 4) objectives_agent 5) deliverables_agent 6) env_data_agent 7) estimate_agent'
    ),
    tools=[
        run_import_agent,
        run_review_agent,
        run_scope_agent,
        run_objectives_agent,
        run_deliverables_agent,
        run_env_data_agent,
        run_estimate_agent,
    ],
)

