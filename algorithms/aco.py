import math
from math import dist
import random as rd

class Mrowkowy_alg:
    def __init__(self):
        self.list_of_cities = []
        #self.distances = {}
        self.distances_matrix = []
        self.pheromones = {}
        #parametry do zmiany
        self.ant_count = 25
        self.iterations = 100
        self.pheromone_evaporation = 0.5
        self.alpha = 0.5
        self.beta = 0.5
        self.Q = 100
        self.pheromone_matrix = []

    def dystans_miasta(self, cities):
        """kalkulacja dystansu pomiędzy miastami i wnisienie do słownika"""
        self.list_of_cities = cities
        #self.distances = {}
        self.distances_matrix = [[0.0] * len(self.list_of_cities) for i in range(len(self.list_of_cities))]
        self.pheromone_matrix = [[0.1] * len(self.list_of_cities) for i in
                                 range(len(self.list_of_cities))]  # początkowo wszystkie ścieżki mają 0.1 feromonu

        for i in range(len(cities)):
            for j in range(len(cities)):
                if i != j:
                    x1 = cities[i][0]
                    x2 = cities[j][0]
                    y1 = cities[i][1]
                    y2 = cities[j][1]

                    base_dist = math.sqrt((x1 - x2)**2 + (y1-y2)**2)
                    self.distances_matrix[i][j] = base_dist


    def total_dystans(self, route):
        """kalkulacja całej śzieżki"""
        total = 0
        for i in range(len(route) - 1):
            total += self.distances_matrix[route[i]][route[i+1]]

        total += self.distances_matrix[route[-1]][route[0]]
        return total

    def koszt(self, route):
        """kalkulacja efektywności trasy według kosztu
        koszt = cała trasa/cały priorytet"""
        total_dist = self.total_dystans(route)
        total_priority = sum(self.list_of_cities[i][2] for i in route)

        return total_dist / total_priority if total_priority != 0 else total_dist

    def next_city(self, current_city, unvisited_cities):
        possible_cities = []
        total_possibility = 0.0
        for city in unvisited_cities:
            intensity = self.pheromone_matrix[current_city][city] ** self.alpha
            if self.distances_matrix[current_city][city] != 0:
                visibility = (1.0 / self.distances_matrix[current_city][city]) ** self.beta
            else:
                visibility = 1.0
            possibility = intensity * visibility
            possible_cities.append((city, possibility))
            total_possibility += possibility

        if total_possibility == 0.0:
            new_city = rd.choice(unvisited_cities)
            return new_city
        else:
            choice = rd.uniform(0, total_possibility)
            cumulative = 0.0
            for city, possibility in possible_cities:
                cumulative += possibility
                if cumulative >= choice:
                    new_city = city
                    return new_city

            return possible_cities[-1][0]

    def pheromone_update(self, trail_matrix, quality, route):
        if quality != 0:
            delta = self.Q/quality
            for i in range(len(route) - 1):
                a = route[i]
                b = route[i + 1]
                self.pheromone_matrix[a][b] = self.pheromone_matrix[a][b] + delta

            first_city = route[0]
            last_city = route[-1]
            self.pheromone_matrix[last_city][first_city] = self.pheromone_matrix[last_city][first_city] + delta

        return self.pheromone_matrix

    def pheromone_clean(self, trail_matrix):
        for i in range(len(self.list_of_cities)):
            for j in range(len(self.list_of_cities)):
                self.pheromone_matrix[i][j] = self.pheromone_matrix[i][j]*(1-self.pheromone_evaporation)

        return self.pheromone_matrix


    def iteracja(self):
        best_ant = [] # najlepszy route
        best_quality = float('inf') #najleprzy koszt do porównywania

        for ant in range(self.ant_count):
            visited_cities = []
            start_city = rd.randint(0, len(self.list_of_cities)-1)
            visited_cities.append(start_city)
            current_city = start_city
            remaining_cities = [city for city in range(0, len(self.list_of_cities)) if city not in visited_cities]

            while len(visited_cities) < len(self.list_of_cities):
                chosen_city = self.next_city(current_city, remaining_cities)
                visited_cities.append(chosen_city)
                current_city = chosen_city
                remaining_cities.remove(chosen_city)

            quality = self.koszt(visited_cities)
            if quality < best_quality:
                best_ant = visited_cities.copy()
                best_quality = quality

        self.pheromone_matrix = self.pheromone_clean(self.pheromone_matrix)
        self.pheromone_matrix = self.pheromone_update(self.pheromone_matrix, best_quality, best_ant)

        return best_ant, best_quality