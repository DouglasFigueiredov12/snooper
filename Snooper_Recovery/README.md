# Snooper_Recovery — Índice da Entrega

Análise estática **não-invasiva** de `Snooper.dll`. Original preservado; trabalho feito sobre cópia (`data/Snooper_copy.dll`). **Sem** remoção/contorno do Enigma Protector. **Sem** código-fonte inventado.

## Documentos
| Arquivo | Conteúdo |
|---|---|
| [`00_RELATORIO_TECNICO.md`](00_RELATORIO_TECNICO.md) | Relatório técnico completo (ponto de partida). |
| [`04_mapa_secoes.md`](04_mapa_secoes.md) | Mapa de seções + entropia. |
| [`05_componentes_enigma.md`](05_componentes_enigma.md) | Identificação dos componentes do Enigma Protector. |
| [`06_arquitetura.md`](06_arquitetura.md) | Arquitetura observável + diagramas (Mermaid). |
| [`07_pseudocodigo_observavel.md`](07_pseudocodigo_observavel.md) | Pseudocódigo do comportamento observável (inferido, rotulado). |
| [`08_nao_recuperavel.md`](08_nao_recuperavel.md) | Lista do que não foi recuperável e por quê. |
| [`09_inventario_funcoes_dependencias.md`](09_inventario_funcoes_dependencias.md) | Imports, export e dependências. |

## Dados brutos
| Caminho | Conteúdo |
|---|---|
| `data/pe_info.json` | Dump estrutural completo (PE, seções, imports, exports, metadados). |
| `data/Snooper_copy.dll` | Cópia de trabalho (hash idêntico ao original). |
| `strings/ascii.txt` | Strings ASCII (≥5). |
| `strings/unicode.txt` | Strings UTF-16LE. |
| `strings/classificadas.json` | Strings agrupadas por categoria. |
| `strings/resumo.json` | Contagens por categoria. |

## Scripts (reexecutáveis)
| Script | Função |
|---|---|
| `scripts/01_pe_analysis.py` | Extrai estrutura PE → `data/pe_info.json`. |
| `scripts/02_strings.py` | Extrai e classifica strings → `strings/`. |
| `scripts/03_gen_reports.py` | Gera `04` e `09` a partir do JSON. |

### Como reexecutar
```powershell
python -I scripts\01_pe_analysis.py data\Snooper_copy.dll .
python -I scripts\02_strings.py data\Snooper_copy.dll . 5
python -I scripts\03_gen_reports.py .
```
Requer: Python 3 + `pefile` (`pip install pefile`).

## Veredito em uma linha
Tudo o que a análise estática legítima permite foi extraído. O código real continua cifrado pelo Enigma; obtê-lo depende do original/fonte com o titular (OWNDEV), não de mais esforço de reversão.
