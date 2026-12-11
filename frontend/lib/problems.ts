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