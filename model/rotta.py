from dataclasses import dataclass
from datetime import time

@dataclass
class Rotta:
    id: int
    id_magazzino1: int
    id_magazzino2: int
    distanza: float
    tipo_strada: str
    durata: time
    anno: int

    def __hash__(self):
        return hash(self.id)

    def __str__(self):
        return f"Tratta {self.id}: {self.id_magazzino1}-{self.id_magazzino2}"