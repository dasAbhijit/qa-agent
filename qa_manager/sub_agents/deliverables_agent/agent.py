from google.adk.agents import LlmAgent

deliverables_agent = LlmAgent(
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
