from google.adk.agents import LlmAgent

env_data_agent = LlmAgent(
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
