from schemas import ExecutionContext

from services.execution_context import (
    format_execution_context,
    truncate_text
)


# Test 1: No execution evidence

print("=" * 60)
print("TEST 1: NO EXECUTION CONTEXT")
print("=" * 60)

print(format_execution_context(None))


# Test 2: Hidden test failure

print("\n" + "=" * 60)
print("TEST 2: HIDDEN TEST FAILURE")
print("=" * 60)

hidden_context = ExecutionContext(
    source="submit",
    status="Wrong Answer",
    status_id=4,
    total_tests=8,
    passed_tests=3,
    executed_tests=4,
    failed_test_id=4,
    failed_test_hidden=True,

    # Deliberately included to test redaction
    failed_test_input="PRIVATE_TEST_INPUT",
    expected_output="PRIVATE_EXPECTED_OUTPUT",
    actual_output="PRIVATE_ACTUAL_OUTPUT",
    stderr="PRIVATE_STDERR",
    compile_output="PRIVATE_COMPILER_OUTPUT",
    message="PRIVATE_MESSAGE"
)

formatted = format_execution_context(hidden_context)

print(formatted)

assert "PRIVATE_" not in formatted

print("\nHidden test protection: PASSED")


# Test 3: Compilation error

print("\n" + "=" * 60)
print("TEST 3: COMPILATION ERROR")
print("=" * 60)

compile_context = ExecutionContext(
    source="run",
    status="Compilation Error",
    status_id=6,
    compile_output=(
        "main.cpp:6:21: error: "
        "expected ';' before 'return'"
    )
)

formatted = format_execution_context(
    compile_context
)

print(formatted)

assert "expected ';'" in formatted

print("\nCompiler diagnostics: PASSED")


# Test 4: Custom execution

print("\n" + "=" * 60)
print("TEST 4: CUSTOM EXECUTION")
print("=" * 60)

run_context = ExecutionContext(
    source="run",
    status="Accepted",
    status_id=3,
    stdin="10 20",
    stdout="30\n",
    time=0.003,
    memory=1508
)

formatted = format_execution_context(
    run_context
)

print(formatted)

assert "not an automated correctness" in formatted
assert "30" in formatted

print("\nCustom execution context: PASSED")


# Test 5: Output truncation

print("\n" + "=" * 60)
print("TEST 5: OUTPUT TRUNCATION")
print("=" * 60)

large_output = "A" * 10000

truncated = truncate_text(large_output)

assert len(truncated) < len(large_output)
assert truncated.endswith("[Output truncated]")

print(f"Original length: {len(large_output)}")
print(f"Truncated length: {len(truncated)}")

print("\nOutput truncation: PASSED")


print("\nALL ASSERTION TESTS PASSED")