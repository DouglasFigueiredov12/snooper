# Arquitetura Funcional Observável

> Reconstrução baseada **apenas** no que a análise estática expõe (contêiner, imports, export, TLS, entropia). A lógica interna real está cifrada e **não** é representada aqui como se fosse conhecida.

## Diagrama 1 — Camadas do arquivo em disco

```mermaid
flowchart TB
    subgraph FILE["Snooper.dll (em disco, 3,73 MB)"]
        H["Cabeçalho PE32 / x86\nEP RVA 0xfe0d28"]
        S0["Seções 0-2,5 — cifradas (entropia ~8,0)\ncódigo/dados reais da aplicação"]
        RSRC[".rsrc — RT_VERSION + RT_MANIFEST"]
        S7["Seção 7 — 10,3 MB virtuais, 0 em disco\n(reservada p/ expansão em runtime)"]
        DATA[".data — contém o STUB do Enigma (EP)\nentropia 7,99"]
        OV["Overlay — assinatura Authenticode PKCS#7\n(Own Developer, autoassinada)"]
    end
    H --> S0 --> RSRC --> S7 --> DATA --> OV
```

## Diagrama 2 — Fluxo de execução observável (runtime)

```mermaid
sequenceDiagram
    participant Host as Processo hospedeiro (jogo RF / loader)
    participant DLL as Snooper.dll
    participant Stub as Stub Enigma
    participant OS as Windows API

    Host->>DLL: LoadLibrary + chamada da export ODGuard()
    DLL->>Stub: controle entra no stub (EP)
    Stub->>OS: TLS callback (init / verificação anti-debug)
    Stub->>Stub: descriptografa seções em memória
    Stub->>OS: LoadLibraryA / GetProcAddress (religa APIs reais)
    Note over Stub,OS: IPHLPAPI.GetAdaptersInfo + bcrypt → possível checagem de licença/hardware
    Stub->>DLL: transfere controle ao código real (OEP)
    Note over DLL: Lógica da aplicação — CIFRADA em disco, não analisada
```

## Diagrama 3 — Dependências externas (capacidades)

```mermaid
flowchart LR
    SN["Snooper.dll"]
    SN --> K["kernel32\n(load dinâmico)"]
    SN --> B["bcrypt\n(hash)"]
    SN --> IP["IPHLPAPI\n(MAC / fingerprint)"]
    SN --> U["user32\n(MessageBox)"]
    SN --> SH["shell32\n(ShellExecute)"]
    SN --> G["gdi32\n(fonte/overlay)"]
    SN --> OLE["ole32/oleaut32\n(COM)"]
    SN --> V["version\n(versão)"]
    SN --> A["advapi32\n(registro)"]
    SN --> W["winmm\n(timers)"]
```

## Observações

- O diagrama de runtime descreve o **padrão de um binário protegido pelo Enigma**, não um fluxo decompilado da aplicação. A fronteira "transfere controle ao código real" é exatamente onde a análise estática termina.
- A export única `ODGuard` sugere um ponto de entrada de ativação chamado pelo hospedeiro; o nome e os imports de rede/cripto são coerentes com um módulo de *mod* com verificação de licença, mas isso é **inferência de capacidade**, não comportamento comprovado.
