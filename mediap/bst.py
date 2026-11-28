from .models import Track
import unicodedata

def normalizar_titulo(titulo):
    decomposed = unicodedata.normalize("NFD", titulo)
    
    sem_acentos = "".join(
        carac for carac in decomposed if unicodedata.category(carac) != "Mn"
    )
    
    return sem_acentos.lower()

class BSTNode:
    def __init__(self, key):
        self.key = key
        self.parent = None
        self.left = None
        self.right = None
        
    @property
    def key(self): return self._key
    
    @key.setter
    def key(self, key): self._key = key
    
    @property
    def parent(self): return self._parent
        
    @parent.setter
    def parent(self, parent): self._parent = parent
        
    @property
    def left(self): return self._left
        
    @left.setter
    def left(self, left): self._left = left
            
    @property
    def right(self): return self._right
        
    @right.setter
    def right(self, right): self._right = right
    
    def __le__(self, other):
        result = False
        if isinstance(other, BSTNode):
            if self.key <= other.key:
                result = True
        return result
    
    def has_left_child(self):
        result = False
        if self.left:
            result = True
        return result
        
    def is_leaf(self):
        return not self.has_left_child() and not self.has_right_child()
        
    def has_right_child(self):
        result = False
        if self.right:
            result = True
        return result
    
    def __str__(self):
        return self._key.__str__()
        
class TrackBST:
    def __init__(self, track = None):
        if track:
            self._root = BSTNode((normalizar_titulo(track.title), track.id))
            self._qtd_nodes = 1
        else:
            self._root = None
            self._qtd_nodes = 0
            
    def minimum(self, root):
        result = root
        while result.left:
            result = result.left
        return result
        
    def insert(self, track):
        key = (normalizar_titulo(track.title), track.id)
        node = BSTNode(key)
        
        if self._root == None:
            self._root = node
            self._qtd_nodes = 1
            return self._root
        else:
            return self.__insert_children(self._root, node)
        
    def __insert_children(self, root, node):
        if node <= root:
            if not root.has_left_child():
                root.left = node
                root.left.parent = root
                self._qtd_nodes += 1
                return root.left
            else:
                return self.__insert_children(root.left, node)
        else:
            if not root.has_right_child():
                root.right = node
                root.right.parent = root
                self._qtd_nodes += 1
                return root.right
            else:
                return self.__insert_children(root.right, node)
            
    def search(self, titulo):
        titulo_normalizado = normalizar_titulo(titulo)
        resultados = []
        
        if self._root:
            self.__search_children(self._root, titulo_normalizado, resultados)
        return resultados
    
    def __search_children(self, node, titulo, resultados):
        if node is None:
            return
        
        node_titulo = node.key[0]
            
        if node_titulo == titulo:
            resultados.append(node)
            self.__search_children(node.left, titulo, resultados)
            self.__search_children(node.right, titulo, resultados)
        elif titulo < node_titulo:
            self.__search_children(node.left, titulo, resultados)
        else:
            self.__search_children(node.right, titulo, resultados)
            
    def inorder(self):
        yield from self.__inorder_helper(self._root)
            
    def __inorder_helper(self, node):
        if not node:
            return
        yield from self.__inorder_helper(node.left)
        yield node
        yield from self.__inorder_helper(node.right)
        
    def range(self, lo, hi):
        yield from self.__range_helper(self._root, normalizar_titulo(lo), normalizar_titulo(hi))
                
    def __range_helper(self, node, lo, hi):
        if not node:
            return
            
        if (node.key[0] >= lo): yield from self.__range_helper(node.left, lo, hi)
        if (hi >= node.key[0] >= lo): yield node
        if (node.key[0] <= hi): yield from self.__range_helper(node.right, lo, hi)
            
    def successor(self, node):
        if node is None:
            return
        
        if node.right:
            return self.minimum(node.right)
        
        parent = node.parent
        while parent and node is parent.right:
            node = parent
            parent = parent.parent
        return parent
    
    def remove(self, track):
        colecao = self.search(track.title)
        
        if not colecao: return None
        
        busca = [n for n in colecao if n.key[1] == track.id] # Filtrar pelo id da track
        if (len(busca) == 0): return None
        
        node = busca[0]
        
        deleted_node = node # O nó que vai ser deletado de verdade
        
        # Casos 1 e 2 = nó folha ou nó tem só um filho
        if (not node.has_left_child() or not node.has_right_child()):
            child = node.left if node.left else node.right
            parent = node.parent
                    
            # se não tem pai, o nó original era a raiz
            if not parent:
                self._root = child
            elif (node == parent.left):
                parent.left = child
            else:
                parent.right = child
                        
            if child:
                child.parent = parent
                
        else:
            successor = self.successor(node)
            deleted_node = successor
                    
            node.key = successor.key
                    
            succ_child = successor.right
            succ_parent = successor.parent
                    
            if (node == succ_parent):
                succ_parent.right = succ_child
            else:
                succ_parent.left = succ_child
                        
            if succ_child:
                succ_child.parent = succ_parent
                
        self._qtd_nodes -= 1
        return deleted_node
    
    def find_prefixo(self, prefixo):
        pref = normalizar_titulo(prefixo)
        if not pref: return []
        
        lo = pref
        hi = pref + "\uffff"
        
        resultados = []
        for node in self.range(lo, hi):
            if node.key[0].startswith(pref):
                resultados.append(node)
        return resultados
        
        
    def __len__(self):
        return self._qtd_nodes
    
    def height(self):
        return self.__height_helper(self._root)
    
    def __height_helper(self, node):
        if not node:
            return -1
        # O máximo entre a altura da subárvore da esquerda e da direita
        return 1 + max(self.__height_helper(node.left), self.__height_helper(node.right))
        
    