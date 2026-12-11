from schemas import ExecutionContext


MAX_FIELD_LENGTH = 1500


def truncate_text(
    value: str | None,
    limit: int = MAX_FIELD_LENGTH
) -> str:

    if value is None:
        return "(Unavailable)"

    if not value:
        return "(Empty)"

    if len(value) <= limit:
        return value

    return (
        value[:limit]
        + "\n[Output truncated]"
    )


def format_execution_context(
    context: ExecutionContext | None
) -> str:

    if context is None:

        return (
            "No execution results are available. "
            "The user's code has not been evaluated "
            "or no matching result was provided."
        )

    lines = [
        f"Execution source: {context.source}",
        f"Execution status: {context.status}",
    ]

    if context.status_id is not None:

        lines.append(
            f"Status ID: {context.status_id}"
        )

    # Performance statistics

    if context.time is not None:

        lines.append(
            f"Reported runtime: {context.time} seconds"
        )

    if context.memory is not None:

        lines.append(
            f"Reported memory: {context.memory} KB"
        )

    # Custom execution context

    if context.source == "run":

        lines.append(
            "This was a custom execution, not an "
            "automated correctness evaluation."
        )

        lines.append(
            f"Custom input:\n"
            f"{truncate_text(context.stdin)}"
        )

        lines.append(
            f"Standard output:\n"
            f"{truncate_text(context.stdout)}"
        )

    # Submission context

    elif context.source == "submit":

        if context.total_tests is not None:

            lines.append(
                f"Total test cases: {context.total_tests}"
            )

        if context.passed_tests is not None:

            lines.append(
                f"Passed test cases: {context.passed_tests}"
            )

        if context.executed_tests is not None:

            lines.append(
                f"Executed test cases: {context.executed_tests}"
            )

        if context.failed_test_id is not None:

            lines.append(
                f"First failed test: "
                f"{context.failed_test_id}"
            )

            if context.failed_test_hidden:

                lines.append(
                    "The failed test is hidden. "
                    "Its input, expected output and "
                    "actual output are unavailable."
                )

            else:

                lines.append(
                    f"Failed test input:\n"
                    f"{truncate_text(context.failed_test_input)}"
                )

                lines.append(
                    f"Expected output:\n"
                    f"{truncate_text(context.expected_output)}"
                )

                lines.append(
                    f"Actual output:\n"
                    f"{truncate_text(context.actual_output)}"
                )

    # Diagnostics
    # Never include diagnostics from hidden tests.

    if not (
        context.source == "submit"
        and context.failed_test_hidden
    ):

        diagnostics = [
            ("Compiler diagnostics", context.compile_output),
            ("Standard error", context.stderr),
            ("Execution message", context.message),
        ]

        for label, value in diagnostics:

            if value:

                lines.append(
                    f"{label}:\n{truncate_text(value)}"
                )

    return "\n\n".join(lines)