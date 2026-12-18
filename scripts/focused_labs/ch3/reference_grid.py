from collections import deque
import heapq


def path_to(parent, state):
    """Follow the parent dictionary from state back to the start, then turn the list round."""
    path = []
    while state is not None:
        path.append(state)
        state = parent[state]
    return path[::-1]


def breadth_first_search(problem):
    frontier = deque([problem.start])            # 1. a queue with the start
    parent = {problem.start: None}               #    reached states, and where we came from
    while frontier:                              # 2. empty queue: failure
        state = frontier.popleft()               # 3. the oldest state
        if problem.is_goal(state):               # 4. goal test when it leaves the queue
            return path_to(parent, state)
        for child in problem.neighbours(state):  # 5. expand
            if child not in parent:
                parent[child] = state
                frontier.append(child)           #    at the back
    return None


def depth_first_search(problem):
    frontier = [problem.start]                   # 1. a stack with the start
    parent = {problem.start: None}
    while frontier:                              # 2. empty stack: failure
        state = frontier.pop()                   # 3. the newest state
        if problem.is_goal(state):               # 4.
            return path_to(parent, state)
        for child in reversed(problem.neighbours(state)):   # 5. last pushed = first neighbour, on top
            if child not in parent:
                parent[child] = state
                frontier.append(child)
    return None


def depth_limited_search(problem, state, limit, path):
    if problem.is_goal(state):
        return path
    if limit == 0:
        return "cutoff"
    cutoff = False
    for child in problem.neighbours(state):
        if child in path:                        # no circles on the way we are on
            continue
        result = depth_limited_search(problem, child, limit - 1, path + [child])
        if result == "cutoff":
            cutoff = True
        elif result is not None:
            return result
    return "cutoff" if cutoff else None


def iterative_deepening_search(problem, max_limit=100):
    for limit in range(max_limit + 1):
        result = depth_limited_search(problem, problem.start, limit, [problem.start])
        if result != "cutoff":
            return result
    return None


def greedy_best_first_search(problem):
    start = problem.start
    frontier = [(problem.h(start), start)]       # 1. priority queue ordered by h
    parent = {start: None}                       #    in the queue or explored
    explored = set()
    while frontier:                              # 2.
        _, state = heapq.heappop(frontier)       # 3. smallest h
        if problem.is_goal(state):               # 4.
            return path_to(parent, state)
        explored.add(state)                      # 5.
        for child in problem.neighbours(state):
            if child not in parent:
                parent[child] = state
                heapq.heappush(frontier, (problem.h(child), child))
    return None


def a_star_search(problem):
    start = problem.start
    g = {start: 0}                               # cheapest known cost to each state
    parent = {start: None}
    frontier = [(problem.h(start), start)]       # 1. priority queue ordered by f = g + h
    explored = set()
    while frontier:                              # 2.
        _, state = heapq.heappop(frontier)       # 3. smallest f
        if state in explored:                    #    an old, more expensive entry: skip it
            continue
        if problem.is_goal(state):               # 4.
            return path_to(parent, state)
        explored.add(state)                      # 5.
        for child in problem.neighbours(state):
            new_g = g[state] + problem.cost(state, child)
            if child not in g or new_g < g[child]:
                g[child] = new_g
                parent[child] = state
                heapq.heappush(frontier, (new_g + problem.h(child), child))
    return None


# ---- wrong or other versions, so that the checks can say what a student did
def _dfs_unreversed(problem):
    frontier, parent = [problem.start], {problem.start: None}
    while frontier:
        state = frontier.pop()
        if problem.is_goal(state):
            return path_to(parent, state)
        for child in problem.neighbours(state):
            if child not in parent:
                parent[child] = state
                frontier.append(child)
    return None


def _dfs_mark_when_popped(problem):
    frontier, parent, done = [problem.start], {problem.start: None}, set()
    while frontier:
        state = frontier.pop()
        if state in done:
            continue
        done.add(state)
        if problem.is_goal(state):
            return path_to(parent, state)
        for child in reversed(problem.neighbours(state)):
            if child not in done:
                parent[child] = state
                frontier.append(child)
    return None
