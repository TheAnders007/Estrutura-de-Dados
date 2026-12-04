import os
import json
from datetime import datetime
from .models import Track
from .doubly_linked_list import DoublyLinkedList
from collections import deque
from queue import PriorityQueue
from .bst import TrackBST
from .graph import Edge
from .graph import TransitionGraph

def convert_track_duration(duration: int):
    minutes = duration // 60
    seconds = duration % 60
    
    return f"{minutes:02d}:{seconds:02d}"
    
class MediaPlayer:
    class Playlist(DoublyLinkedList):
        def __init__(self, name):
            super().__init__()
            self.name = name
    
    def __init__(self):
        self.current_track = None
        self.library = {}
        self.library_tree = TrackBST()
        self.graph = TransitionGraph()
        self.playlist = None
        self.up_next = deque()
        self.history = deque(maxlen=20)
        
    def load_library(self, filepath):
        
        final_filepath = filepath if (os.path.exists(filepath)) else f"mediap/{filepath}"
            
        try:
            with open(f"{final_filepath}", 'r', encoding='utf-8') as file:
                data = json.load(file)
                self.library.clear() 
                
                for item in data:
                    track = Track.de_dicionario(item) # cada dicionário do arquivo json vai ser modelado para um objeto Track
                    self.library[track.id] = track
                    self.library_tree.insert(track)
        
            print(f"Biblioteca Carregada: {len(self.library)} faixas.")
        except FileNotFoundError:
            print(f"Erro: O arquivo {filepath} não foi encontrado.")
        except Exception as e:
            print(f"Erro ao carregar a biblioteca: {e}")
            
    def list_library(self, criterion = "id"):
        if not (self.library):
            print("Biblioteca de faixas vazia.")
            return 
        
        tracks = list(self.library.values())
        
        if criterion == "rating":
            tracks.sort(key=lambda track:track.rating, reverse=True) # ordenação decrescente das faixas considerando o rating
        elif criterion == "title":
            tracks = [self.library[k[1]] for k in [n.key for n in list(self.library_tree.inorder())]]
        elif criterion == "artist":
            tracks.sort(key=lambda track:track.artist.lower())
        else:
            tracks.sort(key=lambda track:track.id)
            
        for count, track in enumerate(tracks, start=1):
            print(f"{count}. [{track.id}] {track.title} - {track.artist} ({convert_track_duration(track.duration)})") 
            
    def new_playlist(self, playlist_name, msg=''):
        if not playlist_name.strip():
            return
        
        self.playlist = self.Playlist(playlist_name)
        print(f"Playlist '{self.playlist.name}' criada. {msg}")
               
    def playlist_add(self, track_id):
        if self.playlist is None:
            print("Antes de adicionar uma faixa, crie a playlist.")
            return
        
        if not track_id in self.library:
            print(f"Erro: Não foi encontrada faixa com id {track_id}.")
            return
        
        track = self.library[track_id]
        self.playlist.add(track)
        
    def playlist_remove(self, pos):
        if self.playlist is None:
            print("Antes de remover uma faixa, crie a playlist.")
            return
        
        if pos > len(self.playlist):
            print("A posição indicada extrapola o tamanho da playlist.")
            return
        
        if pos <= 0:
            print("A posição mínima começa a partir de '1'.")
            return
        
        self.playlist.remove_at(pos - 1)
        self.current_track = self.playlist.current()
        
    def show_playlist(self):
        if not self.playlist or len(self.playlist) == 0:
            print("A playlist está vazia.")
            return
        
        current_track = self.playlist.current()
        for index, track in enumerate(self.playlist, start=1):
            cursor_symbol = "> " if current_track == track else "  "
            print(f"{cursor_symbol}{index}. {track.title} - {track.artist} ({convert_track_duration(track.duration)})")
        
    def history_add(self, current_track):
        self.history.appendleft({
            'track': current_track,
            'timestamp': datetime.now().strftime("%H:%M:%S")
        })
        
    def play(self):
        if not self.playlist or len(self.playlist) == 0:
            print("A playlist está vazia.")
            return
        
        current_track = self.playlist.current()
        if current_track:
            self.current_track = current_track
            
            print(f">>> Tocando: \"{current_track.title}\" - {current_track.artist} ({convert_track_duration(current_track.duration)})")
            
            self.history_add(current_track)
            
    def next(self):
        if len(self.up_next) > 0:
            if (self.current_track): self.graph.add_transition(self.current_track.id, self.up_next[0].id)
            current_track = self.up_next.popleft()
            self.current_track = current_track
            
            print(f">>> Tocando: \"{current_track.title}\" - {current_track.artist} ({convert_track_duration(current_track.duration)})")
            
            self.history_add(current_track)
            return
        
        if not self.playlist or len(self.playlist) == 0:
            print("A playlist está vazia.")
            return
        
        current_track = self.playlist.play_next()
        if current_track:
            if(self.current_track): self.graph.add_transition(self.current_track.id, current_track.id) 
            self.current_track = current_track
            print(f">>> Tocando: \"{current_track.title}\" - {current_track.artist} ({convert_track_duration(current_track.duration)})")
            self.history_add(current_track)
        else:
            print("A playlist já chegou ao seu fim.")
    
    
    def prev(self):
        if not self.playlist or len(self.playlist) == 0:
            print("A playlist está vazia.")
            return
        
        current_track = self.playlist.play_prev()
        if current_track:
            if(self.current_track): self.graph.add_transition(self.current_track.id, current_track.id) 
            self.current_track = current_track
            print(f">>> Tocando: \"{current_track.title}\" - {current_track.artist} ({convert_track_duration(current_track.duration)})")
            self.history_add(current_track)
        else:
            print("A playlist está no seu início. Não há faixas antigas.")
        
    
    def enqueue(self, track_id):
        if track_id not in self.library:
            print(f"Erro: Não foi encontrada faixa com id {track_id}")
            return 
        
        track = self.library[track_id]
        self.up_next.append(track)
        
        
    def show_queue(self):
        if len(self.up_next) == 0:
            print("A fila Up Next está vazia")
            return
        
        for index, track in enumerate(self.up_next, start=1):
            print(f"{index}. {track.title} - {track.artist} ({convert_track_duration(track.duration)})")
    
            
    def show_history(self):
        if len(self.history) == 0:
            print("Não há registro de faixas no histórico.")
            return
        
        for index, item in enumerate(self.history, start=1):
            print(f"{index}. {item['track'].title} - {item['track'].artist} ({item['timestamp']})")
            
    def smart_shuffle(self, n: int):
        if len(self.library) == 0:
            print("Biblioteca vazia. Experimente carregar tracks primeiro.")
            return
        
        if n <= 0:
            print("O número de tracks deve ser maior que 0.")
            return
        
        recents_tracks = []
        
        # laço for para capturar os ids das 5 últimas faixas tocadas
        for item in self.history:
            recents_tracks.append(item["track"].id)

            if (len(recents_tracks) == 5):
                break
            
        smart_queue = PriorityQueue()
        
        # para cada item de library vai ser retornado uma tupla com chave e valor
        for track_id, track in self.library.items():
            penalty = 0
            if track_id in recents_tracks:
                penalty = 5 - recents_tracks.index(track_id)
                
            priority_key = -10 * track.rating + penalty
            smart_queue.put((priority_key, track_id, track))
            
        self.new_playlist("Smart Shuffle")
        
        count = 0
        # enquanto a fila com prioridade não estiver vazia e o contador for menor que o argumento passado, faixas serão adicionadas à playlist
        while not smart_queue.empty() and count < n:
            # o get devolve a tupla com menor valor de chave de prioridade
            track_id = smart_queue.get()[1]
            self.playlist_add(track_id)
            count += 1
            
        print(f"Smart Shuffle foi criado com {count} faixas na playlist.")
    
    def find_prefixo(self, prefixo):
        resultados = self.library_tree.find_prefixo(prefixo)
        
        for node in resultados:
            faixaMap = self.library[node.key[1]]
            print(f"{faixaMap.id}. {faixaMap.title} - {faixaMap.artist} ({convert_track_duration(faixaMap.duration)})")
    
    def range_library(self, lo, hi):
        resultados = self.library_tree.range(lo, hi)
        
        for node in resultados:
            faixaMap = self.library[node.key[1]]
            print(f"{faixaMap.id}. {faixaMap.title} - {faixaMap.artist} ({convert_track_duration(faixaMap.duration)})")
    
    def graph_seed(self):
        if not self.playlist or len(self.playlist) < 2:
            print("A playlist deve ter no mínimo duas faixas para gerar as transições")
            return 
        
        tracks_ids = [track.id for track in self.playlist]
        
        for index in range(len(tracks_ids) - 1):
            self.graph.add_transition(tracks_ids[index], tracks_ids[index + 1])
            
        print(f"Grafo foi semeado com {len(tracks_ids) - 1} transições.")
        
    def graph_show(self, track_id):
        if track_id not in self.library:
            print("O id informado não pertence a nenhuma das faixas da biblioteca.")
            return
            
        saidas = self.graph.neighbors(track_id)
        
        if not saidas:
            print(f"Nenhuma transição foi encontrada saindo da faixa {self.library[track_id].title}.")
            return
        
        print(f"Transições a partir de {self.library[track_id].title}:")
        for destino_id, peso in saidas:
            track = self.library[destino_id]
            print(f" -> {track.title} - {track.artist} (peso {peso})")
            
    def radio(self, track_id, n):
        playlist_radio = self.graph.bfs(track_id, n)
        
        if not playlist_radio:
            print("Não existem transições a partir da faixa indicada. Nenhuma nova playlist foi criada.")
            return
        
        self.new_playlist(f"radio-{track_id}")
        
        if(len(playlist_radio) < n): 
            print("Por falta de faixas alcançáveis, a playlist ficou menor que o valor solicitado.")
        
        for id in playlist_radio:
            self.playlist_add(id)
            
    def explore(self, track_id):
        dfs_lista = self.graph.dfs(track_id)
        
        print(f"Faixas alcançáveis a partir de {self.library[track_id].title} por busca em profundidade:")
        for id in dfs_lista:
            track = self.library[id]
            print(f" -> {track.title} - {track.artist}")
            
    def bridge(self, track_id_1, track_id_2):
        caminho, custo = self.graph.shortest_path(track_id_1, track_id_2)
        
        if not caminho:
            print(f"Não há caminho entre {self.library[track_id_1].title} e {self.library[track_id_2].title}")
            return
        
        self.new_playlist(f"ponte-{track_id_1}-{track_id_2}", f"(custo: {custo})")
        
        for i, id in enumerate(caminho):
            self.playlist_add(id)
            if i < len(caminho) - 1:
                print(self.library[id].title, end=" -> ")
            else:
                print(self.library[id].title)   
                
    def scenes(self):
        if not self.library:
            print("Não é possível gerar cenas pois a biblioteca de faixas está vazia.")
            
        artist_components = self.graph.artist_components(self.library)
        
        for i, group in enumerate(artist_components, start=1):
            print(f"{i}. ", end="")
            for j, artist in enumerate(group):
                if j < len(group) - 1:
                    print(artist, end=", ")
                else:
                    print(artist)
                
        
    def save(self, filepath):
        library_data = [track.para_dicionario() for track in self.library.values()]
        playlist_ids = []
        cursor_track_id = None
        
        if self.playlist and len(self.playlist) > 0:
            current_track = self.playlist.current()
            if current_track:
                cursor_track_id = current_track.id
                
            for track in self.playlist:
                playlist_ids.append(track.id)
            
        up_next_ids = [track.id for track in self.up_next]
        
        history_data = [{'track_id': item['track'].id, 'timestamp': item['timestamp']} for item in self.history]
        
        graph_data = []
        
        for origem_id, saidas in self.graph._saidas.items():
            for destino_id, saida_edge in saidas.items():
                graph_data.append({"origem_id": origem_id, "destino_id": destino_id, "peso": saida_edge.weight})
        
        
        data = {
            'library': library_data,
            'playlist_name': self.playlist.name if self.playlist else None,
            'playlist_tracks': playlist_ids,
            'cursor_track_id': cursor_track_id,
            'up_next_tracks': up_next_ids,
            'history': history_data,
            'graph': graph_data
        }
        
        try:
            with open(filepath, 'w', encoding='utf-8') as file:
                # data -> informação pra gravar, file -> onde gravar, indent -> deixa arquivo de estado organizado, ensure_ascii -> não troca caracteres especiais
                json.dump(data, file, indent = 4, ensure_ascii = False)
            print(f"Estado salvo com sucesso em {filepath}")
        except Exception as e:
            print(f"Erro ao gravar dados: {e}")
            
                
    def load(self, filepath):
        try:
            with open(filepath, 'r', encoding='utf-8') as file:
                data = json.load(file)
                
            library = data["library"]
            playlist_name = data["playlist_name"]
            playlist_tracks = data["playlist_tracks"]
            cursor_track_id = data["cursor_track_id"]
            
            if library:
                for track in library:
                    self.library[track['id']] = Track.de_dicionario(track) 
                
            if playlist_name:
                self.playlist = self.Playlist(playlist_name)
                for track_id in playlist_tracks:
                    self.playlist.add(self.library[track_id])

                if cursor_track_id and len(self.playlist) > 0:
                    self.playlist.reset_cursor()
                    while self.playlist.current() and self.playlist.current().id != cursor_track_id:
                        self.playlist.play_next()
            
            self.up_next.clear()
            for track_id in data["up_next_tracks"]:
                self.up_next.append(self.library[track_id])
                    
            self.history.clear()
            for item in data["history"]:
                self.history.append({"track": self.library[item["track_id"]], "timestamp": item["timestamp"] })
                
            self.graph = TransitionGraph()
            for item in data["graph"]:
                origem_id = item["origem_id"]
                destino_id = item["destino_id"]
                peso = item["peso"]
                
                origemVertex = self.graph.ensure_vertex(origem_id)
                destinoVertex = self.graph.ensure_vertex(destino_id)
                
                self.graph._saidas[origem_id][destino_id] = Edge(origemVertex, destinoVertex, peso)
                    
            print(f"Estado obtido com sucesso em {filepath}")
        except FileNotFoundError:
            print(f"Erro: o arquivo {filepath} não foi encontrado.")
        except Exception as e:
            print(f"Erro ao carregar o estado: {e}.")
    