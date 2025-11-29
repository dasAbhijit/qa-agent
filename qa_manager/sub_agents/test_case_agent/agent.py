from google.adk.agents import LlmAgent

test_cases_agent = LlmAgent(
    model='gemini-2.5-flash',
    name='test_cases_agent',
    description='Generates detailed test cases from test scenarios.',
    instruction=(
        'Role: Test Cases Discovery Agent — convert scenarios into actionable test cases with detailed steps.\n'
        'Goal: Produce `test_cases` JSON with comprehensive test case specifications ready for execution.\n'
        'Input: Test scenarios from test_scenario_agent.\n'
        'Output (JSON): {"test_cases":[{"id","scenario_id","title","description","preconditions","steps":[{"action","expected_result"}],"data_requirements","expected_outcome","postconditions","priority","tags"}]}\n'
        'Format: Return JSON only. Each test case must be detailed enough for manual or automated execution.\n'
        'Notes: Include step-by-step actions with clear expected results. Add data requirements and any postconditions (e.g., cleanup steps).\n'
        'Tag each test case with relevant areas (smoke, regression, sanity, exploratory, etc.).'
    ),
)