#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
03_gen_reports.py - Gera relatorios markdown derivados de data/pe_info.json.
Produz: 04_mapa_secoes.md, 09_inventario_funcoes_dependencias.md
Uso: python -I 03_gen_reports.py <pasta_saida>
"""
import sys, os, json

def main():
    out = sys.argv[1]
    d = json.load(open(os.path.join(out, 'data', 'pe_info.json'), encoding='utf-8'))

    # 04 - mapa de secoes
    lines = ['# Mapa de Seções — `%s`' % d['file'], '',
             'ImageBase: `%s` · EntryPoint RVA: `%s` · SizeOfImage: `%s`' %
             (d['image_base'], d['entry_point_rva'], d['size_of_image']), '',
             '| # | Nome | VA | Tam. virtual | Tam. em disco | Entropia | X | W | EP |',
             '|---|------|----|--------------|---------------|----------|---|---|----|']
    for s in d['sections']:
        lines.append('| %d | %s | %s | %s | %s | %.2f | %s | %s | %s |' % (
            s['index'], s['name'], s['virtual_address'], s['virtual_size'],
            s['raw_size'], s['entropy'], 'X' if s['exec'] else '',
            'W' if s['write'] else '', '◄EP' if s['contains_entry_point'] else ''))
    lines += ['', '**Legenda:** X=executável · W=gravável · EP=contém o ponto de entrada.',
              '', 'Entropia próxima de 8,0 indica dados cifrados/comprimidos. '
              'Nomes de seção em branco e seções RWX são típicos de software protegido.']
    open(os.path.join(out, '04_mapa_secoes.md'), 'w', encoding='utf-8').write('\n'.join(lines))

    # 09 - inventario de funcoes e dependencias
    L = ['# Inventário de Funções e Dependências — `%s`' % d['file'], '',
         '> Esta é a superfície **observável** (imports do stub + export). '
         'Não representa as funções internas reais da aplicação, que estão cifradas.', '',
         '## Função exportada', '', '| Ordinal | Nome | RVA |', '|---|---|---|']
    for x in d['exports']:
        L.append('| %s | `%s` | %s |' % (x['ordinal'], x['name'], x['rva']))
    L += ['', '## Imports por DLL (total: %d funções em %d DLLs)' %
          (d['import_total'], len(d['imports'])), '']
    for e in d['imports']:
        L.append('### %s (%d)' % (e['dll'], e['count']))
        for fn in e['functions']:
            L.append('- `%s`' % fn)
        L.append('')
    open(os.path.join(out, '09_inventario_funcoes_dependencias.md'), 'w', encoding='utf-8').write('\n'.join(L))

    print('OK gerados: 04_mapa_secoes.md, 09_inventario_funcoes_dependencias.md')

if __name__ == '__main__':
    main()
