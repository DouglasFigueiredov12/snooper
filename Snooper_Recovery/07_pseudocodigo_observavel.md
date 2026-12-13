# Pseudocódigo do Comportamento Observável

> **AVISO IMPORTANTE.** Isto **não** é código-fonte recuperado nem decompilação do programa. É uma descrição **inferida** do comportamento de carregamento, deduzida *exclusivamente* da estrutura PE, da export, dos imports do stub e da presença de TLS. A lógica real da aplicação está cifrada e **não** foi analisada. Nada aqui deve ser apresentado como "fonte original".

## N1 — Nível de confiança

| Nível | Significado |
|---|---|
| **Observado** | Deduzido diretamente de evidência estática concreta (tabela de imports, EP, TLS, entropia). |
| **Inferido** | Padrão típico do Enigma/mods, coerente com os imports, mas **não comprovado** neste arquivo. |

---

## 1. Esqueleto do contêiner (Observado)

```text
// Estrutura deduzida do cabeçalho PE e das seções
DLL Snooper {
    arquitetura     = x86
    entry_point     = RVA 0xfe0d28   // dentro de .data => stub do protetor
    export[1]       = ODGuard @ RVA 0xe8b40
    tls_callbacks   = presentes       // executados antes do EP principal
    secoes_cifradas = {0,1,2,5,.data} // entropia ~8.0
}
```

## 2. Fluxo de inicialização do stub (Inferido — padrão Enigma)

```text
funcao DllMain_ou_TLS_callback():
    // (inferido) protetores executam verificações aqui antes do código real
    se depurador_presente():            // anti-debug típico
        encerrar_ou_desviar()
    inicializar_estado_do_protetor()

funcao stub_enigma():                   // começa no entry point
    descriptografar_secoes_em_memoria() // (inferido) alvo: seção 7 (expansão)
    para cada api_necessaria:
        modulo = LoadLibraryA(nome)      // Observado: imports kernel32
        ponteiro = GetProcAddress(modulo, nome)   // religa IAT real
    saltar_para_OEP()                    // entra no código real (cifrado, não visível)
```

## 3. Export pública (Observado + Inferido)

```text
// Observado: existe UMA export chamada ODGuard (ordinal 1).
// Inferido: é o ponto que o hospedeiro (jogo/loader) chama para ativar o mod.
funcao exportada ODGuard(/* parâmetros desconhecidos */):
    // conteúdo real CIFRADO — não analisado
    // capacidades sugeridas pelos imports (NÃO confirmadas como executadas aqui):
    //   - GetAdaptersInfo()  -> coletar MAC (fingerprint)        [IPHLPAPI]
    //   - BCryptCreateHash() -> derivar hash (licença/integridade)[bcrypt]
    //   - MessageBoxA()      -> avisar usuário (ex.: licença inválida)[user32]
    //   - ShellExecuteA()    -> abrir URL/arquivo                 [shell32]
    retornar /* desconhecido */
```

## 4. O que **não** pode ser escrito aqui

- Nomes, assinaturas e corpos das funções internas do mod.
- Algoritmo real de licença/verificação.
- Qualquer estrutura de dados da aplicação.

Tudo isso depende do código em claro, que só existiria após desempacotamento em runtime — fora do escopo autorizado. Ver [`08_nao_recuperavel.md`](08_nao_recuperavel.md).
