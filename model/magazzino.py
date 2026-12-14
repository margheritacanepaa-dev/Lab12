from dataclasses import dataclass

@dataclass
class Magazzino:
    id: int
    nome: str
    citta: str
    superficie: int
    capienza: int
    attivo: int

    def __hash__(self):
        return hash(self.id)

    def __str__(self):
        return f"Magazzino {self.id}: {self.nome}"