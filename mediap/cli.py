from .player import MediaPlayer
import shlex
import math

class Cli:
    def __init__(self):
        self.player = MediaPlayer()
        
    def help(self):
        print("""
        Comandos Disponíveis
            library load <arquivo> —carrega a biblioteca a partir de um JSON;
            library list [--by rating|title|artist] — lista as faixas, ordenando pelo critério informado (default: id);
            playlist new <nome> —cria uma nova playlist vazia e a torna a "atual";
            playlist add <track_id> - adiciona a faixa ao  final da playlist atual;
            playlist remove <pos> - remove a faixa na posição pos;
            playlist show - imprime a playlist com cursor marcado por ">"(ou seja, indica a música em execução ou que será executada);
            play - inicia/retoma a reprodução a partir do cursor;
            next - avança (a fila Up Next tem precedência sobre a próxima faixa da playlist);
            prev - retrocede ocursor da playlist;
            enqueue <track_id> - acrescenta a faixa à fila Up Next;
            queue show - imprime o conteúdo da fila Up Next na ordem em que será tocada;
            history - imprime o histórico, do mais recente ao mais antigo;
            smart-shuffle <n> - gera nova playlist de n faixas usando a fila com prioridade;
            save <arquivo> - serializa o estado completo (playlist, fila up next, histórico, cursor) em JSON;
            load <arquivo> - restaura o estado a partir de JSON;
            help - imprime os comandos disponíveis;
            quit - encerra o programa
            """)
        
    def process_cmd(self, line):
        line = line.strip()
        if not line:
            return True
        
        try:
            parts = shlex.split(line)
            
            command = parts[0]
                    
            if command == "quit":
                print("Sistema do MediaPlayer Encerrado!")
                return False
            
            elif command == "help":
                self.help()
            
            elif command == "library":
                if len(parts) < 2:
                    print("Comando incompleto. Use library load <arquivo> ou library list.")
                    return True
                
                subcommand = parts[1]
                if subcommand == "load":
                    if len(parts) == 2:
                        print("Informe o arquivo que deseje que seja carregado.")
                    else:
                        self.player.load_library(parts[2])
                elif subcommand == "list":
                    criterion = "id"
                    if (len(parts) == 4 and parts[2] == "--by"):
                        criterion = parts[3]
                    elif(len(parts) == 3 and parts[2] == "--by"):
                        print("Modo de exibição de lista não informado. Use library list --by <rating | title | artist>")
                    self.player.list_library(criterion)
                elif subcommand == "find":
                    if (len(parts) < 3):
                        print("Prefixo não informado. Use library find <prefixo>.")
                    else:
                        prefixo = " ".join(parts[2:])
                        self.player.find_prefixo(prefixo)
                elif subcommand == "range":
                    if (len(parts) < 4):
                        print("É preciso informar um valor de início e um valor de fim.")
                    else:
                        lo = parts[2]
                        hi = parts[3]
                        self.player.range_library(lo, hi)
                elif subcommand == "stats":
                    if self.player.library_tree:
                        print(f"Nós: {len(self.player.library_tree)} | Altura: {self.player.library_tree.height()} | Altura mínima possível: {math.floor(math.log2(len(self.player.library_tree)))}")
                    else:
                        print("Carregue uma biblioteca de faixas para mostrar os dados.")
                else:
                    print("Comando incorreto. Use library <load 'arquivo' | list | find | range | stats>")
                    
            elif command == "playlist":
                if len(parts) < 2:
                    print("Comando incompleto. Use playlist <new | add | remove | show>")
                    return True
                
                subcommand = parts[1]
                if subcommand == "new":
                    if len(parts) == 2:
                        print("O nome da playlist não foi informado.")
                    else:
                        nome = " ".join(parts[2:])
                        self.player.new_playlist(nome)
                        
                elif subcommand == "add":
                    if len(parts) == 2:   
                        print("O id da faixa a ser adicionada não foi informado.")
                    elif not parts[2].isdigit():
                        print("O id da faixa precisa ser um número inteiro.")
                    else:
                        self.player.playlist_add(int(parts[2]))
                        
                elif subcommand == "remove":
                    if len(parts) == 2:   
                        print("A posição da faixa a ser removida não foi informado.")
                    elif not parts[2].isdigit():
                        print("A posição da faixa precisa ser um número inteiro.")
                    else:
                        self.player.playlist_remove(int(parts[2]))
                
                elif subcommand == "show":
                    self.player.show_playlist()
                    
                else:
                    print("Comando incorreto. Use playlist <new | add | remove | show>")
            
            elif command == "graph":
                if len(parts) < 2:
                    print("Comando incompleto. Use graph seed ou graph show 'track_id'")
                    return True
                
                subcommand = parts[1]
                if subcommand == "seed":
                    self.player.graph_seed()
                
                elif subcommand == "show":
                    if len(parts) == 2:   
                        print("É necessário informar o id da faixa")
                    elif not parts[2].isdigit():
                        print("O id da faixa precisa ser um número inteiro.")
                    else:
                        self.player.graph_show(int(parts[2]))
                    
                    
            elif command == "play":
                self.player.play()
                
            elif command == "next":
                self.player.next()
                
            elif command == "prev":
                self.player.prev()
                
            elif command == "enqueue":
                if len(parts) == 1 or not parts[1].isdigit():
                    print("É preciso adicionar o id da faixa que será adicionada à fila up next.")
                else:
                    self.player.enqueue(int(parts[1]))
            
            elif command == "queue":
                if len(parts) == 2 and parts[1] == 'show':
                    self.player.show_queue()
                else:
                    print("Comando errado/incompleto. Utilize 'queue show'.")
                    
            elif command == "history":
                self.player.show_history()
                
            elif command == "smart-shuffle":
                if len(parts) == 1 or not parts[1].isdigit():
                    print("Comando errado/incompleto. Utilize 'smart-shuffle <n>'.")
                else:
                    self.player.smart_shuffle(int(parts[1]))
                
                
            elif command == "save":
                if len(parts) == 1:
                    print("Comando incompleto. Utilize 'save <arquivo>'.")
                else:
                    self.player.save(parts[1])
                    
            elif command == "load":
                if len(parts) == 1:
                    print("Comando incompleto. Utilize 'load <arquivo>'.")
                else:
                    self.player.load(parts[1])
                    
            elif command == "radio":
                if len(parts) < 3:
                    print("É necessário informar o id de uma faixa e a quantidade de faixas.")
                elif not parts[1].isdigit():
                    print("O id da faixa precisa ser um número inteiro.")
                elif not parts[2].isdigit():
                    print("A quantidade de faixas precisa ser um número inteiro.")
                else:
                    self.player.radio(int(parts[1]), int(parts[2]))
                    
            elif command == "explore":
                if len(parts) == 1:
                    print("É necessário informar o id da faixa que indicará o ponto de partida da busca.")
                elif not parts[1].isdigit():
                    print("O id da faixa precisa ser um número inteiro.")
                else:
                    self.player.explore(int(parts[1]))
                    
            elif command == "bridge":
                if len(parts) < 3:
                    print("É necessário informar os ids de duas faixas.")
                elif not parts[1].isdigit() or not parts[2].isdigit():
                    print("Os ids das faixas precisam ser números inteiros.")
                else:
                    self.player.bridge(int(parts[1]), int(parts[2]))
                    
            elif command == "scenes":
                self.player.scenes()
                    
            else:
                print("Comando não reconhecido. Use 'help' para saber os comandos do MediaPlayer.")
                
            return True
            
        except ValueError as e:
            print(f"Erro no comando: {e}")
            return True
        
            
    def run(self):
        print("MediaPlayer Cli")
        print(90 * "-")
        
        running = True
        while running:
            try:
                cliInput = input("mediap> ")
                running = self.process_cmd(cliInput)
            except KeyboardInterrupt:
                break
                
            