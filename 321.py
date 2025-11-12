import heapq
from collections import defaultdict

class TransportGraph:
    def __init__(self):
        self.stations = []
        self.graph = defaultdict(list)
        self.edges = []
        self.station_index = {}
    
    def add_station(self, name):
        if name not in self.station_index:
            self.station_index[name] = len(self.stations)
            self.stations.append(name)
    
    def add_route(self, from_station, to_station, weight):
        self.add_station(from_station)
        self.add_station(to_station)
        
        from_idx = self.station_index[from_station]
        to_idx = self.station_index[to_station]
        
        self.graph[from_idx].append((to_idx, weight))
        self.graph[to_idx].append((from_idx, weight))
        self.edges.append((from_idx, to_idx, weight))
    
    def shortest_path_Dijkstra(self, start):
        if start not in self.station_index:
            return {}
        
        start_idx = self.station_index[start]
        n = len(self.stations)
        dist = [float('inf')] * n
        dist[start_idx] = 0
        pq = [(0, start_idx)]
        
        while pq:
            current_dist, u = heapq.heappop(pq)
            if current_dist > dist[u]:
                continue
                
            for v, weight in self.graph[u]:
                new_dist = dist[u] + weight
                if new_dist < dist[v]:
                    dist[v] = new_dist
                    heapq.heappush(pq, (new_dist, v))
        
        result = {}
        for i, station in enumerate(self.stations):
            result[station] = dist[i]
        return result
    
    def shortest_path_BellmanFord(self, start):
        if start not in self.station_index:
            return {}
        
        start_idx = self.station_index[start]
        n = len(self.stations)
        dist = [float('inf')] * n
        dist[start_idx] = 0
        
        for _ in range(n - 1):
            updated = False
            for u, v, weight in self.edges:
                if dist[u] != float('inf') and dist[u] + weight < dist[v]:
                    dist[v] = dist[u] + weight
                    updated = True
                if dist[v] != float('inf') and dist[v] + weight < dist[u]:
                    dist[u] = dist[v] + weight
                    updated = True
            if not updated:
                break
        
        for u, v, weight in self.edges:
            if dist[u] != float('inf') and dist[u] + weight < dist[v]:
                raise ValueError("Обнаружен отрицательный цикл")
            if dist[v] != float('inf') and dist[v] + weight < dist[u]:
                raise ValueError("Обнаружен отрицательный цикл")
        
        result = {}
        for i, station in enumerate(self.stations):
            result[station] = dist[i]
        return result
    
    def all_pairs_shortest_paths_FloydWarshall(self):
        n = len(self.stations)
        dist = [[float('inf')] * n for _ in range(n)]
        
        for i in range(n):
            dist[i][i] = 0
        
        for u in range(n):
            for v, weight in self.graph[u]:
                dist[u][v] = weight
        
        for k in range(n):
            for i in range(n):
                for j in range(n):
                    if dist[i][j] > dist[i][k] + dist[k][j]:
                        dist[i][j] = dist[i][k] + dist[k][j]
        
        result = {}
        for i, station1 in enumerate(self.stations):
            result[station1] = {}
            for j, station2 in enumerate(self.stations):
                result[station1][station2] = dist[i][j]
        return result

class NetworkOptimizer:
    def __init__(self, graph):
        self.graph = graph
        self.edges = graph.edges.copy()
    
    def _find(self, parent, i):
        if parent[i] == i:
            return i
        return self._find(parent, parent[i])
    
    def _union(self, parent, rank, x, y):
        xroot = self._find(parent, x)
        yroot = self._find(parent, y)
        
        if rank[xroot] < rank[yroot]:
            parent[xroot] = yroot
        elif rank[xroot] > rank[yroot]:
            parent[yroot] = xroot
        else:
            parent[yroot] = xroot
            rank[xroot] += 1
    
    def minimum_spanning_tree_Kruskal(self):
        result = []
        self.edges.sort(key=lambda x: x[2])
        
        parent = []
        rank = []
        
        for node in range(len(self.graph.stations)):
            parent.append(node)
            rank.append(0)
        
        i, e = 0, 0
        while e < len(self.graph.stations) - 1 and i < len(self.edges):
            u, v, w = self.edges[i]
            i += 1
            x = self._find(parent, u)
            y = self._find(parent, v)
            
            if x != y:
                e += 1
                result.append((u, v, w))
                self._union(parent, rank, x, y)
        
        total_weight = sum(w for _, _, w in result)
        
        formatted_result = []
        for u, v, w in result:
            station1 = self.graph.stations[u]
            station2 = self.graph.stations[v]
            formatted_result.append((station1, station2, w))
        
        return formatted_result, total_weight
    
    def minimum_spanning_tree_Prim(self):
        n = len(self.graph.stations)
        visited = [False] * n
        min_edge = [float('inf')] * n
        parent = [-1] * n
        
        min_edge[0] = 0
        
        for _ in range(n):
            u = -1
            for i in range(n):
                if not visited[i] and (u == -1 or min_edge[i] < min_edge[u]):
                    u = i
            
            visited[u] = True
            
            for v, weight in self.graph.graph[u]:
                if not visited[v] and weight < min_edge[v]:
                    min_edge[v] = weight
                    parent[v] = u
        
        result = []
        total_weight = 0
        for i in range(1, n):
            if parent[i] != -1:
                station1 = self.graph.stations[parent[i]]
                station2 = self.graph.stations[i]
                weight = min_edge[i]
                result.append((station1, station2, weight))
                total_weight += weight
        
        return result, total_weight

def create_city_network():
    transport = TransportGraph()
    
    stations_data = [
        "Центр. вокзал (ж/д)",
        "Пл. Ленина (метро)", 
        "Автостанция-1 (авт.)",
        "Университет (метро)",
        "Вокзал-Северный (ж/д)",
        "Автостанция-2 (авт.)",
        "Парковая (метро)",
        "Портовая (авт.)"
    ]
    
    routes_data = [
        ("Центр. вокзал (ж/д)", "Пл. Ленина (метро)", 1.2),
        ("Центр. вокзал (ж/д)", "Автостанция-1 (авт.)", 3.5),
        ("Центр. вокзал (ж/д)", "Вокзал-Северный (ж/д)", 4.0),
        ("Пл. Ленина (метро)", "Автостанция-1 (авт.)", 2.1),
        ("Пл. Ленина (метро)", "Университет (метро)", 0.8),
        ("Пл. Ленина (метро)", "Автостанция-2 (авт.)", 3.0),
        ("Пл. Ленина (метро)", "Парковая (метро)", 1.5),
        ("Автостанция-1 (авт.)", "Автостанция-2 (авт.)", 5.4),
        ("Автостанция-1 (авт.)", "Портовая (авт.)", 4.2),
        ("Университет (метро)", "Вокзал-Северный (ж/д)", 2.7),
        ("Университет (метро)", "Автостанция-2 (авт.)", 1.9),
        ("Вокзал-Северный (ж/д)", "Парковая (метро)", 3.3),
        ("Вокзал-Северный (ж/д)", "Портовая (авт.)", 6.0),
        ("Автостанция-2 (авт.)", "Парковая (метро)", 2.5)
    ]
    
    for station in stations_data:
        transport.add_station(station)
    
    for route in routes_data:
        transport.add_route(route[0], route[1], route[2])
    
    return transport

def main():
    print("=== СИСТЕМА ПЛАНИРОВАНИЯ ГОРОДСКОЙ ТРАНСПОРТНОЙ СЕТИ ===\n")
    
    transport = create_city_network()
    optimizer = NetworkOptimizer(transport)
    
    print("1. КРАТЧАЙШИЕ ПУТИ ОТ ЦЕНТРАЛЬНОГО ВОКЗАЛА:")
    print("Алгоритм Дейкстры:")
    dijkstra_result = transport.shortest_path_Dijkstra("Центр. вокзал (ж/д)")
    for station, distance in dijkstra_result.items():
        print(f"   {station}: {distance} км")
    
    print("\nАлгоритм Беллмана-Форда:")
    try:
        bellman_result = transport.shortest_path_BellmanFord("Центр. вокзал (ж/д)")
        for station, distance in bellman_result.items():
            print(f"   {station}: {distance} км")
    except ValueError as e:
        print(f"   Ошибка: {e}")
    
    print("\n2. МИНИМАЛЬНАЯ ОСТОВНОЕ ДЕРЕВО:")
    print("Алгоритм Крускала:")
    kruskal_result, kruskal_weight = optimizer.minimum_spanning_tree_Kruskal()
    for edge in kruskal_result:
        print(f"   {edge[0]} -- {edge[1]} ({edge[2]} км)")
    print(f"   Суммарный вес: {kruskal_weight} км")
    
    print("\nАлгоритм Прима:")
    prim_result, prim_weight = optimizer.minimum_spanning_tree_Prim()
    for edge in prim_result:
        print(f"   {edge[0]} -- {edge[1]} ({edge[2]} км)")
    print(f"   Суммарный вес: {prim_weight} км")
    
    print("\n3. МАТРИЦА КРАТЧАЙШИХ РАССТОЯНИЙ МЕЖДУ ВСЕМИ СТАНЦИЯМИ:")
    floyd_result = transport.all_pairs_shortest_paths_FloydWarshall()
    stations = transport.stations
    
    print("   " + "".join(f"{s[:8]:<12}" for s in stations))
    for i, station1 in enumerate(stations):
        print(f"{station1[:8]:<12}", end="")
        for j, station2 in enumerate(stations):
            dist = floyd_result[station1][station2]
            if dist == float('inf'):
                print(f"{'-':<12}", end="")
            else:
                print(f"{dist:<12.1f}", end="")
        print()

if __name__ == "__main__":
    main()