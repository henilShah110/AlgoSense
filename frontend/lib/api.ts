const API_URL =
    process.env.NEXT_PUBLIC_API_URL ||
    "http://127.0.0.1:8000";

interface HintRequest {
    problem_statement: string;
    code: string;
    question: string;
}

interface HintResponse {
    hint: string;
}

export async function getHint(
    request: HintRequest
): Promise<HintResponse> {

    const response = await fetch(`${API_URL}/hint`, {
        method: "POST",

        headers: {
            "Content-Type": "application/json",
        },

        body: JSON.stringify(request),
    });

    if (!response.ok) {
        throw new Error(
            `Failed to generate hint (${response.status})`
        );
    }

    return await response.json();
}