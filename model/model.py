import networkx as nx
from database.dao import DAO

class Model:
    def __init__(self):
        """Definire le strutture dati utili"""
        self.G = nx.Graph()     # creo grafo non orientato e pesato
        self._lista_magazzini = []
        self._dizionario_magazzini = {}       # id: oggetto magazzino equivalente



    def build_weighted_graph(self, year:int):
        """
        Costruisce il grafo pesato dei magazzini considerando solo le rotte con campo `anno` <= year passato
        come argomento.
        Il peso del grafo è dato dal prodotto "distanza * fattore_strada"
        """
        self.G.clear()

        self._lista_magazzini = DAO().get_magazzini()       # recupero i magazzini dal DAO
        for m in self._lista_magazzini:
            self._dizionario_magazzini[m.id] = m

        rotte = DAO().get_rotte_fino_anno(year)     # recupero le rotte fino ad anno indicato

        # Creo un dizionario per i fattori moltiplicativi in base al tipo di strada
        fattori_strada = {
            "autostrada": 1.0,
            "statale": 1.5,
            "sterrata": 2.0,
        }

        for rotta in rotte:
            magazzino1 = self._dizionario_magazzini.get(rotta.id_magazzino1)        # prendo i magazzini coinvolti
            magazzino2 = self._dizionario_magazzini.get(rotta.id_magazzino2)

            # Aggiungo i nodi solo se esistono entrambi i magazzini collegati in questa rotta
            if magazzino1 is not None and magazzino2 is not None:
                self.G.add_node(magazzino1)
                self.G.add_node(magazzino2)

                # li collego con un arco pesato
                fattore = fattori_strada.get(rotta.tipo_strada)           # prendo il fattore con il tipo di strada di questa rotta
                if fattore is not None:
                    peso = float(rotta.distanza) * fattore
                    self.G.add_edge(magazzino1, magazzino2, weight=peso)



    # Fz per prendere il peso max e min tra gli archi del grafo
    def get_edges_weight_min_max(self):
        """
        Restituisce min e max peso degli archi nel grafo
        :return: il peso minimo degli archi nel grafo
        :return: il peso massimo degli archi nel grafo
        """
        if self.G.number_of_edges() == 0:         # Se il grafo non ha archi, restituisco None per entrambi
            return None, None

        pesi = []
        for (u, v, data) in self.G.edges(data=True):      # scorro i nodi e i dati associati ad un arco
            pesi.append(data["weight"])        # aggiungo ad una lista il valore del peso

        peso_min = min(pesi)          # calcolo minimo e massimo della lista
        peso_max = max(pesi)
        return peso_min, peso_max


    # Fz per contare gli archi > o < della soglia  (confrontando il peso)
    def count_edges_by_threshold(self, soglia):
        """
        Conta il numero di archi con peso < soglia e > soglia
        :param soglia: soglia da considerare nel conteggio degli archi
        :return minori: archi con peso < soglia
        :return maggiori: archi con peso > soglia
        """
        minori = 0
        maggiori = 0

        for (u, v, data) in self.G.edges(data=True):     # scorro i nodi e i dati di un arco
            peso = data["weight"]
            if peso < soglia:
                minori += 1
            elif peso > soglia:
                maggiori += 1
        return minori, maggiori



    """Implementare la parte di ricerca del cammino minimo"""
    # Fz per la ricerca del cammino minimo (lista di magazzini), data una soglia: trova il percorso con peso tot minimo tra tutte
    #             le combinazioni, rispnettando i vincoli
    # In questo caso decido di usare la tecnica ricorsiva, per cui chiamo solo quella fz in get_cammino_minimo
    def get_cammino_minimo(self, soglia):
        return self.cammino_minimo_ricorsivo(soglia)
        # return self.cammino_minimo_networkx(soglia)


    # Fz che cerca il cammino minimo con le funzioni di Networkx, in particolare uso "dijkstra"
    def cammino_minimo_networkx(self, soglia):
    # Creo un grafo temporaneo solo con gli archi > soglia, cosi dijkstra valuta solo strade valide e non si modifica il grafo originale
        grafo_filtrato = nx.Graph()
        grafo_filtrato.add_nodes_from(self.G.nodes())           # uso i nodi del grafo iniziale
        for u, v, data in self.G.edges(data=True):
            if data["weight"] > soglia:
                grafo_filtrato.add_edge(u, v, weight=data["weight"]) # prima di aggiungere un arco controllo se peso >soglia

        miglior_percorso = []
        peso_minimo = float("inf")      # lo inizializzo a infinito

        for nodo_sorgente in grafo_filtrato.nodes():
            distanze, percorsi = nx.single_source_dijkstra(grafo_filtrato, source=nodo_sorgente, weight="weight")
            #  Nella fz di dijkstra non metto il nodo target, così calcola i cammini minimi verso tutti i nodi raggiungibili
            #  Restituisce due dizionari: (distanze, percorsi) come chiavi hanno i nodi, e valori la somma dei pesi (per distanze)
            #         e la lista ordinata dei nodi attraversati (per percorsi)

            for destinazione, percorso in percorsi.items():
                if len(percorso) >= 3:                        # deve avere almeno 3 nodi
                    peso_totale = distanze[destinazione]
                    if peso_totale < peso_minimo:
                        peso_minimo = peso_totale
                        miglior_percorso = percorso
        return miglior_percorso



    # Fz che cerca il cammino minimo con un metodo ricorsivo
    def cammino_minimo_ricorsivo(self, soglia):
        self._miglior_percorso = []
        self._peso_minimo = float("inf")        # inizializzo a infinito

        # Faccio la ricorsione da ogni nodo del grafo, cosi per ognuno si valutano i percorsi minimi
        for nodo_partenza in self.G.nodes():
            self.ricorsione(
                parziale=[nodo_partenza],      # lista nodi visitati fino ad ora, inizialimente c'è solo quello di partenza
                peso_corrente=0.0,          # somma dei pesi degli archi percorsi finora
                soglia=soglia,
            )
        return self._miglior_percorso


    def ricorsione(self, parziale, peso_corrente, soglia):
        # Condizione di terminazione: se il peso che passo ha già superato il peso minimo trovato finora, interrompo
        if peso_corrente >= self._peso_minimo:
            return

        # Se il peso è minore di quello che abbiamo trovato finora, allora salvo i nuovi valori e avanzo
        if len(parziale) >= 3:                 # controllo che abbia almeno 3 nodi
            self._peso_minimo = peso_corrente            # salvo il nuovo peso record e una copia della lista
            self._miglior_percorso = parziale.copy

        ultimo_nodo = parziale[-1]
        for vicino in self.G.neighbors(ultimo_nodo):
        # Controllo tutti i vicini dell'ultimo, e se rispettano la soglia esploro anche quelli (richiamando la ricorsione)
            if vicino not in parziale:
                peso_arco = self.G[ultimo_nodo][vicino]["weight"]
                if peso_arco > soglia:
                    parziale.append(vicino)
                    self.ricorsione(parziale, (peso_corrente + peso_arco), soglia)
                    parziale.pop()
