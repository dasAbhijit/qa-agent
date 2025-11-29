from google.adk.agents import LlmAgent

scope_agent = LlmAgent(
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
