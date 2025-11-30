from google.adk.agents import LlmAgent

import_agent = LlmAgent(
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
    )
)