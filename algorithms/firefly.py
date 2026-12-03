import math
import random as rd

class Firefly_alg:
    def __init__(self):
        self.list_of_cities = []
        self.distances = {}
        # parametry do ustawienia przez GUI
        self.firefly_count = 40
        self.iterations = 100
        self.number_of_moves = 10
        self.light_absorption = 0.1
        self.beta_0 = 1.0

    def dystans_miasta(self, cities):
        """kalkulacja dystansu pomiędzy miastami i wnisienie do słownika"""
        self.list_of_cities = cities
        self.distances = {}

        for i in range(len(cities)):
            for j in range(len(cities)):
                if i != j:
                    x1 = cities[i][0]
                    x2 = cities[j][0]
                    y1 = cities[i][1]
                    y2 = cities[j][1]

                    base_dist = math.sqrt((x1 - x2)**2 + (y1-y2)**2)
                    self.distances[(i,j)] = base_dist

    def total_dystans(self, route):
        """kalkulacja całej śzieżki"""
        total = 0
        for i in range(len(route) - 1):
            total += self.distances[(route[i], route[i+1])]

        total += self.distances[(route[-1], route[0])]
        return total

    def koszt(self, route):
        """kalkulacja efektywności trasy według kosztu
        koszt = cała trasa/cały priorytet"""
        total_dist = self.total_dystans(route)
        total_priority = sum(self.list_of_cities[i][2] for i in route)

        return total_dist / total_priority if total_priority != 0 else total_dist

    def populacja(self):
        """lista potencyjnych routes"""
        population = []

        for i in range(self.firefly_count):
            route = rd.sample(range(len(self.list_of_cities)), len(self.list_of_cities))
            population.append(route)

        return population

    def distance_r(self, cur_firefly, next_firefly):
        def get_edges(permutation):
            edges = set()
            for i in range(len(permutation) - 1):
                edges.add((permutation[i],permutation[i+1]))
            edges.add((permutation[-1], permutation[0]))
            return edges


        current = get_edges(cur_firefly)
        next_edges = get_edges(next_firefly)
        common_edges = len(current.intersection(next_edges))
        A = len(current) - common_edges
        dist_r = (A / len(self.list_of_cities)) * 10

        return dist_r

    def search(self, cur_firefly, cur_population):
        """metoda poszukiwania bardziej jasnego świetlika"""
        possible_fireflies = [] #firefly [], possibility beta
        cur_cost = self.koszt(cur_firefly)

        def get_edges(permutation):
            edges = set()
            for i in range(len(permutation) - 1):
                edges.add((permutation[i],permutation[i+1]))
            edges.add((permutation[-1], permutation[0]))
            return edges

        current = get_edges(cur_firefly)
        N = len(self.list_of_cities)

        for firefly in cur_population:
            if firefly == cur_firefly:
                continue
            firefly_cost = self.koszt(firefly)
            if firefly_cost < cur_cost:
                next_edges = get_edges(firefly)
                common_edges = len(current.intersection(next_edges))
                A = len(current) - common_edges
                r = (A / N) * 10
                beta = self.beta_0 * math.e ** (- self.light_absorption * r ** 2)
                possible_fireflies.append((firefly, beta))

        if not possible_fireflies:
            return None

        bright_firefly, _ = max(possible_fireflies, key=lambda item: item[1])

        return bright_firefly

    def movement(self, cur_firefly, brighter_firefly=None):
        """tworzenie nowego świetlika przez inwersyjną mutację, ruch poprzedniego świetlika lub dowolny ruch"""
        route = list(cur_firefly)
        if brighter_firefly is not None:
            dist_r = self.distance_r(cur_firefly, brighter_firefly)

            if dist_r <= 2:
                return route

            step = rd.randint(2, int(dist_r))
            step = min(step, len(route))
            index1 = rd.randint(0, len(route)-1)
            index2 = index1 + step
            if index2 < len(route):
                change = route[index1:index2]
                change = change[::-1]
                route[index1:index2] = change
                return route
            else:
                index1 = rd.randint(0, max(0, len(route) - step))
                index2 = index1 + step
                change = route[index1 : index2]
                change = change[::-1]
                route[index1 : index2] = change
                return route

        else:
            #powtarzamy logikę genetycznego algorytmu
            a, b = sorted(rd.sample(range(len(route)), 2))
            if a == b or (b - a) == 1:
                return route
            change = route[a:b]
            change = change[::-1]
            route[a:b] = change
            return route

    #metoda do sortowania i oceny populacji
    def ranking(self, population):
        unsorted_popul = []
        clean_popul = []
        for i in population:
            cost = self.koszt(i)
            unsorted_popul.append((i, cost))
        sort_popul = sorted(unsorted_popul, key=lambda item: item[1])
        for route, cost in sort_popul:
            clean_popul.append(route)
        return clean_popul[:self.firefly_count], sort_popul[0][1]

    def iteracja(self, population):
        """jedna iteracja"""
        current_population = list(population)
        new_fireflies = []

        for firefly in range(self.firefly_count):
            current_firefly = current_population[firefly]
            brighter_firefly = self.search(current_firefly, current_population) #poszukiwanie atrakcyjnego świetlika
            for i in range(self.number_of_moves): #poruszanie świetlika m raz więc tu też cykl for + dodawanie nowego świetlika do populacji
                new_firefly = self.movement(current_firefly, brighter_firefly)
                new_fireflies.append(new_firefly)

        new_population, best_cost = self.ranking(new_fireflies) #ocena potocznej populacji i zwracanie listy nowej populacji oraz najleprzego świetlika do ilustrowania
        best_firefly = new_population[0]

        return new_population, best_firefly, best_cost