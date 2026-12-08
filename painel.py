"""Gera painel/finalistas.json (dados do painel no Claude) a partir da última busca e de avaliacao.json."""
import glob, json, os, re
AQUI = os.path.dirname(os.path.abspath(__file__))
ultima = sorted(glob.glob(os.path.join(AQUI, 'dados', '*', 'finalistas.json')))[-1]
data = os.path.basename(os.path.dirname(ultima))
fin = json.load(open(ultima, encoding='utf-8'))
av = json.load(open(os.path.join(AQUI, 'avaliacao.json'), encoding='utf-8'))
BLIND = r'(?i)(leandrini|autostar|carbon|rino|vrz|inbra|avallon|tecno|o\'?gara|nasha|blindex|tecbril|bss|armor|truffi|quattro|r1 blind)'
rows = []
for f in fin:
    d = f['detalhes']
    m = re.search(BLIND, d.get('description') or '')
    a = av.get(f['id'], {})
    rows.append({
        'id': f['id'], 'carro': f['versionName'], 'marca': f['makeName'].title(), 'modelo': f['modelName'],
        'ano': f['modelYear'], 'km': f['mileage'], 'preco': f['price'], 'fipe': d.get('fipe'),
        'dif_fipe_pct': round((f['price'] / d['fipe'] - 1) * 100, 1) if d.get('fipe') else None,
        'zero_a_cem': f['zero_a_cem'], 'vendedor': f['seller'], 'cidade': f['location']['city'],
        'blindadora': m.group(1).upper() if m else 'não informada',
        'alertas': '; '.join(f['alertas']), 'situacao': a.get('situacao', 'a avaliar'), 'nota': a.get('nota', ''),
        'link': f['link'],
    })
ordem = {'recomendado': 0, 'ok': 1, 'a avaliar': 2, 'evitar': 3}
rows.sort(key=lambda r: (ordem.get(r['situacao'], 9), r['preco']))
meta = [{'label': 'Busca de', 'value': data}, {'label': 'Fonte', 'value': 'Napista (páginas públicas de busca e de anúncio)'},
        {'label': 'Critérios', 'value': open(os.path.join(AQUI, 'criterios.json'), encoding='utf-8').read(), 'type': 'code', 'lang': 'json'},
        {'label': 'painel.py', 'value': open(__file__, encoding='utf-8').read(), 'type': 'code', 'lang': 'python'}]
os.makedirs(os.path.join(AQUI, 'painel'), exist_ok=True)
json.dump({'rows': rows, 'meta': meta}, open(os.path.join(AQUI, 'painel', 'finalistas.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print(len(rows), 'finalistas de', data)
