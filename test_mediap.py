import unittest
from datetime import datetime
from mediap.models import Track
from mediap.player import MediaPlayer
from mediap.cli import Cli
from mediap.bst import TrackBST
from mediap.graph import TransitionGraph

class TestePlaylist(unittest.TestCase):
    
    def setUp(self):
        self.player = MediaPlayer()
        
        self.track1 = Track(1, "My Way", "Olivia Rodrigo", 221, 5, datetime.now().isoformat(), "Pop")
        self.track2 = Track(2, "Praga", "Tim Bernardes", 201, 2, datetime.now().isoformat(), "Samba")
        self.track3 = Track(3, "Blue", "Billie Eilish", 343, 4, datetime.now().isoformat(), "Pop")
        
        self.player.library = {1: self.track1, 2: self.track2, 3: self.track3}
        
    def test_track(self):
        print("\nTestes para Track")
        track1_copia = Track.de_dicionario({"id": 1, "title": "My Way", "artist": "Olivia Rodrigo", "duration": 221, "rating": 5, "data_adicao": self.track1.data_adicao, "genero": "Pop"})
        
        self.assertEqual(self.track1.id, track1_copia.id)
        self.assertEqual(track1_copia.para_dicionario(), {"id": 1, "title": "My Way", "artist": "Olivia Rodrigo", "duration": 221, "rating": 5, "data_adicao": self.track1.data_adicao, "genero": "Pop"} )
        
        with self.assertRaises(ValueError):
            Track(id = 4, title = "Runnin Wild", artist = "Airboune", duration = 239, rating = 6, data_adicao = datetime.now().isoformat(), genero = "Rock")
        
    def test_doubly_linked_list_methods(self):
        print("\nTestes para os métodos da lista duplamente encadeada")   
        self.player.new_playlist("Playlist Teste")
         
        self.player.playlist.add(self.track1)
        self.player.playlist.add(self.track2)
        self.player.playlist.add(self.track3)
        
        self.assertEqual(len(self.player.playlist), 3)
        self.assertEqual(self.player.playlist.current(), self.track1)
        
        self.player.playlist.play_next()
        
        self.assertEqual(self.player.playlist.current(), self.track2)
        
        self.player.playlist.play_prev()
        self.assertEqual(self.player.playlist.current(), self.track1)
        
        self.player.playlist.play_next()
        self.player.playlist.remove_at(1)
        
        self.assertEqual(len(self.player.playlist), 2)
        self.assertEqual(self.player.playlist.current(), self.track3)
        
        self.player.playlist.reset_cursor()
        
        self.assertEqual(self.player.playlist.current(), self.track1)
        
        self.player.playlist.play_prev()   
        self.player.playlist.remove_at(0)
        self.player.playlist.remove_at(0)
        
        self.assertEqual(self.player.playlist.current(), None)
        
        self.player.playlist.play_next()
        self.assertEqual(self.player.playlist.current(), None)
    
    def test_load_library(self):
        print("\nTeste para load library")
        
        self.player.library.clear()
        
        # Teste para arquivo que não existe
        self.player.load_library('biblioteca.json')
        self.assertEqual(len(self.player.library), 0)
        
        self.player.load_library('mediap/library.json')
        self.assertEqual(len(self.player.library), 10)
        
        
        
    def test_list_library(self):
        print("\nTeste para list library")
        self.player.library = {}
        self.player.list_library()
        
        self.player.library = {1: self.track1, 2: self.track2, 3: self.track3}
        
        self.player.list_library()
        self.player.list_library("rating")
        self.player.list_library("title")
        self.player.list_library("artist")
        
    def test_playlist(self):
        print("\nTeste para operações da playlist")
        
        # Testes com playlist vazia
        self.player.new_playlist("  ")
        self.player.play()
        self.player.prev()
        self.player.next()
        self.player.playlist_remove(0)
        self.player.playlist_add(1)
        self.player.show_playlist()
        
        self.assertEqual(self.player.current_track, None)
        
        self.player.new_playlist("Playlist Teste")
        
        self.player.playlist_add(1)
        self.player.playlist_add(2)
        self.player.playlist_add(3)
        self.player.playlist_add(4)
        
        self.player.show_playlist()
        self.player.play()
        self.assertEqual(self.player.current_track.id, 1)
        
        self.player.next()
        self.assertEqual(self.player.current_track.id, 2)
        
        for n in range(2): self.player.next()
        for n in range(2): self.player.prev()
        
        self.assertEqual(self.player.current_track.id, 1)
        
        self.player.playlist_remove(4)
        self.player.playlist_remove(1)
        self.assertEqual(self.player.current_track.id, 2)
        
        self.player.prev()
        self.assertEqual(self.player.current_track.id, 2) 
    
    def test_up_next(self):
       print("\nTeste para fila up next")
       
       self.player.new_playlist("Playlist Teste")
       self.player.playlist_add(1)
       self.player.playlist_add(2)
       
       self.player.show_queue()
       
       self.player.enqueue(3)
       self.player.enqueue(4)
       
       self.player.show_queue()
        
       self.player.play()
       self.player.next()
        
       self.assertEqual(self.player.current_track, self.track3)
       
    def test_history(self):
        print("\nTeste para histórico")
        
        self.player.new_playlist("Playlist Teste")
        
        self.player.show_history()
        
        for i in range(0, 25):
            track = Track(i + 1, f"Faixa {i + 1}", f"Artista {i + 1}", 120, 4, datetime.now().isoformat(), "Pop")
            self.player.library[track.id] = track
            self.player.playlist_add(track.id)
            
            if (i == 0): self.player.play()
            else: self.player.next()
            
        self.player.show_history()
            
        self.assertEqual(self.player.history[-1]['track'].id, 6)
        
    def test_smart_shuffle(self):
        print("\nTeste para smart shuffle")
        
        self.player.library.clear()
        
        self.player.smart_shuffle(2)
        
        self.player.library = {1: self.track1, 2: self.track2, 3: self.track3}
        self.player.new_playlist("Playlist Teste")
        
        for n in range(1, 4): self.player.playlist_add(n)
        
        self.player.show_playlist()
        self.player.play()
        self.player.next()
            
        self.player.smart_shuffle(0)
        self.player.smart_shuffle(2)
        
        self.assertEqual(self.player.playlist.play_next(), self.track3)
        
    def test_save_and_load(self):
        print("\nTestes para save e load")
        
        self.player.new_playlist("Playlist Teste")
        self.player.playlist_add(1)
        
        self.player.save("pastainexistente/teste_save.json")
        self.player.save("teste_save_and_load.json")
        
        self.player.playlist = None
        
        self.player.load("arquivoinexistente.json")
        self.player.load("teste_save_and_load.json")
        
        self.assertIsNotNone(self.player.playlist)
        self.assertEqual(self.player.playlist.name, "Playlist Teste")
        self.assertEqual(self.player.playlist.current().id, self.track1.id)
        
    def test_cli(self):
        print("\nTestes para cli")
        
        cli = Cli()
        
        cli.process_cmd(" ")
        
        cli.process_cmd("help")
        
        cli.process_cmd("library")
        cli.process_cmd("library load")
        cli.process_cmd("library load library.json")
        cli.process_cmd("library list")
        cli.process_cmd("library list --by rating")
        
        cli.process_cmd("playlist")
        cli.process_cmd("playlist new")
        cli.process_cmd("playlist new 'Playlist Teste'")
        cli.process_cmd("playlist add")
        cli.process_cmd("playlist add 'a'")
        cli.process_cmd("playlist add 1")
        cli.process_cmd("playlist add 2")
        cli.process_cmd("playlist remove")
        cli.process_cmd("playlist remove 'a'")
        cli.process_cmd("playlist remove 2")
        cli.process_cmd("playlist show")
        
        cli.process_cmd("play")
        cli.process_cmd("next")
        cli.process_cmd("prev")
        
        cli.process_cmd("playlist add 3")
        cli.process_cmd("enqueue")
        cli.process_cmd("enqueue 3")
        cli.process_cmd("queue")
        cli.process_cmd("queue show")
        
        cli.process_cmd("history")
        
        cli.process_cmd("smart-shuffle")
        cli.process_cmd("smart-shuffle 2")
        
        cli.process_cmd("save")
        cli.process_cmd("save teste_save_and_load.json")
        cli.process_cmd("load")
        cli.process_cmd("load teste_save_and_load.json")
        
        cli.process_cmd("qualquer coisa")
        
class TesteArvore(unittest.TestCase):
    def setUp(self):
        self.track0 = Track(0, "Loser", "Tame Impala", 248, 3, datetime.now().isoformat(), "Rock")
        self.track1 = Track(1, "My Way", "Olivia Rodrigo", 221, 5, datetime.now().isoformat(), "Pop")
        self.track2 = Track(2, "Praga", "Tim Bernardes", 201, 2, datetime.now().isoformat(), "Samba")
        self.track3 = Track(3, "Blue", "Billie Eilish", 343, 4, datetime.now().isoformat(), "Pop")
        self.track4 = Track(4, "Stop the Wedding!", "ASHE", 209, 5, datetime.now().isoformat(), "Indie Pop")
        
    def test_tree(self):
        print("\nTestes para Árvore")
        
        tree1 = TrackBST(self.track0)
        print(tree1._root)
        tree2 = TrackBST()
        
        self.assertEqual(len(tree1), 1)
        self.assertEqual(len(tree2), 0)
        
        self.assertEqual(tree1._root.key, ("loser", 0))
        
        tree1.insert(self.track1)
        tree1.insert(self.track2)
        node_blue = tree1.insert(self.track3)
        tree1.insert(self.track4)
        
        self.assertEqual(tree1.find_prefixo("B")[0].key, ('blue', 3))
        self.assertEqual(len(tree1), 5)
        self.assertEqual(tree1.height(), 3)
        
        self.assertEqual(tree1.successor(node_blue), tree1._root)
        self.assertEqual([n.key for n in list(tree1.range("M", "Q"))], [('my way', 1), ('praga', 2)])
        self.assertEqual(tree1.search("Blue")[0].key, ('blue', 3))
        
        #Caso de Remoção 1: Nó Removido é Folha
        tree1.remove(self.track4)
        
        self.assertEqual([n.key for n in list(tree1.inorder())], [('blue', 3), ('loser', 0), ('my way', 1), ('praga', 2)])
        
        #Caso de Remoção 2: Nó Removido Possui 1 Filho
        tree1.remove(self.track1)
                
        self.assertEqual([n.key for n in list(tree1.inorder())], [('blue', 3), ('loser', 0), ('praga', 2)])
        self.assertEqual(tree1._root.right.key, ('praga', 2))
        self.assertEqual(tree1._root.right.right, None)
        
        #Caso de Remoção 3: Nó Possui 2 Filhos
        tree1.remove(self.track0)
        
        self.assertEqual(tree1._root.key, ('praga', 2))

class TesteGrafo(unittest.TestCase):
    def setUp(self):
        self.track1 = Track(1, "My Way", "Olivia Rodrigo", 221, 5, datetime.now().isoformat(), "Pop")
        self.track2 = Track(2, "Praga", "Tim Bernardes", 201, 2, datetime.now().isoformat(), "Samba")
        self.track3 = Track(3, "Blue", "Billie Eilish", 343, 4, datetime.now().isoformat(), "Pop")
        self.track4 = Track(4, "Stop the Wedding!", "ASHE", 209, 5, datetime.now().isoformat(), "Indie Pop")
        self.track5 = Track(5, "Taste", "Sabrina Carpenter", 186, 4, datetime.now().isoformat(), "Pop")
        self.track6 = Track(6, "Cor", "ANAVITÓRIA", 351, 5, datetime.now().isoformat(), "MPB")
        self.track7 = Track(7, "Maggots for Brains", "Olivia Rodrigo", 283, 5, datetime.now().isoformat(), "Pop")
        self.track8 = Track(8, "Expectations", "Chappel Roan", 224, 5, datetime.now().isoformat(), "Indie Rock")

        self.player = MediaPlayer()
        
        self.player.library = {
            1: self.track1,
            2: self.track2,
            3: self.track3,
            4: self.track4,
            5: self.track5,
            6: self.track6,
            7: self.track7,
            8: self.track8
        }
        
        self.player.new_playlist("Playlist do Teste de Grafo")
            
    def test_graph(self):
        print("\nTestes para Grafo")
        
        grafo = TransitionGraph()
    
        grafo.add_transition(1, 3)
        grafo.add_transition(1, 3)
        
        self.assertEqual(grafo.neighbors(2), [])
        self.assertEqual(grafo.neighbors(1), [(3, 2)])
        
        grafo.add_transition(1, 2)
        grafo.add_transition(2, 4)
        grafo.add_transition(2, 5)
        grafo.add_transition(2, 5)
        
        self.assertEqual(grafo.bfs(1, 5), [1, 3, 2, 5, 4])
        
        grafo.add_transition(3, 6)
        self.assertEqual(grafo.dfs(1), [1, 3, 6, 2, 5, 4])
        
        grafo.add_transition(6, 7)
        grafo.add_transition(2, 7)
        
        self.assertEqual(grafo.shortest_path(1, 7), ([1, 2, 7], 2))
        
        grafo.add_transition(2, 7)
        self.assertEqual(grafo.shortest_path(1, 7), ([1, 2, 7], 1.5))
        
        grafo.ensure_vertex(8)
        self.assertEqual(grafo.shortest_path(1, 8), ([], float("inf")))
        self.assertEqual(grafo.artist_components(self.player.library), [["ANAVITÓRIA", "ASHE", "Billie Eilish", "Olivia Rodrigo", "Sabrina Carpenter", "Tim Bernardes"], ["Chappel Roan"]])
        
        for i in range(1, 8): self.player.playlist_add(i)
        
        self.player.play()
        self.assertEqual(self.player.graph.neighbors(1), [])
        
        self.player.next()
        self.assertEqual(self.player.graph.neighbors(1), [(2, 1)])
        
        self.player.enqueue(7)
        self.player.prev()
        self.player.next()
        self.player.graph_seed()
        self.assertEqual(self.player.graph.neighbors(1), [(2, 2), (7, 1)])
        
    def test_save_load_graph(self):
        self.player.new_playlist("Playlist Teste")
        self.player.playlist_add(1)
        self.player.playlist_add(2)
        self.player.playlist_add(3)
        self.player.graph_seed()
        self.player.play()
        self.player.next()
        
        self.assertNotIn(1, self.player.graph._saidas[2])
        self.assertEqual(self.player.graph._saidas[1][2].weight, 2)
                
        self.player.save("teste_save_and_load.json")
                
        self.player.playlist = None
                
        self.player.load("teste_save_and_load.json")
                
        self.assertNotIn(1, self.player.graph._saidas[2])
        self.assertEqual(self.player.graph._saidas[1][2].weight, 2)
        
if __name__ == '__main__':
    unittest.main()