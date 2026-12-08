# Busca de carros

Busca de carro **blindado** para o Pedro em São Paulo: anúncios, procedência do vendedor, km, FIPE e blindagem, e comparação com alternativas (carro zero blindado, serviço de carro blindado com chofer).

> Situação em 08/12/2026: primeira rodada feita. **Comece pela [análise de 08/12](relatorios/2026-12-08-analise.md)** ou pelo painel no Claude: https://claude.ai/artifact/T2uBTybhoSYhyee6BR2Nex

## Critérios atuais ([`criterios.json`](criterios.json))
- Orçamento até **R$ 490 mil** (= Zeekr 7X Premium R$ 378 mil + blindagem de SUV ~R$ 110 mil)
- Blindado nível III-A, em SP, ano 2020 ou mais novo, até 70 mil km
- Boa aceleração: 0–100 km/h de fábrica até ~5,5 s
- Marcas preferidas: BMW > Porsche > Mercedes. Novos considerados: Zeekr 7X, Audi Q5 e A5

## Uso previsto
3 trajetos curtos por dia (6 km ida, 6 km volta, ~1 km à noite), mais 1 a 2 extras curtos e 1 viagem ao aeroporto por mês (~400 km/mês). Trajetos curtos com motor frio favorecem **híbrido plug-in ou elétrico**.

## Como rodar a busca
```bash
python3 busca.py
```
- Lê as páginas públicas de busca do Napista (uma por modelo, com pausa entre elas), filtra pelos critérios, abre cada finalista e grava:
  - `dados/AAAA-MM-DD/anuncios.json` e `finalistas.json`
  - `relatorios/AAAA-MM-DD-auto.md`: tabela com FIPE e alertas automáticos (motor modificado, blindadora não informada, versão inconsistente com a FIPE, menção a leilão ou sinistro)
- Rede necessária: `napista.com.br`.

Para atualizar o painel no Claude: `python3 painel.py` gera `painel/finalistas.json` (junta a busca com a avaliação manual de `avaliacao.json`), que é enviado ao painel como novo anexo. A página do painel fica em `painel/index.html`.

## Limites conhecidos
- Webmotors, OLX e CarroSP bloqueiam acesso automático (verificação anti-robô). Esses links são abertos manualmente.
- Instagram exige login: os links vistos lá entram aqui manualmente para análise.
- O 0–100 é aproximado, de fábrica e sem blindagem (a blindagem acrescenta ~0,3–0,5 s).
- Reputação do vendedor: Reclame Aqui e Google, conferindo pelo CNPJ.

## Antes de fechar qualquer carro
Ver o checklist no fim da [análise](relatorios/2026-12-08-analise.md): laudo cautelar, certificado de blindagem do Exército, blindadora e garantia, idade dos vidros, revisões na concessionária, saúde da bateria (híbrido e elétrico), nenhuma modificação de motor e CNPJ do vendedor.
