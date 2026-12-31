
# AlgoSense DSA Knowledge Base

## [1] arrays | Avoiding repeated work

When a program repeatedly examines the same values, investigate whether information from earlier iterations could reduce future computation. Compare the amount of work performed by the outer and inner loops.

## [2] arrays | Trading memory for computation

Additional memory can sometimes reduce the time required to search for information. Consider whether previously processed values could be retained for later queries instead of repeatedly scanning the input.

## [3] arrays | Hash maps and efficient lookup

Hash maps associate keys with values and generally provide average O(1) insertion and lookup. They are useful for frequency counting, membership testing and finding relationships between previously encountered elements.

## [4] arrays | Complement lookup implementation

For a pair-sum problem, the required complement of a value x is target minus x. Check whether that complement has already been encountered before inserting the current element. This prevents accidentally using the same array position twice.

## [5] arrays | Pair-sum correctness and complexity

A single traversal with a hash map can identify whether a valid pair exists. For each element, previously processed elements are represented in the map. A matching complement establishes a valid pair. If a pair exists, it is discovered when its second element is processed. Expected time is O(n), with O(n) auxiliary space.

## [1] search | Reducing the search space

Examine whether the input contains a useful ordering property. Determine whether one observation allows an entire group of candidates to be eliminated without examining them individually.

## [2] search | Ordered input properties

When values are ordered, comparisons provide information about which remaining positions can contain a desired value. Use this property to avoid unnecessary comparisons.

## [3] search | Binary search

Binary search repeatedly halves a search interval in sorted data. Comparing the middle element with the target determines which portion can be discarded. The number of iterations grows logarithmically with input size.

## [4] search | Binary search boundary updates

For ascending sorted data, when the middle value is smaller than the target, move the left boundary beyond the midpoint. When the middle value is larger, move the right boundary before the midpoint. Ensure that every iteration reduces the search interval.

## [1] debugging | Check boundary conditions

Inspect the smallest valid input, the largest valid index and any empty or single-element cases permitted by the problem. Verify that loop boundaries match the valid range of values.

## [2] debugging | Compilation diagnostics

Read the first compiler diagnostic before attempting to fix subsequent errors. Missing punctuation, unmatched delimiters, incorrect types and undeclared identifiers are common causes of compilation failures. Also inspect the line preceding the reported location.

## [3] debugging | Out-of-bounds access

A zero-indexed container with n elements has valid indices from 0 through n minus 1. Access beyond that range is invalid. Checked access methods can throw exceptions, while unchecked access may produce undefined behavior.

## [2] complexity | Estimating computational growth

Determine how the number of operations changes when input size increases. Independent consecutive loops usually contribute additive complexity. Nested loops may contribute multiplicative complexity, depending on their iteration bounds.

## [3] complexity | Common complexity classes

Common growth rates include constant, logarithmic, linear, linearithmic, quadratic and exponential. Complexity analysis should describe the algorithm currently implemented, including relevant library operations and auxiliary data structures.

## [1] graphs | Explore connected structure

Identify which elements are related and how one element can lead to another. Consider how to keep track of explored elements to avoid processing the same part of the structure repeatedly.

## [3] graphs | Breadth-first and depth-first search

Breadth-first search explores vertices in increasing distance from the start using a queue. Depth-first search follows a path before backtracking using recursion or an explicit stack. Both take O(V+E) time with adjacency lists.

## [1] dynamic-programming | Repeated smaller problems

Look for situations in which solving a larger problem requires solving the same smaller problem repeatedly. Identify what information uniquely describes each smaller problem.

## [3] dynamic-programming | States and transitions

Dynamic programming stores the results of reusable subproblems. Define a state, establish base cases and derive transitions that express each state using previously computed states.

## [3] arrays | Sliding windows

A sliding window maintains information about a contiguous segment while moving its boundaries. It can avoid recomputing an entire segment after each position change. Its usefulness depends on whether the maintained state supports efficient updates.

## [3] stacks | Last-in first-out processing

A stack processes the most recently added item first. It is useful when handling nested structures, matching delimiters and maintaining unresolved elements that must be processed in reverse order.
