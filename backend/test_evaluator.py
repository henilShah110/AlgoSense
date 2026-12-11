import asyncio
from time import perf_counter

from problems import get_problem
from services.evaluator import evaluate_submission


SOURCE_CODE = r"""
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, target;
    cin >> n >> target;
    unordered_set<int> seen;
    for (int i = 0; i < n; i++) {
        int x;
        cin >> x;
        if (seen.count(target - x)) {
            cout << "true\n";
            return 0;
        }
        seen.insert(x);
    }
    cout << "false\n";
    return 0;
}
"""


async def main():

    problem = get_problem(1)

    if problem is None:
        print("Problem not found.")
        return

    start = perf_counter()

    result = await evaluate_submission(
        code=SOURCE_CODE,
        problem=problem
    )

    elapsed = perf_counter() - start

    print(result.model_dump_json(indent=4))

    print(f"\nEvaluation took {elapsed:.2f} seconds")


if __name__ == "__main__":
    asyncio.run(main())