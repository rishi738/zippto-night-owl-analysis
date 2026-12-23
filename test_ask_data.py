from ask_data import DATA_SOURCES, load_dataset


passed = 0
failed = 0

for dataset_name in DATA_SOURCES:

    try:

        df = load_dataset(dataset_name)

        assert not df.empty

        print(
            f"PASS | {dataset_name:<25} "
            f"| Rows: {len(df):>4} "
            f"| Columns: {len(df.columns)}"
        )

        passed += 1

    except Exception as error:

        print(f"FAIL | {dataset_name} | {error}")

        failed += 1


print("\n" + "=" * 55)

print("Total datasets:", len(DATA_SOURCES))
print("Passed:", passed)
print("Failed:", failed)

assert failed == 0, "Dataset validation failed"

print("All data loading checks passed.")
from ask_data import interpret_question


test_questions = [
    "Which city has the worst night profitability?",
    "What is the night margin in Bangalore?",
    "How many night orders were placed?",
    "Which city has the highest net GMV?",
    "Did free delivery increase demand?",
    "What is the repeat customer rate?",
    "Compare day and night refund rates",
    "How many orders are needed to break even?",
    "What is the projected four-week loss?",
    "Does free delivery improve daytime profitability?",
    "How many duplicates were removed?",
    "Did the novelty effect decline?",
    "Should Zippto continue Night Owl?",
    "What is the weather?"
]


print("\nQUESTION INTERPRETATION TESTS")
print("=" * 65)

for question in test_questions:

    result = interpret_question(question)

    print("\nQuestion:", question)
    print("Intent:", result["intent"])
    print("City:", result["city"])
    print("Hour band:", result["hour_band"])
    print("Ranking:", result["ranking"])

from ask_data import (
    answer_demand,
    answer_profitability
)


answer_tests = [
    (
        "How many delivered orders were placed?",
        answer_demand
    ),
    (
        "How many night orders were placed?",
        answer_demand
    ),
    (
        "How many night orders were placed in Hyderabad?",
        answer_demand
    ),
    (
        "What percentage of orders were night orders?",
        answer_demand
    ),
    (
        "Which city has the highest night order volume?",
        answer_demand
    ),
    (
        "Which city has the worst night profitability?",
        answer_profitability
    ),
    (
        "What is the night margin in Bangalore?",
        answer_profitability
    ),
    (
        "What is the overall night contribution margin?",
        answer_profitability
    ),
    (
        "What is the daytime contribution margin?",
        answer_profitability
    )
]


print("\nANSWER GENERATION TESTS")
print("=" * 65)

for question, function in answer_tests:

    parsed = interpret_question(question)

    result = function(parsed)

    print("\nQuestion:", question)
    print("Answer:", result["answer"])
    print("Source:", result["source"])
    print("Status:", result["status"])

    assert result["status"] == "success"

print("\nAll initial answer generation tests passed.")

from ask_data import (
    answer_revenue,
    answer_aov,
    answer_delivery,
    answer_refund
)


additional_tests = [
    (
        "Which city has the highest net GMV?",
        answer_revenue,
        "32,123,771.74"
    ),
    (
        "What is the night gross GMV?",
        answer_revenue,
        "13,940,154.26"
    ),
    (
        "What is the night net GMV?",
        answer_revenue,
        "13,561,155.98"
    ),
    (
        "Compare day and night AOV",
        answer_aov,
        "475.08"
    ),
    (
        "What is the night AOV in Bengaluru?",
        answer_aov,
        "477.32"
    ),
    (
        "Compare day and night on-time delivery",
        answer_delivery,
        "80.31%"
    ),
    (
        "What is the daytime on-time rate?",
        answer_delivery,
        "66.58%"
    ),
    (
        "Compare day and night refund rates",
        answer_refund,
        "2.72%"
    ),
    (
        "What is the daytime refund rate?",
        answer_refund,
        "1.81%"
    )
]


print("\nADDITIONAL ANSWER GENERATION TESTS")
print("=" * 65)

for question, function, expected in additional_tests:

    parsed = interpret_question(question)

    result = function(parsed)

    print("\nQuestion:", question)
    print("Answer:", result["answer"])
    print("Source:", result["source"])

    assert result["status"] == "success"

    assert expected in result["answer"], (
        f"Expected {expected} in answer"
    )

    print("Validation: PASS")


print("\nAll additional answer generation tests passed.")

# =====================================================
# ADVANCED ANSWER GENERATION TESTS
# =====================================================

from ask_data import (
    answer_retention,
    answer_data_quality,
    answer_break_even,
    answer_experiment
)


advanced_tests = [
    (
        "What is the night repeat customer rate?",
        answer_retention,
        "85.72%"
    ),
    (
        "How many duplicates were removed?",
        answer_data_quality,
        "3,702"
    ),
    (
        "How many UTC timestamps were present?",
        answer_data_quality,
        "102,224"
    ),
    (
        "How many night orders are needed to break even?",
        answer_break_even,
        "42,308"
    ),
    (
        "How many orders does Bengaluru need to break even?",
        answer_break_even,
        "10,431"
    ),
    (
        "How many orders does Hyderabad need to break even?",
        answer_break_even,
        "10,376"
    ),
    (
        "Did free delivery increase demand?",
        answer_experiment,
        "14.85%"
    ),
    (
        "Did free delivery improve profitability?",
        answer_experiment,
        "-30.96%"
    )
]


print("\nADVANCED ANSWER GENERATION TESTS")
print("=" * 65)

for question, function, expected in advanced_tests:

    parsed = interpret_question(question)

    result = function(parsed)

    print("\nQuestion:", question)
    print("Answer:", result["answer"])
    print("Source:", result["source"])

    assert result["status"] == "success"

    assert expected in result["answer"], (
        f"Expected {expected} in answer"
    )

    print("Validation: PASS")


print("\nAll advanced answer generation tests passed.")

# =====================================================
# NOVELTY, SPILLOVER, FORECAST AND STRATEGY TESTS
# =====================================================

from ask_data import (
    answer_novelty,
    answer_spillover,
    answer_forecast,
    answer_strategy
)


final_function_tests = [
    (
        "Did the novelty effect decline?",
        answer_novelty,
        "36.57%"
    ),
    (
        "What was the free delivery lift in week 8?",
        answer_novelty,
        "-0.03%"
    ),
    (
        "Does nighttime adoption affect daytime ordering?",
        answer_spillover,
        "-0.43%"
    ),
    (
        "Does free delivery improve daytime profitability?",
        answer_spillover,
        "remained"
    ),
    (
        "What is the four-week demand forecast?",
        answer_forecast,
        "14,152"
    ),
    (
        "What is the projected four-week loss?",
        answer_forecast,
        "-341,061.37"
    ),
    (
        "What is the projected weekly night demand?",
        answer_forecast,
        "3,538"
    ),
    (
        "Should Zippto continue Night Owl?",
        answer_strategy,
        "selectively continue"
    ),
    (
        "What is the business recommendation?",
        answer_strategy,
        "Bengaluru"
    )
]


print("\nFINAL ANSWER GENERATION TESTS")
print("=" * 65)

for question, function, expected in final_function_tests:

    parsed = interpret_question(question)

    result = function(parsed)

    print("\nQuestion:", question)
    print("Answer:", result["answer"])
    print("Source:", result["source"])

    assert result["status"] == "success"

    assert expected in result["answer"], (
        f"Expected {expected} in answer"
    )

    print("Validation: PASS")


print("\nAll final answer generation tests passed.")

# =====================================================
# END-TO-END AUTOMATIC ROUTING TESTS
# =====================================================

from ask_data import ask_question


routing_tests = [
    (
        "How many delivered orders were placed?",
        "demand", "316,981"
    ),
    (
        "How many night orders were placed?",
        "demand", "29,343"
    ),
    (
        "What percentage of orders were night orders?",
        "demand", "16.89%"
    ),
    (
        "How many night orders were placed in Hyderabad?",
        "demand", "5,061"
    ),
    (
        "Which city has the worst night profitability?",
        "profitability", "-52.14"
    ),
    (
        "What is the night margin in Bangalore?",
        "profitability", "-1.77"
    ),
    (
        "Which city has the highest net GMV?",
        "revenue", "32,123,771.74"
    ),
    (
        "What is the night gross GMV?",
        "revenue", "13,940,154.26"
    ),
    (
        "Compare day and night AOV",
        "aov", "475.08"
    ),
    (
        "Compare day and night on-time delivery",
        "delivery", "80.31%"
    ),
    (
        "Compare day and night refund rates",
        "refund", "2.72%"
    ),
    (
        "What is the night repeat customer rate?",
        "retention", "85.72%"
    ),
    (
        "How many duplicates were removed?",
        "data_quality", "3,702"
    ),
    (
        "How many UTC timestamps were present?",
        "data_quality", "102,224"
    ),
    (
        "How many night orders are needed to break even?",
        "break_even", "42,308"
    ),
    (
        "How many orders does Bengaluru need to break even?",
        "break_even", "10,431"
    ),
    (
        "Did free delivery increase demand?",
        "experiment", "14.85%"
    ),
    (
        "Did free delivery improve profitability?",
        "experiment", "-30.96%"
    ),
    (
        "Did the novelty effect decline?",
        "novelty", "36.57%"
    ),
    (
        "What was the free delivery lift in week 8?",
        "novelty", "-0.03%"
    ),
    (
        "Does nighttime adoption affect daytime ordering?",
        "spillover", "-0.43%"
    ),
    (
        "Does free delivery improve daytime profitability?",
        "spillover", "remained"
    ),
    (
        "What is the projected four-week loss?",
        "forecast", "-341,061.37"
    ),
    (
        "What is the projected weekly night demand?",
        "forecast", "3,538"
    ),
    (
        "Should Zippto continue Night Owl?",
        "strategy", "selectively continue"
    ),
    (
        "Should Zippto continue Night Owl despite losses?",
        "strategy", "selectively continue"
    )
]


print("\nEND-TO-END ROUTING TESTS")
print("=" * 65)

routing_passed = 0

for question, expected_intent, expected_value in routing_tests:

    result = ask_question(question)

    print("\nQuestion:", question)
    print("Intent:", result.get("intent"))
    print("Answer:", result["answer"])

    assert result["status"] == "success", result

    assert result["intent"] == expected_intent, (
        f"Expected intent: {expected_intent}, "
        f"Received: {result.get('intent')}"
    )

    assert expected_value in result["answer"], (
        f"Expected value: {expected_value}"
    )

    assert result["source"] is not None

    assert result["calculation"] is not None

    assert result["table"] is not None

    routing_passed += 1

    print("Validation: PASS")


# =====================================================
# UNSUPPORTED QUESTION TESTS
# =====================================================

unsupported_questions = [
    "",
    "   ",
    "What is the weather?",
    "Who is the prime minister?",
    "Tell me a joke",
    "Compare Mumbai and Hyderabad profitability",
    "What is the night repeat rate in Mumbai?",
    "What is the on-time rate in Hyderabad?",
    "How many orders were placed yesterday?",
    "What is the pre-launch night demand?",
    "What is the daytime demand forecast?"
]


print("\nUNSUPPORTED QUESTION TESTS")
print("=" * 65)

unsupported_passed = 0

for question in unsupported_questions:

    result = ask_question(question)

    print("\nQuestion:", repr(question))
    print("Status:", result["status"])
    print("Answer:", result["answer"])

    assert result["status"] == "unsupported"

    unsupported_passed += 1

    print("Validation: PASS")


print("\n" + "=" * 65)
print("FINAL QUESTION ENGINE VALIDATION")
print("=" * 65)

print("Supported routing tests:", routing_passed)
print("Unsupported query tests:", unsupported_passed)

print(
    "Total end-to-end tests:",
    routing_passed + unsupported_passed
)

print("\nAll end-to-end question engine tests passed.")