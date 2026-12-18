# Take-Home Task 1 — Search and Agent Analysis

**Related syllabus chapters:** 2 (Intelligent Agents) and 3 (Problem Solving and Search Algorithms)  
**Status:** Suggested formative assignment. The instructor sets the due date and any course-mark allocation.

## Scenario

Design a route-finding agent for a small campus map represented as a graph. Nodes are locations; edges are walkable routes with costs. The agent must find a route from a specified start to a goal.

Use a map you create yourself or one supplied by the instructor. Do not collect location data about people. Clearly label invented map data.

## Tasks

### A. Specify the task environment

1. State the problem, users, assumptions, and success criteria.
2. Write PEAS: performance measure, environment, actuators, and sensors.
3. Classify the environment using relevant dimensions: observability, determinism, episodic/sequential, static/dynamic, discrete/continuous, and single-/multi-agent.
4. Define the search problem: initial state, actions, transition model, goal test, and path cost.

### B. Implement and compare search

1. Implement BFS and DFS.
2. Implement A* with a documented heuristic.
3. Test at least three maps, including one with unequal edge costs and one with no route to the goal.
4. Record route, path cost, nodes expanded, and whether a solution was found.
5. Explain the conditions under which BFS is shortest by number of edges and when A* can be optimal.

### C. Evaluate the agent

1. Compare the output to a simple baseline or manually verified route.
2. Identify one limitation in the map, model, heuristic, or performance measure.
3. Propose a safe behavior for missing map data or an unreachable destination.

## Deliverables

- Python source or a completed notebook.
- A diagram or table of the graph and its edge costs.
- PEAS and search-problem formulation.
- Test table with results for all three algorithms.
- A short report (approximately 2–3 pages) with analysis, limitations, and references.

## Suggested marking guide (100 task points)

| Criterion | Points |
|---|---:|
| PEAS and problem formulation | 20 |
| Correct BFS, DFS, and A* implementations | 30 |
| Test coverage and comparison evidence | 20 |
| Heuristic, optimality, and limitation analysis | 20 |
| Reproducibility, code clarity, and source attribution | 10 |

These are task points for feedback; they do not change the official CMP 342 assessment scheme.

## Academic integrity and use of tools

Submit work you can explain. Cite material and code adapted from other sources. If generative or coding-assistant tools are permitted, follow the instructor's disclosure rules and verify all generated code and claims yourself.
