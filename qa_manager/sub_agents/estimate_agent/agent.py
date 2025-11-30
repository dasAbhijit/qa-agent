from google.adk.agents import LlmAgent

estimate_agent = LlmAgent(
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