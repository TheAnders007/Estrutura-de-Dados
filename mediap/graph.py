class Vertex:
    def __init__(self, value):
        self.value = value
        
    @property
    def value(self): return self._value
    
    @value.setter
    def value(self, value): self._value = value
    
    def __eq__(self, other):
        result = False
        if isinstance(other, Vertex) and self._value == other._value:
            result = True
        return result
    
    def __hash__(self):
        return hash(self._value)
      
class Edge:
    def __init__(self, u: Vertex, v: Vertex, weight):
        self._origin = u
        self._destination = v
        self._weight = weight
        
    @property
    def origin(self): return self._origin
    
    @property
    def destination(self): return self._destination
    
    @property
    def weight(self): return self._weight
    
    @weight.setter
    def weight(self, weight): self._weight = weight
      
class TransitionGraph:
    def __init__(self):
        self._vertices = {}
        self._saidas = {}
        
    def ensure_vertex(self, track_id): 
        # Serve pra confirmar que um vértice existe, se ele não existir, ele é criado
        if track_id not in self._vertices:
            self._vertices[track_id] = Vertex(track_id)
            self._saidas[track_id] = {}
        return self._vertices[track_id]
    
    def add_transition(self, u, v):
        originVertex = self.ensure_vertex(u)
        destVertex = self.ensure_vertex(v)
        
        if v in self._saidas[u]: 
            self._saidas[u][v].weight += 1
        else:
            self._saidas[u][v] = Edge(originVertex, destVertex, 1)
            
    def neighbors(self, u):        
        if u in self._saidas:
            neighbors = []
            
            for index, edge in self._saidas[u].items():
                neighbors.append((index, edge.weight))
                
            return neighbors
            
        else:
            return []
        
    def bfs(self, origem, n):
        if origem not in self._saidas:
            return []
        
        level = [origem]
        discovered = {origem: None}
        ordem = []
        
        while len(level) > 0:
            next_level = []
            for u in level:
                ordem.append(u)
                
                vizinhos = self.neighbors(u)  
                
                # Muda a ordem dos vizinhos para dar prioridade em relação ao peso das transições
                # Lembrar do Bubble Sort do semestre 2
                 
                for i in range(len(vizinhos)):
                    for j in range(i + 1, len(vizinhos)):
                        id_i, peso_i = vizinhos[i]
                        id_j, peso_j = vizinhos[j]
                        
                        if(peso_j > peso_i or (peso_j == peso_i and id_j > id_i)):
                            vizinhos[i], vizinhos[j] = vizinhos[j], vizinhos[i]      
                
                for v, _ in vizinhos:
                    if v not in discovered:
                        discovered[v] = u
                        next_level.append(v)
        
            level = next_level
            
        return ordem
    
    