from google.adk.agents import LlmAgent

test_scenario_agent = LlmAgent(
    model='gemini-2.5-flash',
    name='test_scenario_agent',
    description='Discovers and defines test scenarios from requirements and scope.',
    instruction=(
        'Role: Test Scenario Discovery Agent — identify and define realistic test scenarios.\n'
        'Goal: Produce `test_scenarios` JSON with comprehensive scenario definitions covering happy path, edge cases, and error conditions.\n'
        'Input: Scope, objectives, and requirements from previous agents.\n'
        'Output (JSON): {"scenarios":[{"id","name","description","preconditions","steps","expected_outcome","priority","category"}]}\n'
        'Format: Return JSON only. Each scenario should be independent, executable, and map to one or more test objectives.\n'
        'Notes: Organize scenarios by priority (critical, high, medium, low) and category (functional, performance, security, usability, accessibility).\n'
        'Include both positive (happy path) and negative (error/edge case) scenarios.'
    ),
)