from database.DB_connect import DBConnect
from model.magazzino import Magazzino
from model.rotta import Rotta

class DAO:
    """
    Implementare tutte le funzioni necessarie a interrogare il database.
    """
    # TODO
    # Recupera tutti i magazzini
    def get_magazzini(self):
        conn = DBConnect.get_connection()
        try:
            cursor = conn.cursor(dictionary=True)
            try:
                cursor.execute("SELECT id, nome, citta, superficie, capienza, attivo FROM magazzino")
                result = []
                for row in cursor:
                    magazzino = Magazzino(**row)   # oggetto di tipo magazzino
                    result.append(magazzino)
                return result
            except Exception as e:
                print(f"Errore durante il recupero dei magazzini: {e}")
                return []
            finally:
                cursor.close()
        finally:
            conn.close()


    # Fz per leggere le rotte dalla tabella per costruire il grafo; le filtro fino all'anno selezionato (anno <= anno_max)
    def get_rotte_fino_anno(self, anno):
        conn = DBConnect.get_connection()
        try:
            cursor = conn.cursor(dictionary=True)
            try:
                # Seleziono solo le rotte fino all'anno indicato (con %s)
                query = """
                    SELECT id, id_magazzino1, id_magazzino2, distanza, tipo_strada, durata, anno
                    FROM rotta
                    WHERE anno <= %s
                """
                cursor.execute(query, (anno,))
                result = []
                for row in cursor:
                    rotta = Rotta(**row)
                    result.append(rotta)
                return result
            except Exception as e:
                print(f"Errore durante il recupero delle rotte: {e}")
                return []
            finally:
                cursor.close()
        finally:
            conn.close()

