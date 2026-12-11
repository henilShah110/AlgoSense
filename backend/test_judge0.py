import asyncio
import json

from services.executor import execute_code


SOURCE_CODE = """
#include <iostream>
using namespace std;

int main() {
    int a, b;
    cin >> a >> b;
    cout << a + b << endl;
    return 0;
}
"""


async def main():

    result = await execute_code(
        code=SOURCE_CODE,
        stdin="10 20",
        expected_output="30\n"
    )

    print(json.dumps(result, indent=4))


if __name__ == "__main__":
    asyncio.run(main())