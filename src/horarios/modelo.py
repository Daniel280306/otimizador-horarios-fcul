from dataclasses import dataclass

DIAS = ("seg", "ter", "qua", "qui", "sex")
TIPOS = ("T", "TP", "PL")

def para_minutos(hhmm: str) -> int:
    """'09:30' -> 570"""
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)

@dataclass(frozen=True)
class Aula:
    dia: str
    inicio: int  # minutos desde 00:00
    fim: int

    def sobrepoe(self, outra: "Aula") -> bool:
        if self.dia != outra.dia:
            return False
        return self.inicio < outra.fim and outra.inicio < self.fim

@dataclass(frozen=True)
class Turma:
    id: str                    # "GR-TP1"
    cadeira: str               # "GR" (o código, não o objeto Cadeira)
    tipo: str                  # "T", "TP" ou "PL"
    aulas: tuple[Aula, ...]    # uma ou mais aulas por semana

@dataclass(frozen=True)
class Cadeira:
    codigo: str                  # "GR"
    nome: str                    # "Grafos e Redes"
    turmas: tuple[Turma, ...]    # todas as turmas, de todos os tipos