"""Custo total de 5 anos (dez/2026 a dez/2031) dos principais candidatos.

TODAS as premissas estão em PREMISSAS e em cada carro, para ajustar. Valores em R$.
Onde não há cotação, é estimativa — marcada como tal no relatório.
Uso: python3 custo5anos.py  -> imprime a tabela e grava relatorios/custo-5-anos.md
"""
import os

ANOS = 5
KM_ANO = 5000           # ~400 km/mês pelo uso descrito
IPVA = 0.04             # SP: 4% do valor venal (FIPE) por ano
GASOLINA = 6.50         # R$/litro
KWH = 1.00              # R$/kWh carregando em casa

# Cada carro: preço, depreciação anual, seguro (% do valor/ano), revisões/ano, desgaste/ano,
# consumo e reserva para itens que podem quebrar fora da garantia nos 5 anos.
CARROS = [
    dict(nome='Porsche Cayenne E-Hybrid 2020 (Elicar)', preco=358_000, deprec=[0.10] * 5, seguro=0.05,
         revisao=6_000, desgaste=5_000, energia=lambda: KM_ANO * 0.6 * 0.30 * KWH + KM_ANO * 0.4 / 9 * GASOLINA,
         reserva=45_000, reserva_motivo='garantia da bateria de alta tensão (8 anos) vence em 2028; suspensão a ar; vidros blindados de data desconhecida'),
    dict(nome='Porsche Macan S 2022 (Mônaco)', preco=429_900, deprec=[0.09] * 5, seguro=0.05,
         revisao=6_000, desgaste=5_000, energia=lambda: KM_ANO / 6.5 * GASOLINA,
         reserva=20_000, reserva_motivo='carro mais novo; blindagem refeita em 2025 com garantia até 2030'),
    dict(nome='BMW X4 M Competition 2020 (Elicar)', preco=380_000, deprec=[0.11] * 5, seguro=0.06,
         revisao=6_500, desgaste=6_000, energia=lambda: KM_ANO / 6 * GASOLINA,
         reserva=35_000, reserva_motivo='motor S58 de alta performance sofrendo com trajetos curtos a frio; data da blindagem desconhecida'),
    dict(nome='BMW X3 M Competition 2021 (São Caetano)', preco=429_000, deprec=[0.11] * 5, seguro=0.06,
         revisao=6_500, desgaste=6_000, energia=lambda: KM_ANO / 6 * GASOLINA,
         reserva=35_000, reserva_motivo='mesmo motor S58; blindadora não informada'),
    dict(nome='BMW X4 M40i 2020 (MJ Cars)', preco=348_800, deprec=[0.10] * 5, seguro=0.05,
         revisao=5_000, desgaste=5_000, energia=lambda: KM_ANO / 7 * GASOLINA,
         reserva=25_000, reserva_motivo='motor B58, robusto; blindadora não informada'),
    dict(nome='Zeekr 7X Premium 0 km + blindagem nova', preco=378_000 + 110_000,
         deprec=None, seguro=0.05, revisao=2_000, desgaste=3_000, energia=lambda: KM_ANO * 0.22 * KWH,
         reserva=5_000, reserva_motivo='garantia de 6 anos (bateria 8) cobre todo o período'),
]


def valor_ano_a_ano(c):
    """Valor de mercado no início de cada ano e no fim do período."""
    if c['deprec'] is None:  # Zeekr: carro e blindagem depreciam separado
        carro, blind = 378_000, 110_000
        vals = []
        for ano in range(ANOS + 1):
            vals.append(carro + blind)
            carro *= 0.82 if ano == 0 else 0.88   # marca nova no Brasil: 1º ano pesado
            blind *= 0.55 if ano == 0 else 0.85   # blindagem nova perde ~metade ao sair
        return vals
    vals = [c['preco']]
    for d in c['deprec']:
        vals.append(vals[-1] * (1 - d))
    return vals


def custo(c):
    vals = valor_ano_a_ano(c)
    deprec = vals[0] - vals[-1]
    ipva = sum(v * IPVA for v in vals[:ANOS])
    seguro = sum(v * c['seguro'] for v in vals[:ANOS])
    rev = c['revisao'] * ANOS
    desg = c['desgaste'] * ANOS
    ener = c['energia']() * ANOS
    total = deprec + ipva + seguro + rev + desg + ener + c['reserva']
    return dict(nome=c['nome'], preco=c['preco'], revenda=vals[-1], deprec=deprec, ipva=ipva, seguro=seguro,
                revisoes=rev, desgaste=desg, energia=ener, reserva=c['reserva'], total=total, mes=total / (ANOS * 12),
                motivo=c['reserva_motivo'])


def br(v):
    return 'R$ ' + format(round(v / 1000), ',').replace(',', '.') + ' mil'


def main():
    res = sorted((custo(c) for c in CARROS), key=lambda r: r['total'])
    L = ['# Custo total em 5 anos (dez/2026 a dez/2031)', '',
         f"Uso considerado: {format(KM_ANO, ',').replace(',', '.')} km/ano. IPVA de SP {IPVA:.0%} sobre o valor de mercado de cada ano. Gasolina R$ {str(GASOLINA).replace('.', ',')}0/l; energia em casa R$ {str(KWH).replace('.', ',')}0/kWh.",
         '**Estimativas**: depreciação, seguro (5–6% do valor por ano; o mercado cita 5% a 12% para blindados), revisões, desgaste e reserva. Trocar por cotações reais assim que houver.', '',
         '| Carro | Compra | Revenda estimada | Depreciação | IPVA | Seguro | Revisões | Desgaste | Energia | Reserva p/ riscos | **Total 5 anos** | **Por mês** |',
         '|---|---|---|---|---|---|---|---|---|---|---|---|']
    for r in res:
        L.append(f"| {r['nome']} | {br(r['preco'])} | {br(r['revenda'])} | {br(r['deprec'])} | {br(r['ipva'])} | {br(r['seguro'])} | "
                 f"{br(r['revisoes'])} | {br(r['desgaste'])} | {br(r['energia'])} | {br(r['reserva'])} | **{br(r['total'])}** | **R$ {format(round(r['mes'], -2), ',.0f').replace(',', '.')}** |")
    L += ['', '## Por que cada reserva', ''] + [f"- **{r['nome']}**: {r['motivo']}." for r in res]
    L += ['', 'Não inclui o rendimento que o dinheiro teria aplicado (custo de oportunidade). Com ~10% ao ano líquido, '
          'cada R$ 100 mil a mais na compra custa ~R$ 50 mil em 5 anos.']
    txt = '\n'.join(L) + '\n'
    os.makedirs('relatorios', exist_ok=True)
    open(os.path.join('relatorios', 'custo-5-anos.md'), 'w', encoding='utf-8').write(txt)
    print(txt)


if __name__ == '__main__':
    main()
