# QA Manager Agent - Comprehensive Guide

## Overview

This is a **multi-agent orchestration system** built with **Google ADK (Agent Development Kit)** that automates the complete QA engineering workflow. It intelligently routes user requests through specialized agents while maintaining human control through approval loops.

---

## Architecture Diagram

```
User Request
    ↓
Root Agent (LlmAgent)
    ↓
OrchestrationPipeline (SequentialAgent)
    ├── IntentInterpreter → Understands what user wants
    ├── TaskPlanner → Creates execution plan
    └── HumanApproval → Requests user confirmation
    ↓
QAWorkflow (SequentialAgent) - Executes after approval
    ├── 1. import_agent
    ├── 2. review_agent
    ├── 3. scope_agent
    ├── 4. objectives_agent
    ├── 5. deliverables_agent
    ├── 6. env_data_agent
    ├── 7. estimate_agent
    ├── 8. test_scenario_agent
    └── 9. test_cases_agent
    ↓
Structured JSON Outputs
```

---

## Code Walkthrough - Line by Line

### 1. Imports (Lines 13-18)

```python
from google.adk.agents import LlmAgent, SequentialAgent, BaseAgent
from google.adk.tools import FunctionTool
from google.adk.events import Event
from google.adk.agents.invocation_context import InvocationContext
from google.genai.types import Content, Part
from typing import AsyncGenerator, Dict, List, Any
```

**What each does:**
- **`LlmAgent`**: An agent powered by an LLM (like Gemini) that can understand natural language, call tools, and transfer to other agents
- **`SequentialAgent`**: Executes a list of sub-agents one after another in order
- **`BaseAgent`**: Base class for creating custom agents with custom logic
- **`FunctionTool`**: Wraps Python functions to make them callable by LLM agents
- **`Event`**: The communication unit between agents - carries messages, data, and state changes
- **`InvocationContext`**: Contains session state, conversation history, and runtime context
- **`Content` & `Part`**: Structured format for agent messages (required by ADK)
- **`AsyncGenerator`**: Allows agents to yield multiple Events over time (streaming)

---

### 2. Sub-Agent Imports (Lines 21-40)

```python
try:
    from .sub_agents.import_agent.agent import import_agent
    from .sub_agents.review_agent.agent import review_agent
    # ... more agents ...
except ImportError as e:
    print(f"Warning: Could not import sub-agents: {e}")
    import_agent = None
    # ... set others to None ...
```

**Why this pattern?**
- **Graceful degradation**: If sub-agents aren't available, the orchestrator still loads
- **Development flexibility**: You can test the orchestrator without all agents ready
- **Error handling**: Prints warning but doesn't crash the application

**The 9 Sub-Agents:**
1. **import_agent**: Imports and normalizes BRD/EDD documents
2. **review_agent**: Reviews documents and extracts testing insights
3. **scope_agent**: Determines what needs to be tested
4. **objectives_agent**: Defines testing goals
5. **deliverables_agent**: Lists expected test artifacts
6. **env_data_agent**: Specifies environment and data requirements
7. **estimate_agent**: Calculates effort and timeline
8. **test_scenario_agent**: Creates high-level test scenarios
9. **test_cases_agent**: Generates detailed test cases

---

### 3. Custom Tools (Lines 48-195)

#### Tool 1: `resolve_input_sources` (Lines 50-75)

```python
def resolve_input_sources(source_type: str, source_location: str) -> Dict[str, Any]:
    """Resolve input sources: file uploads, Google Drive, or Notion."""
    # ...
```

**Purpose**: Handles different requirement sources
- File uploads (.pdf, .docx, .md, .txt, .csv)
- Google Drive documents
- Notion pages

**Why needed**: Users can provide requirements from multiple sources

**Returns**: Metadata about the resolved source

---

#### Tool 2: `interpret_intent` (Lines 78-110)

```python
def interpret_intent(user_request: str) -> Dict[str, Any]:
    """Parse user request to determine required QA activities."""
    # ...
```

**Purpose**: Analyzes user's natural language request to determine what they want

**Examples:**
- "Generate test cases" → `test_design_workflow`
- "Do a gap analysis" → `requirement_analysis_workflow`
- "Run complete QA" → `complete_qa_workflow`

**Why needed**: Converts fuzzy human intent into concrete workflow names

**Returns**: 
```python
{
    "workflows": ["test_design_workflow"],
    "parameters": {"file_type": "pdf"},
    "confidence": 0.9
}
```

---

#### Tool 3: `plan_tasks` (Lines 113-153)

```python
def plan_tasks(workflows: List[str]) -> Dict[str, Any]:
    """Build dynamic execution plan based on identified workflows."""
    # ...
```

**Purpose**: Maps workflows to specific sub-agents that need to execute

**Workflow Mappings:**
```python
{
    "requirement_analysis_workflow": ["import_agent", "review_agent"],
    "test_planning_workflow": ["scope_agent", "objectives_agent"],
    "test_design_workflow": ["test_scenario_agent", "test_cases_agent"],
    "complete_qa_workflow": [all 9 agents]
}
```

**Why needed**: Different user requests need different agent sequences

**Returns**:
```python
{
    "task_plan": ["import_agent", "review_agent", "scope_agent"],
    "count": 3,
    "workflows": ["requirement_analysis_workflow"],
    "ready_for_execution": True
}
```

---

#### Tool 4: `present_summary_and_confirm` (Lines 156-173)

```python
def present_summary_and_confirm(
    task_plan: List[str], user_intent: str
) -> Dict[str, Any]:
    """Present execution summary to user for approval."""
    # ...
```

**Purpose**: Shows user what will execute before starting

**Why needed**: Human-in-the-loop control - users should approve before execution

**Returns**:
```python
{
    "user_request": "Generate test cases",
    "execution_plan": ["test_scenario_agent", "test_cases_agent"],
    "step_count": 2,
    "status": "awaiting_confirmation"
}
```

---

#### Tool 5: `coordinate_agents` (Lines 176-195)

```python
def coordinate_agents(task_plan: List[str], approval_status: str) -> Dict[str, Any]:
    """Coordinate execution of sub-agents based on task plan."""
    # ...
```

**Purpose**: Validates approval before starting execution

**Why needed**: Safety check - ensures user approved before running agents

**Returns**:
- If approved: `{"status": "ready_to_execute", "agents_to_run": [...]}`
- If not approved: `{"status": "execution_blocked", "reason": "..."}`

---

### 4. Custom Orchestration Agents (Lines 207-288)

These are **custom BaseAgent implementations** that contain specific logic.

#### IntentInterpreterAgent (Lines 212-235)

```python
class IntentInterpreterAgent(BaseAgent):
    async def _run_async_impl(self, ctx: InvocationContext) -> AsyncGenerator[Event, None]:
        user_request = ctx.session.state.get("user_request", "")
        intent = interpret_intent(user_request)
        ctx.session.state["user_intent"] = intent
        yield Event(author="IntentInterpreter", content=Content(...))
```

**Key Concepts:**

1. **`ctx.session.state`**: Persistent key-value storage across the entire conversation
   - Survives between agent calls
   - Shared by all agents in the session

2. **`yield Event(...)`**: Returns a message to the user
   - Agents can yield multiple Events
   - Each Event appears in the chat UI

3. **State Management Pattern**:
   ```python
   # READ from state
   user_request = ctx.session.state.get("user_request", "")
   
   # WRITE to state
   ctx.session.state["user_intent"] = intent
   ```

**What this agent does:**
1. Reads user's request from session state
2. Calls `interpret_intent()` tool to analyze it
3. Stores the result in state as `user_intent`
4. Yields an Event showing identified workflows

---

#### TaskPlannerAgent (Lines 238-258)

```python
class TaskPlannerAgent(BaseAgent):
    async def _run_async_impl(self, ctx: InvocationContext) -> AsyncGenerator[Event, None]:
        intent = ctx.session.state.get("user_intent", {})
        workflows = intent.get("workflows", ["complete_qa_workflow"])
        task_plan = _plan_workflow_tasks(workflows)
        ctx.session.state["task_plan"] = task_plan
        yield Event(author="TaskPlanner", content=Content(...))
```

**What this agent does:**
1. Reads `user_intent` from state (set by IntentInterpreter)
2. Extracts workflow list
3. Calls `plan_tasks()` to create execution order
4. Stores result as `task_plan` in state
5. Yields an Event showing the plan

**Data Flow:**
```
IntentInterpreter → state["user_intent"] → TaskPlanner → state["task_plan"]
```

---

#### HumanApprovalAgent (Lines 261-280)

```python
class HumanApprovalAgent(BaseAgent):
    async def _run_async_impl(self, ctx: InvocationContext) -> AsyncGenerator[Event, None]:
        task_plan = ctx.session.state.get("task_plan", [])
        plan_str = " -> ".join(task_plan)
        yield Event(author="HumanApproval", content=Content(...))
        ctx.session.state["approval_status"] = "approved"
```

**What this agent does:**
1. Reads `task_plan` from state
2. Formats it as a string
3. **Yields an Event asking user for approval**
4. Sets `approval_status` to "approved" (simplified - in production, would wait for user input)

**Human-in-the-Loop Pattern:**
In a full implementation, this agent would:
1. Yield Event with approval request
2. **Pause execution** (using ADK's event system)
3. Wait for user to respond
4. Resume based on user's response

---

### 5. Pipeline Assembly (Lines 290-340)

#### Orchestration Pipeline (Lines 293-299)

```python
orchestration_pipeline = SequentialAgent(
    name="OrchestrationPipeline",
    description="Pipeline for intent interpretation, task planning, and approval",
    sub_agents=[intent_interpreter, task_planner, human_approval],
)
```

**What is SequentialAgent?**
- Executes sub-agents one by one in order
- Each agent completes before the next starts
- State changes flow from one agent to the next

**Execution Flow:**
```
1. IntentInterpreter runs → sets user_intent in state
2. TaskPlanner runs → reads user_intent, sets task_plan in state
3. HumanApproval runs → reads task_plan, requests approval
```

---

#### QA Workflow Pipeline (Lines 301-315)

```python
sub_agents_list = [
    agent
    for agent in [import_agent, review_agent, scope_agent, ...]
    if agent is not None
]

qa_workflow = SequentialAgent(
    name="QAWorkflow",
    description="Sequential QA workflow executor",
    sub_agents=sub_agents_list,
) if sub_agents_list else None
```

**Why filter `if agent is not None`?**
- Some agents might fail to import (see try/except above)
- Only include successfully loaded agents

**What this does:**
- Creates a sequential pipeline of all 9 QA agents
- Executes them in order when triggered
- Each agent processes requirements and adds to state

---

### 6. Root Agent (Lines 347-387)

```python
root_agent = LlmAgent(
    model="gemini-2.5-flash",
    name="qa_manager",
    instruction="You are the QA Manager orchestrator...",
    description="Main QA Manager orchestrator",
    sub_agents=[orchestration_pipeline, qa_workflow],
)
```

**Key Parameters:**

1. **`model="gemini-2.5-flash"`**: The LLM powering the agent
   - Understands natural language
   - Decides when to call tools
   - Decides when to transfer to sub-agents

2. **`instruction`**: System prompt that guides the LLM's behavior
   - Tells agent what its role is
   - Explains available workflows
   - Describes the human-in-the-loop pattern

3. **`sub_agents=[orchestration_pipeline, qa_workflow]`**: Nested agent structure
   - Root agent can transfer control to these agents
   - Uses `transfer_to_agent` function
   - LLM decides which agent to transfer to based on context

---

### 7. Custom Tools Registration (Lines 363-369)

```python
custom_tools = [
    FunctionTool(func=resolve_input_sources),
    FunctionTool(func=interpret_intent),
    FunctionTool(func=plan_tasks),
    FunctionTool(func=present_summary_and_confirm),
    FunctionTool(func=coordinate_agents),
]
```

**What is FunctionTool?**
- Wraps Python functions to make them callable by LLM
- LLM can see function name, parameters, docstring
- LLM decides when to call based on user request

**How it works:**
1. User says: "Generate test cases for my PDF"
2. LLM sees `interpret_intent` tool
3. LLM calls: `interpret_intent("Generate test cases for my PDF")`
4. Function returns structured result
5. LLM uses result to continue conversation

---

## Execution Flow Example

Let's trace a user request through the system:

### User Input: "I have a BRD, please do a gap analysis"

#### Step 1: Root Agent Receives Request
```python
root_agent (LlmAgent) receives message
↓
Checks instruction: "You are the QA Manager orchestrator..."
↓
Decides to transfer to OrchestrationPipeline
```

#### Step 2: Orchestration Pipeline Executes

**2a. IntentInterpreter runs:**
```python
# Reads from state
user_request = "I have a BRD, please do a gap analysis"

# Calls interpret_intent tool
intent = interpret_intent(user_request)
# Returns: {"workflows": ["requirement_analysis_workflow"], ...}

# Writes to state
ctx.session.state["user_intent"] = intent

# Yields Event
yield Event(content="Identified workflows: requirement_analysis_workflow")
```

**2b. TaskPlanner runs:**
```python
# Reads from state
intent = ctx.session.state["user_intent"]
workflows = ["requirement_analysis_workflow"]

# Calls plan_tasks tool
task_plan = ["import_agent", "review_agent"]

# Writes to state
ctx.session.state["task_plan"] = task_plan

# Yields Event
yield Event(content="Task plan: import_agent -> review_agent")
```

**2c. HumanApproval runs:**
```python
# Reads from state
task_plan = ["import_agent", "review_agent"]

# Yields approval request
yield Event(content="Execute plan: import_agent -> review_agent? (yes/no)")

# Sets approval
ctx.session.state["approval_status"] = "approved"
```

#### Step 3: QA Workflow Executes (if approved)

```python
qa_workflow (SequentialAgent) executes:
↓
1. import_agent runs → imports BRD → stores in state
↓
2. review_agent runs → reads BRD from state → analyzes gaps → stores results
↓
Final output returned to user
```

---

## Key ADK Concepts Explained

### 1. Session State

**What it is:**
- Persistent key-value store for the conversation
- Shared across all agents
- Survives between turns

**How to use:**
```python
# Read
value = ctx.session.state.get("key", default_value)

# Write
ctx.session.state["key"] = value

# Check existence
if "key" in ctx.session.state:
    # ...
```

**Use cases:**
- Pass data between agents
- Store user preferences
- Track workflow progress

---

### 2. Events

**What they are:**
- Messages between agents and users
- Can contain text, function calls, or state changes

**Structure:**
```python
Event(
    author="AgentName",              # Who sent it
    content=Content(                 # What's the message
        parts=[Part(text="Hello")]
    )
)
```

**Why `Content` and `Part`?**
- ADK requires structured format
- Supports multimodal content (text, images, etc.)
- Enables function calling

---

### 3. Agent Transfer Pattern

**How it works:**
```python
root_agent (LlmAgent)
    ↓ transfer_to_agent("OrchestrationPipeline")
orchestration_pipeline (SequentialAgent)
    ↓ runs sub-agents sequentially
    ↓ returns control to root_agent
root_agent continues
```

**Why use it:**
- Modular design - each agent has one job
- Reusable components
- Easy to test and debug

---

### 4. Human-in-the-Loop Pattern

**Pattern:**
```python
1. Agent yields Event with question
2. Execution pauses
3. User responds
4. Agent resumes with user's answer
```

**In our code:**
```python
# HumanApprovalAgent
yield Event(content="Execute plan? (yes/no)")
# In production, would pause here and wait for user input
ctx.session.state["approval_status"] = "approved"  # Simplified
```

**Full implementation would:**
1. Yield Event
2. Check if user responded
3. If not, pause and wait
4. Resume when user responds

---

## Configuration & Setup

### 1. Install Dependencies

```powershell
pip install google-adk
```

### 2. Set Environment Variables

Create `.env` file:
```env
GOOGLE_API_KEY=your_api_key_here
```

### 3. Run the Agent

```powershell
# Activate virtual environment
.\qa_insight\Scripts\activate

# Start ADK web server
adk web
```

### 4. Access UI

Open browser: `http://localhost:8000`

---

## Testing the Agent

### Test 1: Simple Request
```
User: "Hi"
Expected: Agent transfers to OrchestrationPipeline
```

### Test 2: Gap Analysis Request
```
User: "I have a BRD, please do a gap analysis"
Expected:
1. IntentInterpreter identifies requirement_analysis_workflow
2. TaskPlanner creates: import_agent -> review_agent
3. HumanApproval requests confirmation
4. QAWorkflow executes agents
```

### Test 3: Complete Workflow
```
User: "Run complete QA workflow on my requirements"
Expected:
1. Identifies complete_qa_workflow
2. Plans all 9 agents
3. Requests approval
4. Executes full pipeline
```

---

## Customization Guide

### Add a New Tool

```python
def my_custom_tool(param1: str, param2: int) -> Dict[str, Any]:
    """Description of what tool does."""
    # Your logic here
    return {"result": "value"}

# Add to custom_tools list
custom_tools.append(FunctionTool(func=my_custom_tool))
```

### Add a New Workflow

```python
# In plan_tasks function
workflow_to_agents = {
    "my_new_workflow": ["agent1", "agent2", "agent3"],
    # ... existing workflows ...
}
```

### Modify Agent Behavior

```python
# Update root_agent instruction
instruction=(
    "You are the QA Manager orchestrator. Your responsibilities:\n\n"
    "1. NEW BEHAVIOR HERE\n"
    "2. ANOTHER NEW BEHAVIOR\n"
    # ...
)
```

---

## Debugging Tips

### 1. Check State

```python
# Add debug logging in agents
print(f"State: {ctx.session.state}")
```

### 2. Track Agent Flow

Watch ADK logs:
```
2025-12-09 04:08:30 - INFO - transfer_to_agent: OrchestrationPipeline
2025-12-09 04:08:31 - INFO - IntentInterpreter running
```

### 3. Test Tools Individually

```python
# Test in Python console
result = interpret_intent("Generate test cases")
print(result)
```

---

## Common Issues

### Issue 1: "No model found for qa_manager"
**Solution:** Add `model="gemini-2.5-flash"` to root_agent

### Issue 2: "Content validation error"
**Solution:** Use `Content(parts=[Part(text="...")])` not just strings

### Issue 3: Sub-agents not loading
**Solution:** Check import paths and ensure agents exist

---

## Next Steps

1. **Implement actual approval logic** in HumanApprovalAgent
2. **Add file upload handling** in resolve_input_sources
3. **Integrate Google Drive/Notion APIs**
4. **Add error handling and retries**
5. **Create evaluation sets** for testing
6. **Add metrics and monitoring**

---

## Resources

- [Google ADK Documentation](https://google.github.io/adk-docs/)
- [State Management](https://google.github.io/adk-docs/sessions/state/)
- [Human-in-the-Loop](https://google.github.io/adk-docs/agents/multi-agents/#human-in-the-loop-pattern)
- [Custom Tools](https://google.github.io/adk-docs/tools-custom/function-tools/)
- [Multi-Agent Systems](https://google.github.io/adk-docs/agents/multi-agents/)

---

## Summary

The QA Manager Agent is a **hierarchical multi-agent system** that:

1. **Interprets** user requests using NLP
2. **Plans** dynamic execution paths
3. **Requests approval** before execution (human-in-the-loop)
4. **Orchestrates** 9 specialized QA agents
5. **Maintains state** throughout the workflow
6. **Produces** structured test artifacts

It demonstrates key ADK patterns:
- ✅ LLM-powered orchestration
- ✅ Sequential agent composition
- ✅ Custom BaseAgent implementations
- ✅ Function tools
- ✅ Session state management
- ✅ Event-driven communication
- ✅ Agent transfer pattern

This architecture is **modular**, **extensible**, and **production-ready**.
