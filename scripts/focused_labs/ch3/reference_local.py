import math
import random

SLOTS = "0123456789"


def hill_climbing(problem, start):
    current = start                                            # 1.
    while True:
        best = max(problem.neighbours(current), key=problem.value)   # 2. the best neighbour
        if problem.value(best) <= problem.value(current):     # 3. not better: stop
            return current
        current = best                                         # 4.


def simulated_annealing(problem, start, T=5.0, cooling=0.998, T_min=0.05):
    current = start                                            # 1.
    while T >= T_min:                                          # 2.
        next_state = problem.random_neighbour(current)         # 3.
        delta = problem.value(next_state) - problem.value(current)   # 4.
        if delta > 0 or random.random() < math.exp(delta / T):       # 5.
            current = next_state
        T = T * cooling                                        # 6.
    return current


def select(population, fitness):
    """Roulette wheel: the chance of a timetable is its fitness / the sum of all fitness values."""
    return random.choices(population, weights=fitness, k=1)[0]


def crossover(mother, father):
    cut = random.randint(1, len(mother) - 1)
    return mother[:cut] + father[cut:], father[:cut] + mother[cut:]


def mutate(child, p_mutation):
    if random.random() < p_mutation:
        i = random.randrange(len(child))                       # one random exam
        child = child[:i] + random.choice(SLOTS) + child[i + 1:]   # gets a random slot
    return child


def genetic_algorithm(problem, k=40, generations=60, p_mutation=0.1):
    population = [problem.random_timetable() for _ in range(k)]        # 1.
    history = [population]
    for _ in range(generations):
        fitness = [problem.value(x) for x in population]               # 2.
        children = []
        while len(children) < k:                                       # 6.
            mother, father = select(population, fitness), select(population, fitness)   # 3.
            for child in crossover(mother, father):                    # 4.
                children.append(mutate(child, p_mutation))             # 5.
        population = children[:k]
        history.append(population)
    return history                                                     # 7. the last population holds the best timetables
