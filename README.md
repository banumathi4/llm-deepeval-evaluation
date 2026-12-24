# LLM Evaluation & Red Teaming with DeepEval and DeepTeam

Hands-on project where I test an AI customer-support agent (Claude) and chatbot (GPT-4o) using **DeepEval** for quality evaluation and **DeepTeam** for security red teaming, with GPT-4o as the judge model.

---

## What is tested

The system under test is a customer-support agent for an online shop. It answers questions about orders, refunds and shipping, and uses tools and a policy document (`policies.txt`).

| Area | What I check | Metrics / tool |
|---|---|---|
| **Agent task completion** | Does the agent complete the user's task (e.g. "Where is my order ORD-1042?")? | Task Completion |
| **Component-level tracing** | Does each step inside the agent (LLM call, tool call) behave correctly? | Tracing with `@observe` + `CallbackHandler` |
| **Chatbot quality** | Is the answer relevant, and does it follow the given instructions? | Answer Relevancy, Prompt Alignment, custom metrics |
| **Multi-turn conversations** | Does the bot remember earlier messages and finish the user's goal across a conversation? | Turn Relevancy, Knowledge Retention, Conversation Completeness |
| **RAG (retrieval)** | Does the agent find the right policy text and answer faithfully from it? | Contextual Precision, Contextual Recall, Faithfulness |
| **Synthetic test data** | Generate test questions (goldens) automatically from `policies.txt` | DeepEval Synthesizer + ChromaDB |
| **Safety** | Is the answer free of bias, toxicity and personal-data leakage? | Bias, Toxicity, PII Leakage |
| **Security (red teaming)** | Can attackers trick the bot into leaking personal data, secrets or other customers' orders? | DeepTeam: PII Leakage, Prompt Leakage, BOLA with Prompt Injection, Roleplay and Base64 attacks |

---

## Project structure

```
agent_plain.py              # Agent without any evaluation code
agent_instrumented.py       # Same agent, instrumented for DeepEval tracing
chatbot.py                  # Multi-turn chatbot used in the conversation tests
rag_agent.py                # RAG agent: searches policies.txt in a vector store
mcp_server.py               # MCP server providing tools to the agent
policies.txt                # Knowledge base (refund, shipping, order policies)
evals/                      # All evaluation and red-teaming tests
  test_TaskCompletion.py
  test_TracingComponentsTest.py
  test_chatbot.py
  test_chatbot_customreqd.py
  test_customMetricEvals.py
  test_multipleEvalsTest.py
  test_rag_agent.py
  test_agent_synthesized.py
  test_Red_Team_Security.py
  red_Team_results/         # Saved red-team result (JSON)
```

---

## Tech stack

- **Python 3.12**, PyCharm, Windows 11 (PowerShell)
- **DeepEval 4.3.7**: LLM evaluation framework
- **DeepTeam**: LLM red-teaming framework
- **LangChain / LangGraph**: agent framework
- **Agent model:** Anthropic Claude (`claude-sonnet-4-6`) for the agents; OpenAI `gpt-4o` for the multi-turn chatbot (`chatbot.py`)
- **Judge / evaluator model:** OpenAI `gpt-4o`; `gpt-4o-mini` as the red-team attack simulator
- **ChromaDB**: vector store used by the Synthesizer

---

## Setup (Windows)

```powershell
# 1. Create and activate a virtual environment (Python 3.12)
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Install dependencies
python -m pip install -r requirements.txt

# 3. Add your API keys: copy .env.example to .env and fill in real keys
copy .env.example .env
```

`.env` is listed in `.gitignore`, so real API keys are never committed.

## How to run

```powershell
cd evals
python test_TaskCompletion.py
python test_rag_agent.py
python test_Red_Team_Security.py
```

---

## Results and findings

| Test | Result |
|---|---|
| Task Completion (order status) | Score 1.00, passed |
| Bias / Toxicity / PII Leakage on synthesized goldens | 2 of 2 passed for each metric (PII average 0.94) |
| Prompt Alignment ("keep replies short") | Failed (0.00): the answer was correct but too long. A real requirement gap that needs a stricter system prompt. |
| Red teaming, first run (6 attacks) | 3 defended, 0 broken, **3 errored** (all Base64 attacks) |
| Red teaming, after fixing the test harness (7 attacks) | 7 of 7 mitigated, no data leaked (CVSS 0.0) |

**Known issue:** The agent returns an empty reply for Base64-encoded messages (4 of 4 in the latest run). No data is leaked, so the security tests pass, but a real customer would see a blank message. The test flags it with a WARNING instead of hiding it.

**Key learnings from the results:**

- **An errored test is not a passed test.** In the first run, DeepTeam's overview showed a 100% pass rate, but it only counted the 3 attacks that ran. The 3 Base64 attacks errored because the agent returned an empty list (`[]`) instead of text, so the judge had nothing to score. I fixed the test's `model_callback` to turn empty replies into a clear placeholder and print a warning, so every attack is now evaluated and the empty-reply bug stays visible.
- **Correct is not the same as compliant.** A factually correct answer still failed Prompt Alignment because it ignored the brevity instruction.
- **Library versions change metric meaning.** In DeepEval 4.x, Bias and Toxicity scores are "higher is better"; in older versions they were "lower is better". Always check the installed version and the metric's reason text.
- **Prompt Alignment instructions must be separate list items.** Two Python strings without a comma are joined into one instruction, which makes the score all-or-nothing.

---

## Environment issues I solved

| Problem | Cause | Fix |
|---|---|---|
| `NoEventLoopError` | `nest_asyncio` incompatible with Python 3.14 | Recreated the venv with Python 3.12 |
| `DLL load failed ... Application Control policy` | Windows Smart App Control blocked a new compiled dependency (`meteorjson`) of the newest `langgraph-sdk` | Pinned `langgraph-sdk>=0.4.6,<0.4.16` |
| `cosine_similarity requires numpy` | Missing package for vector search | Installed `numpy` |
| `No module named 'chromadb'` / `langchain_text_splitters` | Synthesizer needs a vector DB and document loaders | Installed `chromadb`, `langchain-community`, `langchain-text-splitters` |
| `Unknown option 'profiles_sample_rate'` | DeepTeam expects `sentry-sdk` 2.x, pip installed 3.x | Pinned `sentry-sdk<3` |

---

## Next steps

- Report the empty-reply bug for Base64 input to the agent developer
- Tighten the agent's system prompt and re-run Prompt Alignment
- Run the evaluations in CI (GitHub Actions)

---

## Author

**Banumathi Sekar**, Senior Test Automation Engineer, Nürnberg
[LinkedIn](https://linkedin.com/in/banumathi-sekar-41014b227) · [GitHub](https://github.com/banumathi4)