#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
02_strings.py - Extrai strings ASCII e UTF-16LE (Unicode) de um binario.
Classifica por heuristica (dll, api, caminho, url, registro, mensagem).
Uso: python -I 02_strings.py <caminho_dll> <pasta_saida> [min_len]
"""
import sys, os, re, json

def extract_ascii(data, minlen):
    return [m.group().decode('latin1') for m in re.finditer(rb'[\x20-\x7e]{%d,}' % minlen, data)]

def extract_unicode(data, minlen):
    # UTF-16LE: byte imprimivel seguido de 0x00, repetido
    pat = re.compile((rb'(?:[\x20-\x7e]\x00){%d,}' % minlen))
    out = []
    for m in pat.finditer(data):
        try:
            out.append(m.group().decode('utf-16le'))
        except Exception:
            pass
    return out

def classify(s):
    low = s.lower()
    if re.search(r'\.dll$', low): return 'dll_dependencia'
    if low.startswith('http://') or low.startswith('https://'): return 'url'
    if re.match(r'^[a-z]:\\', low) or '\\' in s and ('program files' in low or 'windows' in low): return 'caminho'
    if 'software\\' in low or low.startswith('hkey') or 'microsoft\\' in low: return 'registro'
    if any(k in low for k in ['enigma', 'protector']): return 'protetor'
    if re.match(r'^[A-Z][a-zA-Z0-9]{3,}$', s) and any(c.isupper() for c in s[1:]): return 'simbolo_api'
    if '.pdb' in low: return 'pdb'
    return 'texto'

def main():
    dll = sys.argv[1]; out = sys.argv[2]
    minlen = int(sys.argv[3]) if len(sys.argv) > 3 else 5
    sdir = os.path.join(out, 'strings'); os.makedirs(sdir, exist_ok=True)
    data = open(dll, 'rb').read()

    asc = extract_ascii(data, minlen)
    uni = extract_unicode(data, minlen)

    with open(os.path.join(sdir, 'ascii.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(asc))
    with open(os.path.join(sdir, 'unicode.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(uni))

    # classificadas (sobre o conjunto unico combinado)
    buckets = {}
    for s in set(asc) | set(uni):
        buckets.setdefault(classify(s), []).append(s)
    for k in buckets: buckets[k] = sorted(set(buckets[k]))
    with open(os.path.join(sdir, 'classificadas.json'), 'w', encoding='utf-8') as f:
        json.dump({k: v for k, v in sorted(buckets.items())}, f, indent=2, ensure_ascii=False)

    summary = {'ascii_total': len(asc), 'ascii_unicos': len(set(asc)),
               'unicode_total': len(uni), 'unicode_unicos': len(set(uni)),
               'por_categoria': {k: len(v) for k, v in sorted(buckets.items())}}
    with open(os.path.join(sdir, 'resumo.json'), 'w', encoding='utf-8') as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    print('OK strings  ascii=%d unicode=%d' % (len(asc), len(uni)))
    print(json.dumps(summary['por_categoria'], ensure_ascii=False))

if __name__ == '__main__':
    main()
