# Otimizador de Horários FCUL

Ferramenta em Python que monta automaticamente o melhor horário semanal possível para um aluno da Faculdade de Ciências da Universidade de Lisboa, com base nas cadeiras em que está inscrito e nas turmas disponíveis.

## O problema

Cada cadeira tem vários tipos de aula (teórica **T**, teórico-prática **TP** e prática-laboratorial **PL**), e cada tipo tem várias turmas em horários diferentes. Todos os semestres o aluno tem de escolher **exatamente uma turma de cada tipo, em cada cadeira**, sem que nenhuma aula se sobreponha a outra.

Com 5 cadeiras e várias turmas por tipo, o número de combinações cresce depressa e fazer isto à mão é lento e dado a erros. Além disso, entre os horários válidos há uns bem melhores do que outros.

**Exemplo:** as 5 cadeiras do 1.º semestre de 2026/27:
- Grafos e Redes
- Introdução à Investigação Operacional
- Laboratório de Estatística I
- Planeamento e Gestão de Projeto
- Construção de Sistemas de Software

## Objetivos de otimização

Entre todos os horários válidos, o programa procura o que melhor cumpre as preferências do aluno:

- **Menos buracos**: minimizar o tempo morto entre aulas no mesmo dia
- **Mais dias livres**: concentrar as aulas no menor número de dias
- **Evitar aulas cedo**: penalizar aulas antes das 9h

Cada objetivo tem um **peso configurável**, para que cada aluno defina o que é mais importante para si.

## Abordagem

O problema é modelado como um **problema de satisfação de restrições com otimização** e resolvido com o solver **CP-SAT** do [Google OR-Tools](https://developers.google.com/optimization).

- **Variáveis:** uma variável booleana por turma ("escolho esta turma ou não")
- **Restrições:** exatamente uma turma por tipo por cadeira, e nenhum par de turmas escolhidas com sobreposição horária
- **Função objetivo:** soma ponderada das penalizações (buracos, dias com aulas, aulas cedo)

Para avaliar a qualidade da solução ótima, vai ser comparada com uma heurística gulosa.

## Tecnologias

Python 3.11+ · OR-Tools (CP-SAT) · pytest · GitHub Actions · matplotlib · Streamlit

## Estado

🚧 Em construção

- [x] 1. Estrutura do projeto e descrição do problema
- [x] 2. Modelo de dados (cadeiras, turmas, horários em JSON) e validação
- [ ] 3. Modelo CP-SAT básico (restrições sem otimização)
- [ ] 4. Função objetivo com pesos configuráveis
- [ ] 5. Testes automáticos (pytest) e integração contínua (GitHub Actions)
- [ ] 6. Visualização do horário em grelha semanal
- [ ] 7. Interface web com Streamlit
- [ ] 8. Comparação com abordagem gulosa (tempo e qualidade)
- [ ] 9. Documentação final e resultados

## Como correr

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest
```

## Autor

Daniel Santos, estudante de Tecnologias de Informação na FCUL, com minor em Estatística e Investigação Operacional.
