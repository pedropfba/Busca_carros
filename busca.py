"""Busca de carros blindados no Napista (páginas públicas).

Lê criterios.json, abre a página pública de busca de cada modelo, filtra por
orçamento, ano, km e aceleração (0-100 aproximado de fábrica, sem blindagem),
abre a página de cada finalista para pegar FIPE, blindadora e descrição, e grava:

  dados/AAAA-MM-DD/anuncios.json   todos os anúncios blindados encontrados
  dados/AAAA-MM-DD/finalistas.json finalistas com detalhes
  relatorios/AAAA-MM-DD-auto.md     tabela dos finalistas com alertas automáticos

Uso: python3 busca.py
Usa só páginas públicas, uma requisição por vez, com pausa entre elas.
"""
import datetime as dt, json, os, re, subprocess, time

AQUI = os.path.dirname(os.path.abspath(__file__))
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130 Safari/537.36'
HOJE = dt.date.today().isoformat()
PAUSA = 2.0  # segundos entre requisições


def pagina(url):
    time.sleep(PAUSA)
    html = subprocess.run(['curl', '-s', '-m', '40', '-L', '-A', UA, url], capture_output=True, text=True).stdout
    m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', html, re.S)
    return json.loads(m.group(1))['props']['pageProps'] if m else {}


def zero_a_cem(versao, tabela):
    v = versao.lower()
    # "Macan 2.0 Turbo" e "Macan T" são o Macan de entrada (2.0 turbo, ~6,3 s), não o Macan Turbo.
    if re.search(r'macan (t )?2\.0', v):
        return 6.3
    for padrao, t in tabela:
        if re.search(padrao, v):
            return t
    return None


ALERTAS = [
    (r'(?i)stage ?[12]|remap|downpipe|reprogram', 'motor modificado (remap/downpipe): perde garantia, mais desgaste'),
    (r'(?i)leil[aã]o|sinistr|recuperad', 'menção a leilão/sinistro'),
]


def alertas(oferta, det):
    out = []
    desc = (det.get('description') or '')
    for padrao, msg in ALERTAS:
        if re.search(padrao, desc):
            out.append(msg)
    modelo = oferta['modelName'].lower()
    outros = {'x3': 'x4', 'x4': 'x3'}
    if modelo in outros and re.search(rf'(?i)\b{outros[modelo]}\b', desc):
        out.append(f'anúncio de {modelo.upper()} mas a descrição cita {outros[modelo].upper()}')
    fipe = det.get('fipe')
    if fipe and oferta['price'] > 1.6 * fipe:
        out.append('preço muito acima da FIPE informada: versão pode estar errada')
    if not re.search(r'(?i)leandrini|autostar|carbon|rino|vrz|inbra|avallon|tecno|o\'?gara|nasha|blindex|safe|tecbril|bss|armor|truffi|prime|quattro|r1', desc):
        out.append('blindadora não informada')
    return out


def main():
    crit = json.load(open(os.path.join(AQUI, 'criterios.json'), encoding='utf-8'))
    pasta = os.path.join(AQUI, 'dados', HOJE)
    os.makedirs(pasta, exist_ok=True)

    anuncios = {}
    for slug in crit['buscas_napista']:
        sr = pagina(f'https://napista.com.br/busca/{slug}').get('searchResult', {})
        for o in sr.get('offers', []):
            o.pop('photos', None)
            o['_busca'] = slug
            anuncios[o['id']] = o
        print(f"{slug}: {sr.get('offersTotal')} anúncios")
    json.dump(list(anuncios.values()), open(os.path.join(pasta, 'anuncios.json'), 'w', encoding='utf-8'), ensure_ascii=False)

    finalistas = []
    for o in anuncios.values():
        z = zero_a_cem(o['versionName'], crit['zero_a_cem_aprox'])
        if (o['price'] <= crit['orcamento_max'] and o['modelYear'] >= crit['ano_min']
                and o['mileage'] <= crit['km_max'] and z and z <= crit['zero_a_cem_max']):
            pp = pagina(f"https://napista.com.br/anuncios/{o['id']}").get('offer', {})
            det = {
                'fipe': (pp.get('pricingDetails') or {}).get('fipePrice'),
                'description': (pp.get('offer') or {}).get('description', ''),
                'cor': ((pp.get('offer') or {}).get('color') or {}).get('name'),
                'selos': [b.get('name') for b in (pp.get('offer') or {}).get('badges', [])],
            }
            finalistas.append({**o, 'zero_a_cem': z, 'detalhes': det, 'alertas': alertas(o, det),
                               'link': f"https://napista.com.br/anuncios/{o['id']}"})
    finalistas.sort(key=lambda f: (len(f['alertas']), f['zero_a_cem'], f['price']))
    json.dump(finalistas, open(os.path.join(pasta, 'finalistas.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    linhas = [f"# Busca automática: {HOJE}", '',
              f"{len(anuncios)} anúncios blindados lidos; {len(finalistas)} passam nos critérios de `criterios.json`.", '',
              '| Carro | Ano | Km | Preço | FIPE | 0–100* | Vendedor | Alertas |', '|---|---|---|---|---|---|---|---|']
    n = lambda v: format(int(v), ',').replace(',', '.')
    for f in finalistas:
        fipe = f['detalhes']['fipe']
        dif = f" ({(f['price'] / fipe - 1):+.0%})" if fipe else ''
        linhas.append(f"| [{f['versionName']}]({f['link']}) | {f['modelYear']} | {n(f['mileage'])} | R$ {n(f['price'])}{dif} | "
                      f"{'R$ ' + n(fipe) if fipe else '—'} | {str(f['zero_a_cem']).replace('.', ',')} s | {f['seller']} ({f['location']['city']}) | "
                      f"{'; '.join(f['alertas']) or '—'} |")
    linhas += ['', '*0–100 aproximado de fábrica, sem blindagem (a blindagem acrescenta ~0,3–0,5 s).']
    os.makedirs(os.path.join(AQUI, 'relatorios'), exist_ok=True)
    open(os.path.join(AQUI, 'relatorios', f'{HOJE}-auto.md'), 'w', encoding='utf-8').write('\n'.join(linhas) + '\n')
    print(f"{len(finalistas)} finalistas -> relatorios/{HOJE}-auto.md")


if __name__ == '__main__':
    main()
