"""Modelo CP-SAT básico: uma turma por tipo em cada cadeira, sem sobreposições (sem objetivo)."""

import sys
from collections import defaultdict
from itertools import combinations
from pathlib import Path

from ortools.sat.python import cp_model

from horarios.carregar import carregar
from horarios.modelo import Cadeira, Turma

EXEMPLO = Path(__file__).resolve().parents[2] / "data" / "exemplo_2026_27_s1.json"


def _turmas_chocam(a: Turma, b: Turma) -> bool:
    """True se alguma aula de `a` se sobrepõe a alguma aula de `b`."""
    return any(aa.sobrepoe(ab) for aa in a.aulas for ab in b.aulas)


def resolver(cadeiras: list[Cadeira]) -> list[Turma] | None:
    """Devolve as turmas escolhidas, ou None se não houver horário sem sobreposições."""
    modelo = cp_model.CpModel()
    turmas = [t for c in cadeiras for t in c.turmas]

    # 1 = o aluno fica nesta turma
    x = {t.id: modelo.new_bool_var(t.id) for t in turmas}

    # Exatamente uma turma por (cadeira, tipo)
    grupos = defaultdict(list)
    for t in turmas:
        grupos[(t.cadeira, t.tipo)].append(x[t.id])
    for variaveis in grupos.values():
        modelo.add_exactly_one(variaveis)

    # Turmas que chocam não podem ser escolhidas as duas
    for a, b in combinations(turmas, 2):
        if _turmas_chocam(a, b):
            modelo.add(x[a.id] + x[b.id] <= 1)

    solver = cp_model.CpSolver()
    estado = solver.solve(modelo)
    if estado not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return None
    return [t for t in turmas if solver.value(x[t.id]) == 1]


def _hhmm(minutos: int) -> str:
    return f"{minutos // 60:02d}:{minutos % 60:02d}"


if __name__ == "__main__":
    caminho = sys.argv[1] if len(sys.argv) > 1 else EXEMPLO
    escolhidas = resolver(carregar(caminho))
    if escolhidas is None:
        print("Não há horário possível sem sobreposições.")
        sys.exit(1)
    for t in escolhidas:
        aulas = ", ".join(f"{a.dia} {_hhmm(a.inicio)}–{_hhmm(a.fim)}" for a in t.aulas)
        print(f"{t.id:<8} {aulas}")
