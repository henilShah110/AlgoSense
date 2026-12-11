from schemas import Problem, TestCase


TWO_SUM = Problem(

    id=1,

    title="Two Sum",

    difficulty="Easy",

    statement=(
        "Given an array of integers nums and an integer "
        "target, determine whether two distinct elements "
        "sum to target."
    ),

    input_format=(
        "The first line contains two integers n and target. "
        "The second line contains n space-separated integers."
    ),

    output_format=(
        'Print "true" if a valid pair exists. '
        'Otherwise, print "false".'
    ),

    constraints=[
        "2 <= n <= 100000",
        "-10^9 <= nums[i] <= 10^9",
        "-10^9 <= target <= 10^9",
    ],

    test_cases=[

        TestCase(
            id=1,
            stdin="4 9\n2 7 11 15\n",
            expected_output="true\n",
            is_hidden=False
        ),

        TestCase(
            id=2,
            stdin="3 10\n1 2 3\n",
            expected_output="false\n",
            is_hidden=False
        ),

        TestCase(
            id=3,
            stdin="2 6\n3 3\n",
            expected_output="true\n"
        ),

        TestCase(
            id=4,
            stdin="3 6\n3 1 2\n",
            expected_output="false\n"
        ),

        TestCase(
            id=5,
            stdin="4 -5\n-2 -3 4 8\n",
            expected_output="true\n"
        ),

        TestCase(
            id=6,
            stdin="3 0\n-1 0 1\n",
            expected_output="true\n"
        ),

        TestCase(
            id=7,
            stdin="2 0\n0 0\n",
            expected_output="true\n"
        ),

        TestCase(
            id=8,
            stdin="3 1000000000\n-1000000000 0 1000000000\n",
            expected_output="true\n"
        ),

    ]
)


PROBLEMS: dict[int, Problem] = {
    TWO_SUM.id: TWO_SUM,
}


def get_problem(problem_id: int) -> Problem | None:

    return PROBLEMS.get(problem_id)