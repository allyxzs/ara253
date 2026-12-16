# ARA 253 · Listas Coletivas

![Demonstração do ARA 253](assets/demo.gif)

<img src="assets/logo.svg" width="96" alt="Logo do ARA 253">

**Compras, tarefas e desejos em conjunto — sem planilha perdida no grupo.**

O ARA 253 organiza as listas que um grupo divide (a compra da casa, o
mutirão do sábado, os desejos coletivos) e responde o que importa: quanto
já foi feito, o que está aberto, quem está com o quê, o que foi lançado
duas vezes e quanto custa terminar — com rateio igualitário do custo
aberto entre os responsáveis. Tudo roda **na sua máquina**, só com a
biblioteca padrão do Python: nenhuma rede externa, nenhuma conta, nenhum
dado sai daqui.

## O que ele faz

- **Progresso por lista e geral**, com itens ordenados por feito →
  prioridade → votos.
- **Carga por responsável**: abertos, feitos e urgentes de cada pessoa.
- **Duplicados detectados** mesmo com acento/caixa diferentes
  ("Café em grãos" × "cafe em graos").
- **Urgentes**: prioridade alta ainda aberta, na frente.
- **Custo aberto e rateio**: soma do que falta comprar e divisão em
  centavos exatos entre os responsáveis (a diferença nunca passa de
  1 centavo).
- **Segredos mascarados**: token/senha/e-mail que aparecer num título
  nunca é ecoado por inteiro (`••••`).

## Demonstração (saída real, conferida)

`./bin/ara253 demo` roda offline com dados fictícios fixos
(referência 2026-12-16) e produz, entre outros campos:

```json
{
  "total": 10,
  "feitos": 3,
  "abertos": 7,
  "progresso_pct": 30.0,
  "custo_aberto": "R$ 2.364,80",
  "duplicados": [
    {"titulo": "cafe em graos 1 kg", "ocorrencias": 2, "listas": ["Mercado da casa"]}
  ]
}
```

São 3 listas (Mercado da casa 1/4, Mutirão do sábado 1/3, Desejos do
grupo 1/3), 4 responsáveis e rateio de R$ 591,20 por pessoa sobre o
custo aberto.

![Interface do ARA 253: colunas teal/lima com responsáveis e progresso](assets/print.png)

![Gráfico de progresso por lista](assets/grafico.svg)

## Como rodar

Requer Python 3.10+ (zero dependências).

```bash
./bin/ara253 demo                          # demonstração offline (JSON)
./bin/ara253 analisar exemplo/listas.json  # suas listas
./bin/ara253 grafico assets/grafico.svg    # gráfico SVG determinístico
./bin/ara253 serve                         # interface em http://127.0.0.1:2530
make check                                 # testes + gráfico byte a byte
```

Na interface web (dashboard escuro teal/lima, colunas por lista), clique
num item para marcar feito e veja o progresso recalcular; as pílulas
filtram compras/tarefas/desejos e a caixa de análise aceita o seu JSON.

## Formato de entrada

```json
{"itens": [
  {"lista": "Mercado da casa", "titulo": "Café em grãos 1 kg",
   "responsavel": "Lia", "tipo": "compra", "quantidade": 2,
   "preco_centavos": 4290, "prioridade": "alta", "feito": false, "votos": 4}
]}
```

`tipo` ∈ `compra|tarefa|desejo`, `prioridade` ∈ `alta|media|baixa`;
preços sempre em centavos inteiros, para o rateio fechar exato.

## API local

| Rota | O que devolve |
|---|---|
| `GET /` | interface web |
| `GET /api/health` | `{"ok": true, "agente": "ara253", "porta": 2530}` |
| `GET /api/demo` | relatório da demonstração |
| `POST /api/analisar` | relatório das suas listas (JSON no corpo) |

## Testes

```bash
python3 -m unittest discover -s tests -v
```

18 testes cobrem núcleo (progresso, duplicados, rateio, urgentes,
mascaramento, validação), demo/gráfico determinísticos e o servidor
(health, demo, POST, página, erro 400).

## Privacidade

Servidor só em `127.0.0.1:2530`, sem CDN, sem telemetria, sem rede
externa. Os nomes da demonstração são fictícios. Segredos na entrada são
mascarados na saída.

## Licença

MIT © 2026 allyxzs — veja [LICENSE](LICENSE).
