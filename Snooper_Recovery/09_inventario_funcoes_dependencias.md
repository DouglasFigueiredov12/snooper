# Inventário de Funções e Dependências — `Snooper_copy.dll`

> Esta é a superfície **observável** (imports do stub + export). Não representa as funções internas reais da aplicação, que estão cifradas.

## Função exportada

| Ordinal | Nome | RVA |
|---|---|---|
| 1 | `ODGuard` | 0xe8b40 |

## Imports por DLL (total: 14 funções em 11 DLLs)

### kernel32.dll (4)
- `GetModuleHandleA`
- `GetProcAddress`
- `ExitProcess`
- `LoadLibraryA`

### user32.dll (1)
- `MessageBoxA`

### advapi32.dll (1)
- `RegCloseKey`

### oleaut32.dll (1)
- `SysFreeString`

### gdi32.dll (1)
- `CreateFontA`

### shell32.dll (1)
- `ShellExecuteA`

### version.dll (1)
- `GetFileVersionInfoA`

### ole32.dll (1)
- `CoCreateInstance`

### WINMM.dll (1)
- `timeEndPeriod`

### IPHLPAPI.DLL (1)
- `GetAdaptersInfo`

### bcrypt.dll (1)
- `BCryptCreateHash`
