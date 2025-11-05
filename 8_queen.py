import random

DEBUG = True
POPULATION_SIZE = 10
NUM_ITERATIONS = 1000
MUTATION_PCT = 0.05

class BoardPosition:
    def __init__(self):
        self.sequence = []
        self.fitness = 0
        self.survival_rate = 0.0

    def setSequence(self, sequence: list):
        self.sequence = sequence

    def setFitness(self, fitness: int):
        self.fitness = fitness

    def setSurvival(self, rate: float):
        self.survival_rate = rate

    # For debug purpose
    def print_board(self):
        print("               VISUAL CHESS BOARD")
        for row in range(1, 9):
            line = '|'.join('Q' if self.sequence[col] == (9- row) else '_' for col in range(8))
            print(f"                {9 - row} {line}")
        
        print('                0', end=' ')
        for i in range(8):
            print(i + 1, end=' ')
            
def generateChromosome():
    sequence = random.choices(range(1, 8), k=8) # generate 8 random number
    return sequence

def fitness(chromasome: list)->int:
    clashes = 0

    # row clashes
    row_conflict = len(chromasome) - len(set(chromasome))
    clashes += row_conflict

    # Diagonal clashes
    for i in range(len(chromasome)):
        for j in range(i+1, len(chromasome)):
            dx = abs(i - j)
            dy = abs(chromasome[i] - chromasome[j])
            if (dx == dy):
                clashes += 1

    return 28 - clashes

def survival(fitness: int, sum_fit: int):
    survival_rate = float(fitness) / sum_fit
    return survival_rate


def generatePopulation(population_size: int = 10):
    population = [BoardPosition() for i in range(population_size)]

    for i in range(population_size):
        population[i].setSequence(generateChromosome())
        #population[i].setFitness(fitness(population[i].sequence))

    return population

def roulette_selection(population: list[BoardPosition])->BoardPosition:
    total_fit = 0

    # Calculate sum of all fitness in POP 
    for i in range(len(population)):
       total_fit += population[i].fitness
    
    # Calculate the survival_rate of each chromasome
    if total_fit > 0:
        for i in range(len(population)):
            population[i].setSurvival(survival(population[i].fitness, total_fit))
    else:
        equal_rate = 1.0 / len(population) 
        for i in range(len(population)):
            population[i].setSurvival(equal_rate)

    if total_fit == 0:
        return random.sample(population, 2) # to avoid / by 0
    
    n = random.random()
    partial_sum = 0

    for indivitual in population:
        partial_sum += indivitual.survival_rate
        if partial_sum >= n:
            return indivitual
        
    return population[-1] # fallback

def crossover(parent_1: BoardPosition, parent_2: BoardPosition):
    k = random.randint(0, 7) # crossover point
    child1 = BoardPosition()
    child2 = BoardPosition()
    child1_sequence = parent_1.sequence[:k] + parent_2.sequence[k:]
    child2_sequence = parent_2.sequence[:k] + parent_1.sequence[k:]
    child1.setSequence(child1_sequence)
    child2.setSequence(child2_sequence)
    return child1, child2


def mutate(chromasome: BoardPosition, mutationPct: float):
    if random.random() < mutationPct:
        idx = random.randint(0, 7)
        chromasome.sequence[idx] = random.randint(1, 8)
    
def genetic_algorithm(population_size, num_iterations, mutation_pct):
    population = generatePopulation(population_size)

    for iterration in range(num_iterations):
        # evaluate fitness
        for indivitual in population:
            indivitual.setFitness(fitness(indivitual.sequence))

        # check for solution
        best = max(population, key=lambda ind: ind.fitness)
        if best.fitness == 28:
            return best, iterration
        
        # no solution is found
        # generate next generation
        new_population = []
        while (len(new_population) < population_size):
            parent1 = roulette_selection(population)
            parent2 = roulette_selection(population)
            while parent1 == parent2:
                parent2 = roulette_selection(population)
            
            child1, child2 = crossover(parent1, parent2)
            mutate(child1, mutation_pct)
            mutate(child2, mutation_pct)
            new_population.extend([child1, child2])

        population = new_population[:population_size]
    return max(population, key=lambda ind: ind.fitness), iterration





###########################
# TEST
###########################
def test_BoardPosition():
    chromosome = BoardPosition()
    chromosome.setSequence([2, 4, 7, 4, 8, 5, 5, 2])
    chromosome.print_board()

def test_generateChromosome():
    sequence = generateChromosome()
    print(sequence)

def test_fitness():
    sequence = [2, 4, 7, 4, 8, 5, 5, 2]
    fit = fitness(sequence)
    print(f"sequence: {sequence}")
    print(f"fitness: {fit}")

def test_survival():
    sequences = [
        [2, 4, 7, 4, 8, 5, 5, 2],
        [3, 2, 7, 5, 2, 4, 1, 1],
        [2, 4, 4, 1, 5, 1, 2, 4],
        [3, 2, 5, 4, 3, 2, 1, 3],
        [5, 1, 8, 4, 2, 7, 3, 6]
    ]

    population = [BoardPosition() for i in range(len(sequences))]

    for i in range(len(sequences)):
        population[i].setSequence(sequences[i])
        population[i].setFitness(fitness(population[i].sequence))

    # find sum of all fitness
    sum_fit = 0
    for i in range(len(population)):
        sum_fit += population[i].fitness

    # calculate the survival rate
    for i in range(len(population)):
        population[i].setSurvival(survival(population[i].fitness, sum_fit))
        print(f"sequence: {population[i].sequence}")
        print(f"fitness: {population[i].fitness}")
        print(f"survival_rate: {population[i].survival_rate}")

def test_generatePopulation():
    population = []
    population = generatePopulation(POPULATION_SIZE)

    for i in range(POPULATION_SIZE):
        print(f"{i+1}.Sequence: {population[i].sequence}")

def test_rouletteSelection():
    sequences = [
        [2, 4, 7, 4, 8, 5, 5, 2],
        [3, 2, 7, 5, 2, 4, 1, 1],
        [2, 4, 4, 1, 5, 1, 2, 4],
        [3, 2, 5, 4, 3, 2, 1, 3]
    ]

    population = [BoardPosition() for i in range(len(sequences))]

    for i in range(len(sequences)):
        population[i].setSequence(sequences[i])
        population[i].setFitness(fitness(population[i].sequence))

    # find sum of all fitness
    sum_fit = 0
    for i in range(len(population)):
        sum_fit += population[i].fitness

    # calculate the survival rate
    for i in range(len(population)):
        population[i].setSurvival(1.0*population[i].fitness/ sum_fit)

        print(f"sequence: {population[i].sequence}")
        print(f"fitness: {population[i].fitness}")
        print(f"survival_rate: {population[i].survival_rate}")

    parent1 = roulette_selection(population)
    parent2 = roulette_selection(population)
    while (parent1 == parent2):
        parent2= roulette_selection(population)

    print(f'Two parents are: {parent1.sequence} and {parent2.sequence}')

def test_crossover():
    p1 = BoardPosition()
    p2 = BoardPosition()
    p1.setSequence([2, 4, 7, 4, 8, 5, 5, 2])
    p2.setSequence([2, 4, 4, 1, 5, 1, 2, 4] )
    child1 , child2 = crossover(p1, p2)
    print(f"We have 2 parent {p1.sequence} and {p2.sequence}")
    print(f"2 child are: {child1.sequence} and {child2.sequence}")

def test_mutate():
    chromasome = BoardPosition()
    chromasome.setSequence([2, 4, 7, 4, 8, 5, 5, 2])
    mutate(chromasome, MUTATION_PCT)
    print(chromasome.sequence)

###########################
# MAIN FUNCTION
###########################

def main():
    solution, generation = genetic_algorithm(POPULATION_SIZE, NUM_ITERATIONS, MUTATION_PCT)

    if (solution.fitness == 28):
        print(f"[SOLVED] Sequence: {solution.sequence} From Generation: {generation + 1}")
    else:
        print(f"[FAILED] best sequence: {solution.sequence} From Generation: {generation + 1}")
        
    solution.print_board()
    
if __name__ == '__main__':
    #test_BoardPosition()
    #test_generateChromosome()
    #test_fitness()
    #test_generatePopulation()
    #test_survival()
    #test_rouletteSelection()
    #test_crossover()
    #test_mutate()
    main()