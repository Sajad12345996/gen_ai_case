# Agentic System Enhancements

This document defines a practical roadmap for evolving the current SBTI chatbot into a more agentic system. The goal is to move from a single-turn question-answering flow to a system that can remember context, plan work in steps, validate its own outputs, escalate uncertain cases, and improve over time.

It is intentionally forward-looking. Unless noted otherwise, the items below describe target capabilities rather than features that are already implemented.

## 1. Purpose

The current application already supports natural-language questions, LLM-assisted query generation, and grounded answers from the dataset. The next stage is to make the system more autonomous and trustworthy by adding:

- conversation memory
- multi-step planning
- validation and self-correction loops
- tool selection
- human-in-the-loop escalation
- observability and quality monitoring
- feedback-driven improvement

In short, this roadmap aims to transform the app from a reactive chatbot into a controlled agentic analytics assistant.

## 2. Current Baseline

### What the current system already does

- Accepts natural-language questions about the SBTI dataset
- Routes requests into dataset-query or direct-answer paths
- Uses an LLM to generate pandas code when dataset access is required
- Executes generated code with AST-based parsing and a restricted namespace
- Performs one repair attempt when generated code fails
- Returns structured output plus grounded natural-language explanation

### What is still missing

- No conversation memory across turns
- No deliberate multi-step reasoning or planning layer
- No formal validation stage for user input, generated code, or final output
- No confidence scoring or escalation workflow
- No tool orchestration beyond the current dataset-query flow
- No production-grade feedback loop, tracing, or observability stack
- No systematic human review process for ambiguous or unsafe requests

## 3. Target State

The intended future system should behave like an analytics agent with guardrails.

### Desired characteristics

- **Context-aware**: remembers recent conversation state and resolves follow-up references such as “those companies” or “that region”
- **Plan-driven**: decomposes complex questions into steps instead of relying on a single generated query
- **Self-checking**: validates code and answers before returning them
- **Recoverable**: retries or asks clarifying questions when confidence is low
- **Multimodal in output**: can return text, structured results, charts, and reports depending on the task
- **Observable**: produces logs, traces, metrics, and quality signals for each request
- **Governed**: screens for compliance and escalates unresolved cases to a human reviewer
- **Improving**: learns from user feedback and recurring failure patterns

## 4. Roadmap

The roadmap is organized by implementation maturity.

### Phase 1: Guardrailed Agent Foundation

Focus: make the current single-turn flow safer, more helpful, and easier to extend.

#### 4.1 Conversation Memory

**Goal**: support multi-turn follow-up questions.

**Capabilities**:
- store recent question/answer history by session
- inject recent context into planning prompts
- resolve follow-up references across turns

**Expected benefit**:
- more natural interaction
- fewer repeated questions from the user

#### 4.2 Follow-Up Suggestions

**Goal**: help the user explore the dataset more effectively.

**Capabilities**:
- generate 2-3 relevant next questions after each answer
- adapt suggestions to the current result type
- optionally highlight related dimensions such as sector, region, deadline, or commitment type

**Expected benefit**:
- increased engagement
- easier guided exploration

#### 4.3 Validation with LLM-as-a-Judge

**Goal**: validate generated code before execution and validate answer quality before returning it.

**Capabilities**:
- screen generated code for safety and schema alignment
- check whether the code actually answers the user question
- optionally validate whether the final answer is grounded in the execution result

**Expected benefit**:
- fewer execution failures
- improved answer quality and trust

**Trade-off**:
- more latency and higher LLM usage cost

#### 4.4 Enhanced Self-Correction

**Goal**: move from a basic retry to a more deliberate correction loop.

**Capabilities**:
- retry with structured feedback from the failed execution
- distinguish syntax failures from semantic failures
- fall back to clarification or escalation if retries are exhausted

**Expected benefit**:
- more resilient behavior on difficult queries

### Phase 2: Multi-Step Reasoning and Tooling

Focus: handle more complex questions by introducing explicit planning and tool orchestration.

#### 4.5 Query Planning

**Goal**: break a question into intermediate steps.

**Capabilities**:
- generate a short execution plan
- perform dependent sub-queries
- aggregate or synthesize intermediate results

**Example use cases**:
- compare sectors and regions in the same answer
- compute subgroup summaries before interpretation
- produce ranked outputs with supporting percentages

#### 4.6 Tool Selection

**Goal**: let the system choose the right execution path for the task.

**Potential tools**:
- pandas query execution
- chart generation
- export to CSV/Excel
- report generation
- external search or document lookup if later introduced

**Expected benefit**:
- reduced prompt overloading
- cleaner separation of responsibilities

#### 4.7 Confidence and Result Validation

**Goal**: decide when the system should answer, clarify, retry, or escalate.

**Capabilities**:
- attach confidence to planning and answer synthesis
- flag weak evidence or ambiguous requests
- route uncertain cases into clarification or HITL review

### Phase 3: Advanced Agentic Operation

Focus: add coordinated agents, proactive analysis, and closed-loop improvement.

#### 4.8 Multi-Agent Collaboration

**Goal**: separate responsibilities into specialized agents.

**Potential roles**:
- router
- planner
- analyst
- visualization
- validator
- reporter
- compliance checker

**Expected benefit**:
- better modularity
- easier evaluation of each stage
- more scalable orchestration for complex tasks

#### 4.9 Autonomous Exploration

**Goal**: proactively surface patterns in the data.

**Capabilities**:
- identify missing-data clusters
- detect notable distributions or outliers
- summarize trends without explicit prompting
- present suggested investigations to the user

**Expected benefit**:
- shifts the product from passive answering to active analytical support

#### 4.10 Continuous Learning from Feedback

**Goal**: improve prompts, workflows, and quality checks based on real usage.

**Capabilities**:
- collect user ratings and correction comments
- identify recurring failure patterns
- convert validated corrections into prompt improvements or evaluation examples

**Expected benefit**:
- gradual quality improvement grounded in actual user behavior

## 5. Cross-Cutting Control Layers

The agentic roadmap should be implemented with explicit control layers, not just more prompting.

### 5.1 Compliance Validation

Validate both input and output for Responsible AI concerns.

**Input checks**:
- harmful or abusive content
- privacy-sensitive requests
- discriminatory or biased framing

**Output checks**:
- unsupported claims
- biased or harmful wording
- low-confidence interpretations presented as facts

### 5.2 Human-in-the-Loop Escalation

If the system cannot safely proceed after clarification and retry attempts, it should escalate.

**Escalation pattern**:
1. validate request or output
2. if rejected, request clarification from the user
3. allow up to three clarification attempts
4. if still unresolved, escalate to human review

This is especially important for:
- compliance failures
- persistent code-generation failures
- ambiguous business questions
- disputed or low-trust outputs

### 5.3 Observability and Monitoring

Agentic systems require stronger observability than standard apps because failures are not limited to crashes. They also include bad plans, misleading answers, hallucinated interpretations, and runaway tool usage.

The production direction should include:

- **Metrics**: latency, retries, LLM calls, cost, validation pass rate, user satisfaction
- **Structured logs**: prompt purpose, generated code, repair path, validation decisions, escalation decisions
- **Tracing**: request lifecycle from question intake through planning, execution, validation, and answer synthesis
- **Quality analytics**: negative feedback reasons, empty-result rate, failure clusters, confidence trends

## 6. Recommended Implementation Order

The most practical order is not “everything at once,” but progressive hardening.

### Immediate next steps

1. Add session-aware conversation memory
2. Add follow-up suggestions
3. Add code-validation and answer-validation checkpoints
4. Improve retry logic with explicit failure categories

### Next wave

5. Add a planning layer for multi-step questions
6. Introduce confidence scoring and clarification logic
7. Add feedback collection and a simple review dashboard

### Later-stage expansion

8. Add tool orchestration
9. Add multi-agent separation where it delivers measurable value
10. Add autonomous exploration and periodic insight surfacing

## 7. Target-State Architecture

If the roadmap is fully implemented, the system should be documented with both a component architecture view and a control-flow view.

### 7.1 Component Architecture

This diagram shows the major runtime layers and how agents, tools, memory, governance, and observability fit together.

```mermaid
graph TD
    User[User] --> UI[Frontend Experience Layer]
    UI --> API[FastAPI API Layer]

    API --> Session[Session and Conversation Manager]
    API --> Orchestrator[Agent Orchestrator]

    Orchestrator --> Router[Router Agent]
    Orchestrator --> Planner[Planner Agent]
    Orchestrator --> Analyst[Analyst Agent]
    Orchestrator --> Viz[Visualization Agent]
    Orchestrator --> Validator[Validation Agent]
    Orchestrator --> Reporter[Reporting Agent]
    Orchestrator --> Compliance[Compliance Agent]

    Planner --> Tools[Tool Registry]
    Analyst --> Tools
    Viz --> Tools
    Reporter --> Tools

    Tools --> QueryExec[Query Executor]
    Tools --> ChartTool[Chart Generation Tool]
    Tools --> ExportTool[Export and Report Tool]
    Tools --> Retrieval[Retrieval or Search Tool]

    QueryExec --> Data[SBTI Dataset and Future Data Sources]
    ChartTool --> Data
    Retrieval --> Data

    API --> Memory[Conversation Memory Store]
    Orchestrator --> State[Plan and Execution State Store]
    UI --> FeedbackCapture[Feedback Capture]
    FeedbackCapture --> FeedbackStore[Feedback Store]

    Compliance --> HITL[Human Review Queue]
    Validator --> Guardrails[Execution Guardrails]

    API --> Metrics[Metrics]
    API --> Logs[Structured Logs]
    API --> Traces[Distributed Traces]
    FeedbackStore --> Quality[Quality Analytics]

    Orchestrator --> LLM[LLM Services]
    Validator --> LLM
    Compliance --> LLM
    Reporter --> LLM
```

## 8. Suggested Code Organization

When these features are implemented, they should be isolated into dedicated modules rather than folded directly into [backend/main.py](backend/main.py).

```text
backend/
├── agentic/
│   ├── __init__.py
│   ├── conversation_manager.py
│   ├── suggestion_engine.py
│   ├── validator.py
│   ├── planner.py
│   ├── visualization_agent.py
│   ├── tool_registry.py
│   ├── compliance.py
│   ├── escalation.py
│   └── feedback.py
├── observability/
│   ├── metrics.py
│   ├── tracing.py
│   └── logging.py
└── main.py
```

## 9. Success Criteria

This roadmap should improve both product quality and operational control.

### Technical success signals

- lower code-execution failure rate
- fewer unsupported or low-quality answers
- improved handling of complex, multi-part questions
- measurable visibility into cost, latency, retries, and failure causes

### User success signals

- longer and more coherent sessions
- higher satisfaction ratings
- fewer repeated or reformulated questions
- greater trust in explanations and structured outputs

### Business success signals

- lower support burden
- stronger differentiation from basic dataset chat interfaces
- reusable evaluation and feedback assets
- a clearer path toward production governance

## 10. Risks and Constraints

This roadmap is valuable, but it must be implemented carefully.

### Main risks

- higher latency from additional validation layers
- higher token cost from planning, judging, and feedback loops
- more architecture complexity and operational overhead
- risk of over-engineering before core usage patterns are validated

### Recommended discipline

- ship behind feature flags
- measure impact phase by phase
- prefer simple control loops before full multi-agent orchestration
- only add agent roles when they improve reliability or maintainability

## 11. Reference Interaction Model

The diagram below captures the target control flow at a high level. Unlike the component architecture above, this view focuses on validation, clarification, escalation, and response governance.

```mermaid
graph TD
    User[User Input] --> InputValidator[Input Compliance Check]
    InputValidator -- Rejected --> ClarifyInput[Request Clarification]
    ClarifyInput --> InputValidator
    InputValidator -- Escalate --> HITLInput[Human Review]
    InputValidator -- Approved --> Planner[Intent Recognition and Planning]

    Planner --> CodeGen[Code or Tool Selection]
    CodeGen --> CodeValidator[Code Validation]
    CodeValidator -- Rejected --> ClarifyTask[Request Clarification]
    ClarifyTask --> CodeValidator
    CodeValidator -- Escalate --> HITLCode[Human Review]
    CodeValidator -- Approved --> Executor[Execution Layer]

    Executor --> OutputValidator[Output Compliance and Quality Check]
    OutputValidator -- Rejected --> ClarifyOutput[Request Clarification]
    ClarifyOutput --> OutputValidator
    OutputValidator -- Escalate --> HITLOutput[Human Review]
    OutputValidator -- Approved --> Response[User Response]

    Response --> Feedback[User Feedback]

    subgraph Observability
        Metrics[Metrics]
        Logs[Structured Logs]
        Traces[Distributed Traces]
        Quality[Feedback and Quality Analytics]
    end

    Planner --> Traces
    CodeValidator --> Logs
    Executor --> Metrics
    Feedback --> Quality
```

## 12. Summary

This document is a roadmap for a governed agentic analytics system. The central idea is not just to add more LLM calls, but to add structured control loops around planning, execution, validation, observability, and escalation.

The recommended approach is incremental:

- first improve memory, validation, and self-correction
- then introduce planning and confidence-based routing
- then add broader orchestration, monitoring, and learning loops

That sequence keeps the project practical while still moving toward a genuinely agentic design.
