# O Que NÃO Foi Possível Recuperar (e por quê)

Esta lista é parte essencial da entrega: delimita com honestidade os limites da análise estática legítima sobre um binário protegido.

## Não recuperável por análise estática

| Item | Status | Motivo técnico |
|---|---|---|
| Código-fonte original (C/C++) | ❌ Impossível por este método | Fonte não acompanha o binário; só existiria com o titular. |
| Funções internas reais (nomes, corpos) | ❌ Não visível | Cifradas nas seções de entropia ~8,0; só surgem em memória em runtime. |
| Lógica da aplicação / do mod | ❌ Não visível | Idem — payload descriptografado apenas pelo stub do Enigma. |
| IAT real (APIs efetivamente usadas) | ❌ Parcial/oculta | Religada dinamicamente via `GetProcAddress`; a IAT estática só tem o stub. |
| Algoritmo de licença / fingerprint | ❌ Não comprovado | Imports sugerem capacidade (`GetAdaptersInfo`+`bcrypt`), mas o algoritmo está cifrado. |
| Strings da aplicação | ❌ Em sua maioria | A maior parte das ~16.600 strings ASCII é ruído de alta entropia (dados cifrados). |
| Ponto de entrada original (OEP) | ❌ Não localizado | Exigiria execução/desempacotamento — fora de escopo. |
| Recursos embutidos além de versão/manifest | ❌ Nenhum outro | `.rsrc` só contém `RT_VERSION` e `RT_MANIFEST`. |

## Recuperável e entregue (para contraste)

| Item | Status | Onde |
|---|---|---|
| Estrutura PE / arquitetura / linker | ✅ | `00`, `04`, `data/pe_info.json` |
| Mapa de seções + entropia | ✅ | `04_mapa_secoes.md` |
| Imports (14) e export (`ODGuard`) | ✅ | `09_inventario_funcoes_dependencias.md` |
| Metadados / version info | ✅ | `00`, `data/pe_info.json` |
| Identificação do protetor (Enigma) | ✅ | `05_componentes_enigma.md` |
| Assinatura digital (autor) | ✅ | `00_RELATORIO_TECNICO.md` §6 |
| Strings (ASCII/Unicode) brutas + classificadas | ✅ | `strings/` |
| Arquitetura observável + diagramas | ✅ | `06_arquitetura.md` |

## Por que a barreira existe

O arquivo está **cifrado por um protetor comercial (The Enigma Protector)**. Por projeto, o código em claro só é reconstruído na memória, em tempo de execução, após as checagens do stub. Nenhuma ferramenta de leitura estática atravessa isso — é o propósito do produto.

## Caminhos legítimos para ir além

1. **Obter o original com o titular.** Pedir a OWNDEV (`bacuy.area@gmail.com`) o **binário não-protegido** ou o **projeto-fonte**. É o caminho definitivo e torna a engenharia reversa desnecessária.
2. **Autorização específica e escrita do titular** para engenharia reversa/desempacotamento — hoje **vedada** pela cláusula 4 do Termo de Licenciamento vigente. Sem isso, o desempacotamento não deve ser realizado.
3. **Reconstrução limpa ("clean-room")** das funcionalidades a partir de especificação de comportamento (o que o mod faz), **sem** copiar o binário protegido — abordagem legal para recriar capacidades quando não se tem direito sobre o código alheio.

> Resumo: o teto da recuperação legítima por análise estática foi atingido. O que falta não é uma limitação de esforço ou ferramenta, e sim uma barreira de projeto (cifragem) cuja remoção depende de direito/autorização sobre o código — que hoje está com o titular OWNDEV.
