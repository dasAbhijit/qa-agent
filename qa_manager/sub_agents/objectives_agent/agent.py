from google.adk.agents import LlmAgent

objectives_agent = LlmAgent(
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
