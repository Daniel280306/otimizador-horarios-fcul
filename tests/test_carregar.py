"""Testes do carregador de horários (etapa 2)."""

import json
from pathlib import Path

import pytest

from horarios.carregar import DadosInvalidos, carregar
from horarios.modelo import Aula

EXEMPLO = Path(__file__).parent.parent / "data" / "exemplo_2026_27_s1.json"


def escrever(tmp_path: Path, cadeiras: list[dict]) -> Path:
    """Escreve um JSON de horários mínimo numa pasta temporária e devolve o caminho."""
    p = tmp_path / "horario.json"
    p.write_text(json.dumps({"cadeiras": cadeiras}), encoding="utf-8")
    return p


def cadeira_com_aula(dia="seg", inicio="09:00", fim="10:00", turma_id="X-T1") -> dict:
    """Cadeira 'X' com uma só turma T e uma só aula. Muda um argumento para estragar o caso."""
    return {
        "codigo": "X",
        "nome": "Cadeira de teste",
        "turmas": [
            {"id": turma_id, "tipo": "T",
             "aulas": [{"dia": dia, "inicio": inicio, "fim": fim}]},
        ],
    }


# ---------- caso válido ----------

def test_exemplo_carrega():
    cadeiras = carregar(EXEMPLO)
    assert len(cadeiras) == 5
    assert sum(len(c.turmas) for c in cadeiras) == 15

    gr_t1 = next(t for c in cadeiras for t in c.turmas if t.id == "GR-T1")
    assert gr_t1.cadeira == "GR"
    assert gr_t1.aulas[0].inicio == 570  # 09:30


def test_caso_valido_minimo(tmp_path):
    # Exemplo já feito, para veres o padrão:
    cadeiras = carregar(escrever(tmp_path, [cadeira_com_aula()]))
    assert len(cadeiras) == 1
    assert cadeiras[0].turmas[0].aulas[0] == Aula("seg", 540, 600)


# ---------- casos inválidos: têm de lançar DadosInvalidos ----------

def test_dia_invalido(tmp_path):
    with pytest.raises(DadosInvalidos, match="dia inválido"):
        carregar(escrever(tmp_path, [cadeira_com_aula(dia="sab")]))


def test_inicio_depois_do_fim(tmp_path):
    with pytest.raises(DadosInvalidos, match="depois de acabar"):
        carregar(escrever(tmp_path, [cadeira_com_aula(inicio="11:00", fim="10:00")]))


def test_inicio_igual_ao_fim(tmp_path):
    # Aula de duração zero também é inválida (a condição é inicio >= fim).
    with pytest.raises(DadosInvalidos):
        carregar(escrever(tmp_path, [cadeira_com_aula(inicio="10:00", fim="10:00")]))


def test_id_de_turma_repetido(tmp_path):
    a = cadeira_com_aula(turma_id="REP-T1")
    b = cadeira_com_aula(turma_id="REP-T1")
    b["codigo"] = "Y"  # cadeiras diferentes, mesmo id de turma
    with pytest.raises(DadosInvalidos, match="repetido"):
        carregar(escrever(tmp_path, [a, b]))


# ---------- Aula.sobrepoe ----------

def test_aulas_encostadas_nao_se_sobrepoem():
    a = Aula("seg", 540, 600)  # 09:00–10:00
    b = Aula("seg", 600, 660)  # 10:00–11:00
    assert not a.sobrepoe(b)
    assert not b.sobrepoe(a)


def test_aulas_sobrepostas():
    a = Aula("seg", 540, 600)  # 09:00–10:00
    b = Aula("seg", 570, 660)  # 09:30–11:00
    assert a.sobrepoe(b)
    assert b.sobrepoe(a)


def test_dias_diferentes_nao_se_sobrepoem():
    assert not Aula("seg", 540, 600).sobrepoe(Aula("ter", 540, 600))
