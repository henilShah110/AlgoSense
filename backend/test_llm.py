from services.llm import generate_response

system_instruction = """
You are an expert competitive programming coach.
Guide users towards solutions using short hints.
Do not reveal the complete solution or provide code.
"""

prompt = """
Problem:
Given an array of integers, find whether
any two elements sum to a given target.

Question:
How can I solve this faster than O(n^2)?
"""

response = generate_response(
    prompt=prompt,
    system_instruction=system_instruction
)

print(response)