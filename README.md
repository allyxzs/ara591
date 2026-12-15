# ARA 591 · Xadrez & Tabuleiros

![Demonstração do ARA 591](assets/demo.gif)

<p align="center"><img src="assets/logo.svg" width="120" alt="Logo do ARA 591"></p>

> **Aberturas, táticas, partidas e clubes de jogo — na sua mesa, sem sair da máquina.**

O ARA 591 é o agente de xadrez da família ARA 5xx: um tabuleiro de madeira
jogável com relógio de xadrez de verdade (botões que apertam, seta que cai),
acompanhado da súmula das suas partidas, do estudo das aberturas, da evolução
do seu rating informado e da agenda dos clubes. Tudo local e privado: roda só
em `127.0.0.1:5910`, sem rede externa, sem CDN, sem telemetria e sem nenhuma
dependência além da biblioteca padrão do Python.

![Print da interface](assets/print.png)

## O que ele faz

- **Tabuleiro jogável** — clique na peça e depois na casa de destino, como num
  tabuleiro de análise: movimento livre (sem travar em regra de legalidade),
  captura com bandeja de peças capturadas, promoção automática a dama, lista
  de lances em notação, desfazer, virar o tabuleiro e nova partida.
- **Relógio de xadrez** — dois mostradores com botões físicos no topo: jogou,
  o relógio do adversário começa a correr. Ritmos de blitz (3 min) a pensada
  (30 min), pausa e aviso quando a seta cai.
- **Partidas registradas** — vitórias, empates, derrotas, pontos e
  aproveitamento geral, por cor (brancas/pretas) e por abertura; forma
  recente (ex.: `EVDEV`), sequência atual, média de lances e rating médio dos
  adversários.
- **Aberturas estudadas** — domínio de 0 a 5 por abertura (com código ECO e
  linha principal), domínio médio, quantas já estão prontas e a fila de
  revisão (domínio baixo ou revisão há mais de 30 dias).
- **Rating informado** — evolução a partir dos registros que você informa:
  atual, variação, máximo/mínimo, média, ritmo em pontos por mês e tendência.
- **Clubes & encontros** — clubes distintos, próximos encontros a partir da
  data de referência, com horário, local e tipo (rodada, blitz, jogo livre).

## Exemplo conferido (demo)

A demo é determinística e offline, com dados fictícios fixos e data de
referência 2026-12-15:

```console
$ ./bin/ara591 demo
{
  "referencia": "2026-12-15",
  "jogador": "Marina (fictícia)",
  "partidas": {
    "partidas": 6,
    "vitorias": 3,
    "empates": 2,
    "derrotas": 1,
    "pontos": 4.0,
    "aproveitamento_pct": 66.7,
    ...
    "melhor_abertura": "Ruy Lopez",
    "forma_recente": "EVDEV",
    ...
  },
  "aberturas": {
    "total": 4,
    "dominio_medio": 3.5,
    "prontas": 2,
    "a_revisar": 2,
    "fila_revisao": ["Defesa Francesa", "Defesa Siciliana"],
    ...
  },
  "rating": {
    "atual": 1724,
    "variacao": 144,
    "ritmo_por_mes": 28.2,
    "tendencia": "subindo",
    ...
  },
  "clubes": {
    "total_clubes": 2,
    "proximo_encontro": {
      "clube": "Clube Central de Xadrez",
      "data": "2026-12-19",
      "em_dias": 4,
      ...
    }
  }
}
```

![Gráfico da evolução do rating](assets/grafico.svg)

O gráfico acima é gerado pelo próprio código (`./bin/ara591 grafico`),
byte a byte determinístico — o `make check` confere com `diff`.

## Como rodar

Requer Python 3.10+ (só biblioteca padrão).

```bash
./bin/ara591 serve            # tabuleiro em http://127.0.0.1:5910
./bin/ara591 demo             # demonstração offline determinística
./bin/ara591 analisar exemplo/clube.json --hoje 2026-12-15
./bin/ara591 grafico assets/grafico.svg
./bin/ara591 --version
```

Ou pelos atalhos do `Makefile`: `make serve`, `make demo`, `make test`,
`make grafico`, `make assets`, `make check`.

### Seus dados

Monte um JSON como o de [`exemplo/clube.json`](exemplo/clube.json) com as
seções `partidas`, `aberturas`, `rating` e `encontros` (qualquer combinação
serve) e rode `analisar`. Resultados aceitam `vitoria`/`empate`/`derrota`
(ou `1-0`, `1/2-1/2`, `0-1`); cores são `brancas`/`pretas`; datas em
`AAAA-MM-DD`.

## API local

| Rota | Descrição |
| --- | --- |
| `GET /` | tabuleiro jogável com relógio |
| `GET /api/health` | `{"ok": true, "agente": "ara591", "porta": 5910}` |
| `GET /api/demo` | análise completa da demo |
| `POST /api/analisar` | analisa o JSON enviado (sem corpo, usa a demo) |

## Testes

```bash
make check   # unittest + demo + analisar no exemplo + diff do gráfico
```

19 testes cobrindo o núcleo (placar, aproveitamento, aberturas, rating,
clubes), a demo e o gráfico determinísticos, a CLI e o servidor
(health/demo/POST/página/404).

## Privacidade

Suas partidas, rating e agenda de clubes nunca saem da sua máquina: o
servidor escuta apenas em `127.0.0.1`, não há chamadas de rede, contas ou
telemetria. O rating é o que você informa — o agente não consulta nenhuma
federação nem plataforma.

## Licença

MIT © 2026 allyxzs — veja [LICENSE](LICENSE).
