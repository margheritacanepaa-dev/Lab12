import flet as ft
from UI.view import View
from model.model import Model


class Controller:
    def __init__(self, view: View, model: Model):
        self._view = view
        self._model = model

    def handle_grafo(self, e):
        """Callback per il pulsante 'Crea Grafo'."""
        try:
            anno = int(self._view.txt_anno.value)
        except ValueError:
            self._view.show_alert("Inserisci un numero valido per l'anno.")
            return
        if anno < 1950 or anno > 2024:
            self._view.show_alert("Anno fuori intervallo (1950-2024).")
            return

        self._model.build_weighted_graph(anno)                # creo arco orientato
        self._view.lista_visualizzazione_1.controls.clear()
        self._view.lista_visualizzazione_1.controls.append(
            ft.Text(f"Grafo calcolato: {self._model.G.number_of_nodes()} nodi, {self._model.G.number_of_edges()} archi")
        )
        min_p, max_p = self._model.get_edges_weight_min_max()
        if min_p is None:
            self._view.lista_visualizzazione_1.controls.append(ft.Text("Nessuna rotta fino all'anno indicato."))
        else:
            self._view.lista_visualizzazione_1.controls.append(ft.Text(f"Peso min: {min_p:.2f}, Peso max: {max_p:.2f}"))
        self._view.page.update()


    def handle_conta_archi(self, e):
        """Callback per il pulsante 'Conta Archi'."""
        try:
            soglia = float(self._view.txt_soglia.value)
        except ValueError:
            self._view.show_alert("Inserisci un numero valido per la soglia.")
            return

        min_p, max_p = self._model.get_edges_weight_min_max()
        if min_p is None or max_p is None:
            self._view.show_alert("Crea prima il grafo.")
            return
        if soglia < min_p or soglia > max_p:
            self._view.show_alert(f"Soglia fuori dal range: ({min_p:.2f}-{max_p:.2f})")
            return

        minori, maggiori = self._model.count_edges_by_threshold(soglia)
        self._view.lista_visualizzazione_2.controls.clear()
        self._view.lista_visualizzazione_2.controls.append(ft.Text(f"Archi < {soglia}: {minori}, Archi > {soglia}: {maggiori}"))
        self._view.page.update()



    """Implementare la parte di ricerca del cammino minimo"""
    def handle_cammino_minimo(self,e):
        if self._model.G is None:           # controllo se il grafo esiste
            self._view.alert("Devi prima creare il grafo!!!")
            return

        # Leggo e valido la soglia inserita
        try:
            soglia = float(self._view.txt_soglia.value)
        except ValueError:
            self._view.show_alert("Inserisci un numero valido per la soglia!!!")
            return
        min_p, max_p = self._model.get_edges_weight_min_max()
        if min_p is None or soglia < min_p or soglia > max_p:        # deve stare tra il min e il max
            self._view.show_alert(f"Soglia fuori dal range!!!")
            return

        # Se supera i controlli, calcolo il cammino minimo con fz nel model
        cammino = self._model.get_cammino_minimo(soglia)

        self._view.lista_visualizzazione_3.controls.clear()       # aggiorno i risultati nella View
        if not cammino:
            self._view.show_alert(f"Nessun cammino trovato!!")
        else:
            self._view.lista_visualizzazione_3.controls.append(
                ft.Text(f"Cammino minimo:"))

            for i in range(len(cammino) - 1):  # visualizzo tutti i cammini
                u = cammino[i]
                v = cammino[i + 1]
                peso = self._model.G[u][v]["weight"]
                self._view.lista_visualizzazione_3.controls.append(
                    ft.Text(f"{u} -> {v} [peso: {peso:.2f}]"))

        self._view.page.update()

