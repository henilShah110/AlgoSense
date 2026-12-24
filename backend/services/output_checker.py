def normalize_output(output: str | None) -> str:
    """
    Normalize line endings and trailing whitespace.

    Preserve meaningful differences in output.
    """

    if output is None:
        return ""

    output = output.replace("\r\n", "\n")
    output = output.replace("\r", "\n")

    lines = output.split("\n")

    normalized_lines = [
        line.rstrip()
        for line in lines
    ]

    return "\n".join(normalized_lines).rstrip()


def outputs_match(
    actual_output: str | None,
    expected_output: str,
) -> bool:

    return (
        normalize_output(actual_output)
        == normalize_output(expected_output)
    )