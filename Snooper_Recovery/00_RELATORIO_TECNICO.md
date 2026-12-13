# Relatório Técnico — Análise Estática de `Snooper.dll`

> Análise **estática e não-invasiva**. O arquivo original foi preservado; todo o trabalho foi feito sobre a cópia `data/Snooper_copy.dll` (hash idêntico ao original). **Nenhum mecanismo do Enigma Protector foi removido ou contornado.** Nenhum código-fonte foi inventado.

Data da análise: 2026-12-13

---

## 1. Identificação do arquivo

| Campo | Valor |
|---|---|
| Nome | `Snooper.dll` |
| Tamanho | 3.907.728 bytes (~3,73 MB) |
| MD5 | ver `data/pe_info.json` |
| SHA-256 | `205ff0693952253ce5c8c40b2d36dbee9ec88b551bf99fa3543535db838815d4` |
| Formato | PE32 (Portable Executable, 32 bits) |
| Arquitetura | **x86 (i386)** |
| Tipo | Biblioteca de vínculo dinâmico (DLL) |
| Plataforma alvo | Windows (subsistema GUI) |
| Compilador (linker) | MSVC 14.29 (toolchain Visual Studio 2019) |
| .NET / CLR | **Não** — é código **nativo** (C/C++), não gerenciado |
| Timestamp do cabeçalho | 2026-11-23 18:49:09 UTC *(pode ser falsificado por protetores)* |

### Metadados declarados (version info)
| Chave | Valor |
|---|---|
| FileDescription | `Mods (Client) for RF 2.2.3.2 Version` |
| FileVersion | `6.36.1` |
| InternalName | `Snooper` |
| LegalCopyright | `OWNDEV` |
| ProductVersion | `0.0.0.0` |

**Leitura:** o arquivo se declara um **mod/cliente para "RF"** (RF Online, MMORPG). O copyright é atribuído a **OWNDEV / Own Developer**.

---

## 2. Resumo executivo

`Snooper.dll` é uma DLL nativa x86 **empacotada e cifrada com o protetor comercial The Enigma Protector** e **assinada digitalmente** (Authenticode) por um certificado autoassinado de "Own Developer" (Indonésia).

Consequência técnica central: **o código real da aplicação não está visível em disco.** Ele reside em seções cifradas que só são reconstruídas em memória, em tempo de execução, pelo desempacotador do Enigma. Portanto, a análise estática legítima recupera:

- ✅ A **estrutura do contêiner** (cabeçalho PE, mapa de seções, entropia).
- ✅ A **superfície observável**: imports do stub, a export, recursos, metadados, assinatura.
- ✅ A **identificação inequívoca do protetor** e de seus componentes.
- ❌ **Não** recupera o código-fonte, as funções reais, nem a lógica da aplicação — tudo isso está cifrado e só existiria em claro após o desempacotamento em runtime, o que **não foi feito** (vedado sem autorização do titular).

Ver a lista detalhada do que não é recuperável em [`08_nao_recuperavel.md`](08_nao_recuperavel.md).

---

## 3. Evidências de empacotamento (The Enigma Protector)

Confirmação por múltiplos indicadores independentes (detalhes em [`05_componentes_enigma.md`](05_componentes_enigma.md)):

1. **Strings internas**: `Enigma Protector`, `Enigma Protector CA` (presentes no arquivo e na cadeia de assinatura).
2. **Nomes de seção apagados**: 7 das 9 seções têm o nome em branco — comportamento típico de protetor.
3. **Entropia máxima** (~8,0/8,0) nas seções de código e de dados — conteúdo cifrado/comprimido.
4. **Import table mínima** (apenas 14 funções no total): o stub importa só o essencial para carregar o resto em runtime (`LoadLibraryA`, `GetProcAddress`, `GetModuleHandleA`). As dependências reais são resolvidas dinamicamente.
5. **Entry point na última seção** (gerada pelo protetor), não no código do compilador.
6. **Seção virtual gigante** (~10,3 MB virtuais, 0 bytes em disco): destino do desempacotamento em memória.
7. **TLS callback presente**: usado para inicialização antecipada / anti-depuração.

---

## 4. Mapa de seções

Ver tabela completa com entropia em [`04_mapa_secoes.md`](04_mapa_secoes.md). Resumo:

- **9 seções**, 7 sem nome, a maioria executável+gravável (RWX) — incomum em software normal, comum em protetores.
- Entropia agregada das seções de código/dados ≈ **8,0** (teto), confirmando cifragem.
- Última seção contém o ponto de entrada → stub do Enigma.

---

## 5. Dependências e superfície de APIs

Inventário completo em [`09_inventario_funcoes_dependencias.md`](09_inventario_funcoes_dependencias.md).

O stub importa **14 funções** de **11 DLLs**. Elas indicam *capacidades potenciais* do binário (não a lógica):

| DLL | Função | Capacidade sugerida |
|---|---|---|
| kernel32 | `LoadLibraryA`, `GetProcAddress`, `GetModuleHandleA`, `ExitProcess` | Carregamento dinâmico (stub do packer) |
| user32 | `MessageBoxA` | Mensagens ao usuário (ex.: erro de licença) |
| advapi32 | `RegCloseKey` | Acesso ao Registro do Windows |
| bcrypt | `BCryptCreateHash` | Hash criptográfico (licença/integridade) |
| IPHLPAPI | `GetAdaptersInfo` | Leitura de MAC/adaptadores → *fingerprint* de máquina |
| version | `GetFileVersionInfoA` | Checagem de versão |
| ole32 / oleaut32 | `CoCreateInstance`, `SysFreeString` | COM |
| gdi32 | `CreateFontA` | Interface gráfica / overlay |
| shell32 | `ShellExecuteA` | Abrir URLs/arquivos |
| winmm | `timeEndPeriod` | Temporização de alta resolução |

> A combinação `IPHLPAPI.GetAdaptersInfo` + `bcrypt` é consistente com um **esquema de licenciamento por hardware** (fingerprint de MAC + hash), típico do Enigma.

### Export
- Uma única função exportada: **`ODGuard`** (ordinal 1, RVA `0xe8b40`). É o ponto de entrada público da DLL — provavelmente a rotina que o processo hospedeiro (o jogo/loader) chama para ativar o mod.

---

## 6. Assinatura digital

- Overlay de 7.824 bytes = assinatura **Authenticode PKCS#7**.
- Assinante: `CN=Own Signature, O=Own Developer, L=Jakarta Timur, C=ID`, e-mail `bacuy.area@gmail.com`.
- **Certificado autoassinado** → cadeia termina em raiz **não confiável** no Windows (a assinatura identifica o autor, mas não é validada por uma CA pública).
- Validade: 15/05/2026 a 15/05/2027.

---

## 7. Arquitetura funcional observável

Diagramas em [`06_arquitetura.md`](06_arquitetura.md). Em alto nível, o que se observa é o padrão de um binário protegido:

```
Processo hospedeiro (jogo RF / loader)
        │  carrega a DLL e chama a export
        ▼
   ODGuard()  ──►  [ Stub do Enigma Protector ]
                        │  descriptografa seções em memória
                        │  resolve APIs reais via GetProcAddress
                        │  executa TLS callbacks (anti-debug)
                        ▼
                  [ Código real da aplicação ]  ← cifrado em disco (não visível)
```

---

## 8. Conclusão

A análise estática foi concluída dentro dos limites legítimos e produziu todo o material recuperável **sem** tocar na proteção: estrutura, strings, imports/exports, recursos, metadados, assinatura, identificação do protetor e arquitetura observável.

O **código-fonte e a lógica interna não são recuperáveis por análise estática** porque estão cifrados pelo Enigma Protector. Recuperá-los exigiria desempacotamento em runtime — expressamente fora de escopo aqui e vedado pela licença atual sem autorização do titular (OWNDEV).

**Caminho limpo para obter o código:** solicitar ao titular (OWNDEV / `bacuy.area@gmail.com`) o binário **original não-protegido** ou o **projeto-fonte**. Com qualquer um deles, não há nada a "recuperar" — o controle técnico é imediato.

Ver [`08_nao_recuperavel.md`](08_nao_recuperavel.md) para o balanço final do que ficou fora de alcance e por quê.
