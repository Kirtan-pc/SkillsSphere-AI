# Data Structures & Algorithms Technical Documentation & Interview Knowledge Base

Source: CLRS "Introduction to Algorithms", LeetCode Official Guides, Curated Technical Notes
Topic: DSA
Difficulty: Beginner to Advanced

---

## 1. Arrays

An array is a contiguous block of memory storing elements of the same type, accessed by a zero-based index.

### Time Complexity
| Operation | Time Complexity |
|-----------|-----------------|
| Access by index | O(1) |
| Search (unsorted) | O(n) |
| Search (sorted, binary) | O(log n) |
| Insert at end | O(1) amortized |
| Insert at middle | O(n) |
| Delete at middle | O(n) |

### Key Techniques
- **Two Pointers**: Use two indices (usually left and right) moving towards each other. Useful for sorted arrays, palindrome checks, pair sum problems.
- **Sliding Window**: Maintain a window (subarray) that slides over the array. Useful for max/min subarray, longest substring problems.
- **Prefix Sum**: Pre-compute cumulative sums for O(1) range sum queries.
- **Kadane's Algorithm**: Find maximum subarray sum in O(n). `maxSum = max(num, maxSum + num)`.

---

## 2. Linked Lists

A linked list is a linear data structure where each element (node) stores data and a reference (pointer) to the next node.

### Types
- **Singly Linked**: Each node has `data` and `next`.
- **Doubly Linked**: Each node has `data`, `next`, and `prev`.
- **Circular**: Tail points back to the head.

### Time Complexity
| Operation | Time Complexity |
|-----------|-----------------|
| Access by index | O(n) |
| Insert at head | O(1) |
| Insert at tail (with tail pointer) | O(1) |
| Delete by value | O(n) |

### Classic Problems
- **Cycle detection**: Floyd's Tortoise & Hare (slow/fast pointers). `slow = slow.next; fast = fast.next.next`. If they meet, a cycle exists.
- **Reverse a linked list**: Iterative with 3 pointers (`prev`, `curr`, `next`).
- **Find middle**: Slow/fast pointers. When fast reaches end, slow is at middle.
- **Merge two sorted lists**: Use a dummy head node to simplify.

---

## 3. Stacks and Queues

### Stack
LIFO (Last In, First Out). Operations: `push(x)`, `pop()`, `peek()/top()`. Use cases: function call stack, undo/redo, expression evaluation, DFS.

### Queue
FIFO (First In, First Out). Operations: `enqueue(x)`, `dequeue()`, `front()`. Use cases: BFS, task scheduling, print queues.

### Monotonic Stack
A stack that maintains elements in monotonically increasing or decreasing order. Used to solve "next greater element", "largest rectangle in histogram", and similar problems in O(n).

---

## 4. Trees

### Binary Tree
Each node has at most 2 children (left and right).

### Binary Search Tree (BST)
A binary tree where `left.value < node.value < right.value`. Supports O(log n) average search, insert, delete. Degrades to O(n) in the worst case (unbalanced).

### Tree Traversals
```
    1
   / \
  2   3
 / \
4   5
```

- **Inorder (Left, Root, Right)**: 4, 2, 5, 1, 3. (Gives sorted order for BST)
- **Preorder (Root, Left, Right)**: 1, 2, 4, 5, 3. (Copy a tree)
- **Postorder (Left, Right, Root)**: 4, 5, 2, 3, 1. (Delete a tree)
- **Level Order (BFS)**: 1, 2, 3, 4, 5.

### Self-Balancing BSTs
- **AVL Tree**: Strictly balanced. Balance factor (height difference of subtrees) must be -1, 0, or 1. Faster lookups.
- **Red-Black Tree**: Loosely balanced. Used by most language standard libraries (Java TreeMap, C++ std::map). Faster insertions/deletions.

### Heap (Priority Queue)
A complete binary tree satisfying the heap property.
- **Max-Heap**: Parent ≥ children. `peek()` returns the maximum.
- **Min-Heap**: Parent ≤ children. `peek()` returns the minimum.
- `insert()` and `extractMax/Min()` are O(log n).
- Use cases: Priority Queue, Heap Sort, finding top-k elements, Dijkstra's algorithm.

---

## 5. Graphs

A graph G = (V, E) consists of vertices (nodes) V and edges E.

### Types
- **Directed (Digraph)**: Edges have a direction (one-way).
- **Undirected**: Edges are bidirectional.
- **Weighted**: Edges have associated costs.
- **Cyclic / Acyclic** (DAG: Directed Acyclic Graph).

### Representation
- **Adjacency Matrix**: 2D array `matrix[i][j] = 1` if edge exists. O(V²) space. O(1) edge lookup.
- **Adjacency List**: Array of lists. `list[i]` contains all neighbors of node `i`. O(V+E) space. More efficient for sparse graphs.

### Graph Traversal
**BFS (Breadth-First Search)**:
Uses a Queue. Explores all neighbors at current depth before moving deeper. Finds the **shortest path** in unweighted graphs.
Time: O(V+E)

**DFS (Depth-First Search)**:
Uses a Stack (or recursion). Explores as far as possible along each branch before backtracking.
Time: O(V+E). Used for: cycle detection, topological sort, connected components.

### Topological Sort
A linear ordering of vertices in a DAG such that for every directed edge u→v, u comes before v. Used for: build systems, task scheduling, course prerequisites.
- **Kahn's Algorithm** (BFS-based): Use in-degree. Add all nodes with in-degree 0 to queue. Process, reduce neighbors' in-degrees.

### Shortest Path Algorithms
- **Dijkstra's Algorithm**: Greedy. Single-source shortest path in graphs with **non-negative** weights. O((V+E) log V) with a priority queue.
- **Bellman-Ford**: Dynamic programming. Single-source shortest path. Handles **negative weights**. Detects negative cycles. O(VE).
- **Floyd-Warshall**: Dynamic programming. All-pairs shortest path. O(V³).

---

## 6. Hash Tables

A hash table stores key-value pairs and uses a hash function to map keys to bucket indices for near O(1) average time operations.

### Collision Resolution
- **Chaining**: Each bucket is a linked list. Multiple entries with the same hash are stored in the list.
- **Open Addressing**: On collision, probe for the next empty slot (linear probing, quadratic probing, double hashing).

### Time Complexity
| Operation | Average | Worst Case |
|-----------|---------|------------|
| Insert | O(1) | O(n) |
| Delete | O(1) | O(n) |
| Search | O(1) | O(n) |

Worst case occurs when many keys hash to the same bucket. A good hash function minimizes this.

---

## 7. Sorting Algorithms

| Algorithm | Best | Average | Worst | Space | Stable |
|-----------|------|---------|-------|-------|--------|
| Bubble Sort | O(n) | O(n²) | O(n²) | O(1) | Yes |
| Selection Sort | O(n²) | O(n²) | O(n²) | O(1) | No |
| Insertion Sort | O(n) | O(n²) | O(n²) | O(1) | Yes |
| Merge Sort | O(n log n) | O(n log n) | O(n log n) | O(n) | Yes |
| Quick Sort | O(n log n) | O(n log n) | O(n²) | O(log n) | No |
| Heap Sort | O(n log n) | O(n log n) | O(n log n) | O(1) | No |
| Counting Sort | O(n+k) | O(n+k) | O(n+k) | O(k) | Yes |

**Merge Sort**: Divide and conquer. Splits array in half, sorts recursively, merges sorted halves. Guaranteed O(n log n). Used for linked lists and external sorting.

**Quick Sort**: Divide and conquer. Picks a pivot, partitions around it, recurses. O(n²) worst case (sorted array with bad pivot), but O(n log n) average. In-place. Faster than Merge Sort in practice.

---

## 8. Dynamic Programming

Dynamic Programming (DP) solves problems by breaking them into overlapping subproblems and storing the results (memoization/tabulation) to avoid redundant computation.

### When to Use DP
- The problem has **optimal substructure**: optimal solution is built from optimal solutions to subproblems.
- The problem has **overlapping subproblems**: subproblems are solved multiple times.

### Approaches
- **Top-down (Memoization)**: Recursive approach + cache results in a hash map or array.
- **Bottom-up (Tabulation)**: Iterative approach building from base cases upward.

### Classic DP Problems
- **0/1 Knapsack**: For each item, choose to include or exclude. `dp[i][w] = max(dp[i-1][w], dp[i-1][w-weight[i]] + value[i])`.
- **Fibonacci**: `dp[n] = dp[n-1] + dp[n-2]`. Base cases: dp[0]=0, dp[1]=1.
- **Longest Common Subsequence (LCS)**: `dp[i][j] = dp[i-1][j-1] + 1` if chars match, else `max(dp[i-1][j], dp[i][j-1])`.
- **Coin Change**: Minimum number of coins. `dp[amount] = min(dp[amount], dp[amount - coin] + 1)`.
- **Longest Increasing Subsequence (LIS)**: `dp[i] = max(dp[j]+1)` for all `j < i` where `arr[j] < arr[i]`.

---

## 9. Big O Notation

Big O notation describes the upper bound on an algorithm's time or space complexity as input grows.

| Complexity | Name | Example |
|------------|------|---------|
| O(1) | Constant | Array index access |
| O(log n) | Logarithmic | Binary search |
| O(n) | Linear | Single loop |
| O(n log n) | Linearithmic | Merge Sort, Heap Sort |
| O(n²) | Quadratic | Nested loops |
| O(2ⁿ) | Exponential | Recursive Fibonacci (no memo) |
| O(n!) | Factorial | Generating all permutations |

### Space Complexity
Space complexity measures extra memory used. A recursive call adds to the call stack — O(n) space for n recursive calls.

---

## 10. Common Interview Questions

**Q: What is the difference between a Stack and a Queue?**
A: A Stack is LIFO (Last In, First Out) — the last element added is the first removed (push/pop). A Queue is FIFO (First In, First Out) — the first element added is the first removed (enqueue/dequeue). Stacks are used in DFS and call stacks. Queues are used in BFS and task scheduling.

**Q: When would you use DFS vs BFS?**
A: BFS explores layer by layer and finds the shortest path in unweighted graphs. Use BFS for shortest path, level-order traversal, and nearest neighbor problems. DFS goes deep first and is better for maze solving, cycle detection, topological sort, and when the solution is deep in the tree.

**Q: What is the time complexity of Quick Sort and why can it be O(n²)?**
A: Quick Sort is O(n log n) on average but O(n²) in the worst case. The worst case occurs when the pivot is always the smallest or largest element (e.g., on an already-sorted array with a naive first/last-element pivot), creating highly unbalanced partitions. Using a random pivot or the median-of-three strategy mitigates this.

**Q: What is Dynamic Programming and how is it different from divide and conquer?**
A: Both break problems into subproblems. The difference is that DP subproblems **overlap** — they are shared and solved multiple times. DP stores (memoizes) results to avoid recomputation. Divide and conquer subproblems are **independent** — they don't share state (e.g., Merge Sort splits into completely separate halves).

**Q: Explain Floyd's cycle detection algorithm.**
A: Use two pointers, `slow` and `fast`. `slow` moves one step at a time, `fast` moves two. If there is a cycle, they will eventually meet inside the cycle. If `fast` reaches null, there is no cycle. This works in O(n) time and O(1) space, unlike storing visited nodes in a hash set (O(n) space).
