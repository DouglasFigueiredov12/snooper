# Componentes Protegidos pelo Enigma Protector

> Objetivo desta seção: **identificar e documentar** os componentes do protetor (análise forense). **Não** contém e **não** fornece qualquer procedimento para remover, desempacotar ou contornar a proteção.

## Identificação do protetor

**Produto:** The Enigma Protector (protetor comercial de software para Windows, da The Enigma Protector Developers Team).

Base da identificação (indicadores convergentes):

| # | Indicador | Observação neste arquivo |
|---|---|---|
| 1 | Strings do produto | `Enigma Protector`, `Enigma Protector CA` presentes no binário e na cadeia de assinatura |
| 2 | Nomes de seção apagados | 7 de 9 seções sem nome |
| 3 | Entropia de cifragem | Seções 0,1,2,5 e `.data` com entropia 7,92–8,00 |
| 4 | Seção de expansão em runtime | Seção 7: `0xa55000` (~10,3 MB) virtuais, **0 bytes em disco** |
| 5 | Stub como ponto de entrada | EP em `0xfe0d28`, dentro da seção `.data` (última), não no código do compilador |
| 6 | IAT reduzida | Apenas 14 imports — o restante é resolvido em runtime |
| 7 | TLS callback | Presente — usado por protetores para anti-debug e init antecipada |

## Mecanismos típicos do Enigma presentes/esperados

Com base nos indicadores acima e nos imports observados:

- **Cifragem de seções** (confirmado por entropia): o código e os dados reais são descriptografados em memória pelo stub.
- **Resolução dinâmica de APIs** (confirmado pela IAT mínima + `LoadLibraryA`/`GetProcAddress`): as chamadas reais do programa são religadas em runtime, ocultando a lógica da IAT estática.
- **Licenciamento por hardware** (sugerido por `IPHLPAPI.GetAdaptersInfo` + `bcrypt.BCryptCreateHash`): coleta de identificadores de adaptador de rede (MAC) e hash — padrão de *fingerprint* de máquina.
- **TLS callback / anti-depuração** (confirmada a presença de TLS): protetores usam esse ponto para detectar depuradores antes do código principal.
- **Assinatura digital** (confirmada): overlay Authenticode associando o binário ao autor.

## O que a identificação permite e o que não permite

- **Permite** (e foi feito): afirmar com segurança qual é o protetor, onde está o payload cifrado, e qual é a superfície observável.
- **Não foi feito** (fora de escopo, vedado sem autorização do titular): desempacotar, dumpar o código em claro da memória, localizar/limpar o OEP, neutralizar anti-debug ou qualquer verificação de licença.

Para avançar além deste ponto de forma legítima, o caminho é obter do titular (OWNDEV) o binário não-protegido ou o código-fonte — tornando a engenharia reversa desnecessária.
