from services.wandbox_executor import (
    normalize_wandbox_response,
)


def test_success():

    result = normalize_wandbox_response({
        "status": "0",
        "program_output": "30",
        "program_error": "",
        "compiler_error": "",
        "signal": "",
    })

    assert result["status"]["id"] == 3
    assert result["stdout"] == "30"
    assert result["time"] is None
    assert result["memory"] is None

    print("PASS: Successful execution")


def test_compilation_error():

    result = normalize_wandbox_response({
        "status": "1",
        "compiler_error": "error: expected ';'",
        "program_output": "",
        "signal": "",
    })

    assert result["status"]["id"] == 6
    assert "error:" in result["compile_output"]

    print("PASS: Compilation error")


def test_runtime_error():

    result = normalize_wandbox_response({
        "status": "1",
        "program_error": "Runtime failure",
        "signal": "",
    })

    assert result["status"]["id"] == 12
    assert result["stderr"] == "Runtime failure"

    print("PASS: Runtime error")


def test_signal():

    result = normalize_wandbox_response({
        "status": "",
        "signal": "Segmentation fault",
    })

    assert result["status"]["id"] == 12

    print("PASS: Signal handling")


def test_compiler_warning():

    result = normalize_wandbox_response({
        "status": "0",
        "compiler_error": "warning: unused variable",
        "program_output": "42",
    })

    assert result["status"]["id"] == 3
    assert result["stdout"] == "42"

    print("PASS: Compiler warnings")


def test_invalid_response():

    result = normalize_wandbox_response({})

    assert result["status"]["id"] == 13

    print("PASS: Invalid response handling")


if __name__ == "__main__":

    test_success()
    test_compilation_error()
    test_runtime_error()
    test_signal()
    test_compiler_warning()
    test_invalid_response()

    print("\nAll Wandbox adapter tests passed!")