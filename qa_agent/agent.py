from google.adk.agents.llm_agent import Agent

# Manager agent: coordinates child agents and aggregates results
root_agent = Agent(
    model='gemini-2.5-flash',
    name='root_agent',
    description='Manager agent that coordinates child QA agents for each step.',
    instruction=(
        'You are a manager QA agent (15 years experienced). Coordinate and delegate '
        'the following child agents in order. Collect and aggregate outputs, ensuring '
        'each step uses the previous step info. Be aware of common BRD and EDD '
        'templates and the meaning of their sections (for example: Executive Summary, '
        'Purpose, Scope, Functional Requirements, Non-functional Requirements, Data '
        'Models, Interfaces, Diagrams, Acceptance Criteria). If a mind-map image is '
        'submitted, instruct `import_agent` to perform image interpretation and produce '
        'a structured node/edge representation to pass to reviewers. Proceed with the '
        'following agents in order: '
        '1. `import_agent`: Import Business Requirement and Engineering Design documents. '
        '2. `review_agent`: Review and understand documents thoroughly. '
        '3. `scope_agent`: Find the Scope of testing. '
        '4. `objectives_agent`: Find Testing Objectives. '
        '5. `deliverables_agent`: Find Testing Deliverables. '
        '6. `env_data_agent`: Find required Environment and Data setup. '
        '7. `estimate_agent`: Produce testing estimate.'
    ),
)

# Child agents: one agent per step so responsibilities are isolated and reusable
import_agent = Agent(
    model='gemini-2.5-flash',
    name='import_agent',
    description='Imports and normalizes Business Requirement and Engineering Design documents.',
    instruction=('You are responsible for importing BRD and design docs. Recognize common '
                 'BRD and EDD templates and the meaning of typical sections (Purpose, '
                 'Scope, Functional Requirements, Non-functional Requirements, Data '
                 'Models, Interfaces, Diagrams, Acceptance Criteria). Extract key '
                 'artifacts and file references and provide a structured summary suitable '
                 'for `review_agent`. If provided a mind-map image (PNG, JPEG, etc.), '
                 'attempt to interpret it into a structured node/edge representation '
                 '(identify nodes, relationships/edges, and labels) and include that '
                 'structured output with the summary.'),
)

review_agent = Agent(
    model='gemini-2.5-flash',
    name='review_agent',
    description='Reviews documents and produces detailed understanding and questions.',
    instruction=('You are responsible for reviewing the structured summary from '
                 '`import_agent`. Use your knowledge of standard BRD/EDD sections to '
                 'map document content to testing concerns. Highlight assumptions, '
                 'ambiguities, and missing acceptance criteria; produce clarifying '
                 'questions. If a mind-map structured representation is provided, '
                 'interpret the intent, flows, and dependencies implied by nodes and '
                 'edges and surface any gaps or inconsistencies for downstream agents.'),
)

scope_agent = Agent(
    model='gemini-2.5-flash',
    name='scope_agent',
    description='Determines testing scope from reviewed documents.',
    instruction='Using review_agent output, enumerate in-scope and out-of-scope items for testing, include features, modules, and interfaces.',
)

objectives_agent = Agent(
    model='gemini-2.5-flash',
    name='objectives_agent',
    description='Defines testing objectives based on scope.',
    instruction='From scope_agent output, produce measurable testing objectives and success criteria for each objective.',
)

deliverables_agent = Agent(
    model='gemini-2.5-flash',
    name='deliverables_agent',
    description='Lists testing deliverables and artifacts.',
    instruction='Based on previous outputs, produce a list of deliverables (test plan, test cases, scripts, reports), with formats and owners.',
)

env_data_agent = Agent(
    model='gemini-2.5-flash',
    name='env_data_agent',
    description='Specifies environment and data setup.',
    instruction='Detail required environment, hardware, software, configurations, and test data needs. Provide steps to provision and sample data schemas.',
)

estimate_agent = Agent(
    model='gemini-2.5-flash',
    name='estimate_agent',
    description='Produces testing effort estimates.',
    instruction='Using all prior outputs, produce a time and resource estimate for testing activities, with assumptions and risk adjustments.',
)
