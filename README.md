# Catálogo "Nossos apps" (DC Labs App)

Lista pública dos apps da DC Labs App. Os apps (Bom Dia, Hoje com Deus e os que vierem) leem o `catalogo.json` e mostram o
carrossel "Sugestão de hoje" e a página "Nossos apps". O arquivo é o único ponto de controle: mudar aqui muda em todos os apps,
sem lançar versão.

Endereço lido pelos apps: `https://raw.githubusercontent.com/dclabsapp/dclabs-catalogo/main/catalogo.json`

## Chaves

| Campo | Efeito |
|---|---|
| `vitrine_ativa` | `false` desliga a vitrine inteira em todos os apps |
| `mostrar_em_teste` | `true` mostra também os apps em teste fechado (com o aviso "Em teste fechado"); padrão `false` |
| `apps[].estado` | `no_ar` aparece; `teste` e `oculto` ficam escondidos (salvo `mostrar_em_teste`) |
| `apps[].auto` | `true`: a rotina diária ajusta o `estado` sozinha conferindo a página do app na Play |

## App novo

Acrescentar uma linha em `apps` (id curto em minúsculas, nome, frase de até ~45 caracteres, pacote Android, cor, `auto: true`) e o
ícone em `icones/<id>.png` (128x128). Começar com `"estado": "teste"`: quando a página da Play ficar pública, a rotina passa a
`no_ar` e o app aparece em todos, em até 1 dia.

## Rotina automática

`tools/atualiza_estado.py`, rodada pelo GitHub Actions às 9h e 21h UTC (`.github/workflows/estado.yml`). Só muda o estado depois de
2 conferências "no ar" (para mostrar) ou 3 "fora do ar" (para esconder), e descarta a conferência se a Play parecer bloqueada.
Para desligar de vez: `"auto": false` no app, ou desativar o workflow na aba Actions.

Sem dados de usuário: os apps só fazem um GET público deste arquivo.
