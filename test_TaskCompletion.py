from deepeval.evaluate import evaluate
from deepeval.metrics import TaskCompletionMetric
from deepeval.test_case import LLMTestCase
from agent_instrumented import support_agent

actual_output = support_agent("where is my order ORD-1042?")
testcase = LLMTestCase(
    input = "where is my order ORD-1042?",
    actualOutput=actual_output,
)
result = evaluate(test_cases=[testcase],
           metrics=[TaskCompletionMetric(threshold=0.7,model="gpt-4o",verbose_mode=True)] )

for test in result.test_results:
    for m in test.metrics_data:
        print(f"{test.name} | {m.name} | score={m.score} | passed={m.success}")
        print(f"   reason: {m.reason}")