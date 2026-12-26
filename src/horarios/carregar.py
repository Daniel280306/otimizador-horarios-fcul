"""Leitura do JSON de horários para objetos do modelo (Cadeira, Turma, Aula)."""

import json
from pathlib import Path

from horarios.modelo import DIAS, TIPOS, Aula, Cadeira, Turma, para_minutos


class DadosInvalidos(ValueError):
    """O ficheiro de horários tem dados que não fazem sentido."""


def _ler_aula(a: dict, turma_id: str) -> Aula:
    if a["dia"] not in DIAS:
        raise DadosInvalidos(f"{turma_id}: dia inválido '{a['dia']}' (esperado um de {DIAS})")
    aula = Aula(
        dia=a["dia"],
        inicio=para_minutos(a["inicio"]),
        fim=para_minutos(a["fim"]),
    )
    if aula.inicio >= aula.fim:
        raise DadosInvalidos(f"{turma_id}: aula começa ({a['inicio']}) depois de acabar ({a['fim']})")
    return aula


def _ler_turma(t: dict, codigo_cadeira: str) -> Turma:
    turma_id = t["id"]
    if t["tipo"] not in TIPOS:
        raise DadosInvalidos(f"{turma_id}: tipo inválido '{t['tipo']}' (esperado um de {TIPOS})")
    if not t["aulas"]:
        raise DadosInvalidos(f"{turma_id}: turma sem aulas")
    # O JSON não repete o código da cadeira em cada turma:
    # vem da cadeira-mãe, por isso é passado como argumento.
    return Turma(
        id=turma_id,
        cadeira=codigo_cadeira,
        tipo=t["tipo"],
        aulas=tuple(_ler_aula(a, turma_id) for a in t["aulas"]),
    )


def _ler_cadeira(c: dict) -> Cadeira:
    return Cadeira(
        codigo=c["codigo"],
        nome=c["nome"],
        turmas=tuple(_ler_turma(t, c["codigo"]) for t in c["turmas"]),
    )


def carregar(caminho: str | Path) -> list[Cadeira]:
    """Lê o ficheiro JSON, valida-o e devolve a lista de cadeiras."""
    with open(caminho, encoding="utf-8") as f:
        dados = json.load(f)
    cadeiras = [_ler_cadeira(c) for c in dados["cadeiras"]]

    vistos: set[str] = set()
    for cadeira in cadeiras:
        for turma in cadeira.turmas:
            if turma.id in vistos:
                raise DadosInvalidos(f"id de turma repetido: '{turma.id}'")
            vistos.add(turma.id)
    return cadeiras
