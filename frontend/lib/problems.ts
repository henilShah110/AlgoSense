import type {
    ProblemDetailResponse,
} from "./persistenceTypes";

export interface Problem {
    id: number;
    title: string;
    difficulty: string;
    statement: string;
    examples: string[];
    constraints: string[];
    input_format: string;
    output_format: string;
}

export const TWO_SUM: Problem = {
    id: 1,
    title: "Two Sum",
    difficulty: "Easy",

    statement:
        "Given an array of integers nums and an integer target, determine whether two distinct elements sum to target.",

    examples: [
            `Input: nums = [2,7,11,15]
    target = 9
    Output: true`,

            `Input: nums = [1,2,3]
    target = 10
    Output: false`,
        ],

    constraints: [
        "2 ≤ n ≤ 100,000",
        "-10⁹ ≤ nums[i] ≤ 10⁹",
        "-10⁹ ≤ target ≤ 10⁹",
    ],

    input_format:
    "The first line contains two integers n and target. " +
    "The second line contains n space-separated integers.",

    output_format:
        'Print "true" if a valid pair exists. ' +
        'Otherwise, print "false".',
};

export function adaptProblem(
    response: ProblemDetailResponse
): Problem {

    const numericId = Number(response.id);

    if (
        !Number.isSafeInteger(numericId) ||
        numericId <= 0 ||
        String(numericId) !== response.id
    ) {
        throw new Error(
            `Unsupported problem ID: ${response.id}`
        );
    }

    return {
        id: numericId,

        title: response.title,

        difficulty:
            response.difficulty.charAt(0).toUpperCase()
            + response.difficulty.slice(1),

        statement: response.statement,

        examples: response.examples.map(
            (example) =>
                `Input:\n${example.input_data.trimEnd()}\n\n`
                + `Output:\n${example.expected_output.trimEnd()}`
        ),

        constraints: response.constraints
            .split(/\r?\n/)
            .map((constraint) => constraint.trim())
            .filter(Boolean),

        input_format: response.input_format,

        output_format: response.output_format,
    };
}