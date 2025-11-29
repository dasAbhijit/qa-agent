from google.adk.agents import LlmAgent

review_agent = LlmAgent(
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