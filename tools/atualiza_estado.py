"""Marca sozinho quais apps estão no ar na Play.

Para cada app com "auto": true no catalogo.json, abre a página pública dele na Play:
  - página existe (HTTP 200 e o pacote aparece no texto)  -> está no ar;
  - "não encontrado" (HTTP 404)                           -> não está no ar (em teste fechado, tirado ou ainda não publicado).

Para não oscilar por um erro passageiro, o estado só muda depois de confirmações seguidas
(2 conferências "no ar" para passar a mostrar; 3 "fora do ar" para esconder). A contagem fica em tools/contagem.json.

Trava de segurança: se NENHUM app que hoje consta como no ar responder 200, a conferência é descartada (a Play pode ter
bloqueado este servidor); nada muda e o resultado sai como aviso, sem estragar o catálogo.

Uso: python tools/atualiza_estado.py          (lê e grava catalogo.json e tools/contagem.json)
     python tools/atualiza_estado.py --seco   (só mostra o que faria)
"""
import json
import os
import re
import sys
import urllib.error
import urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATALOGO = os.path.join(RAIZ, 'catalogo.json')
CONTAGEM = os.path.join(RAIZ, 'tools', 'contagem.json')
CONFIRMA_NO_AR = 2
CONFIRMA_FORA = 3
UA = 'Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 Chrome/124 Mobile Safari/537.36'


def esta_no_ar(pacote):
    """True/False se deu para saber; None se a conferência falhou (rede, bloqueio): nesse caso não conta."""
    url = 'https://play.google.com/store/apps/details?id=%s&hl=pt_BR&gl=BR' % pacote
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Language': 'pt-BR,pt;q=0.9'})
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            # 200 na página do próprio pacote (sem desvio para outro lugar, ex.: tela de consentimento).
            return r.status == 200 and r.geturl().startswith('https://play.google.com/store/apps/details') and ('id=' + pacote) in r.geturl()
    except urllib.error.HTTPError as e:
        return False if e.code == 404 else None
    except Exception:
        return None


def main():
    seco = '--seco' in sys.argv
    cat = json.load(open(CATALOGO, encoding='utf8'))
    cont = json.load(open(CONTAGEM, encoding='utf8')) if os.path.exists(CONTAGEM) else {}
    auto = [a for a in cat['apps'] if a.get('auto')]
    resultado = {a['id']: esta_no_ar(a['pacote']) for a in auto}
    for k, v in resultado.items():
        print('%-14s %s' % (k, {True: 'no ar', False: 'fora do ar', None: 'não deu para conferir'}[v]))

    conhecidos_no_ar = [a for a in auto if a.get('estado') == 'no_ar']
    if conhecidos_no_ar and not any(resultado[a['id']] is True for a in conhecidos_no_ar):
        print('AVISO: nenhum app que consta como no ar respondeu 200. A Play pode ter bloqueado esta conferência; descartada.')
        return 0

    mudou = False
    for a in auto:
        vivo = resultado[a['id']]
        if vivo is None:
            continue
        c = cont.setdefault(a['id'], {'no_ar': 0, 'fora': 0})
        if vivo:
            c['no_ar'], c['fora'] = c['no_ar'] + 1, 0
        else:
            c['no_ar'], c['fora'] = 0, c['fora'] + 1
        if a.get('estado') != 'no_ar' and c['no_ar'] >= CONFIRMA_NO_AR:
            print('>>', a['id'], 'passa a NO AR')
            a['estado'], mudou = 'no_ar', True
        elif a.get('estado') == 'no_ar' and c['fora'] >= CONFIRMA_FORA:
            print('>>', a['id'], 'sai do ar (volta a teste/oculto)')
            a['estado'], mudou = 'teste', True
    if mudou:
        cat['versao'] = int(cat.get('versao', 0)) + 1
    if seco:
        print('(modo seco: nada gravado)')
        return 0
    texto = json.dumps(cat, ensure_ascii=False, indent=2)
    # uma linha por app, como o arquivo foi escrito à mão (diff pequeno e legível)
    texto = re.sub(r'\{\s+("id".*?)\s+\}', lambda m: '{' + re.sub(r'\s*\n\s*', ' ', m.group(1)) + '}', texto, flags=re.S)
    open(CATALOGO, 'w', encoding='utf8', newline='\n').write(texto + '\n')
    open(CONTAGEM, 'w', encoding='utf8', newline='\n').write(json.dumps(cont, ensure_ascii=False, indent=2, sort_keys=True) + '\n')
    return 0


if __name__ == '__main__':
    sys.exit(main())
