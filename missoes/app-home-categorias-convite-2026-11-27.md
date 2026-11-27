⚠️ MODO PROTECÇÃO TOTAL ⚠️
MOTOR: Opus 5.5 · PORTA: Claude Code no PC do Danilo (ambiente bora-app-cloud · Danilo), sessão nova, repositório bora-app-cloud, ramo autonomous-night-2026-04-29.
Invoca o orquestrador CEO-AI em .claude/skills/ceo-ai/.

MISSÃO: as categorias do início da app do cliente passam a "chamar" o toque, com cuidado. Fluxo e2e_log: home-categorias-convite-2026-11-27.
Pedido do Danilo a 26/11/2026, nas palavras dele: "colocar alguns efeitozinhos nas categorias de clicar, tipo pedindo para clicar, eles meio que dançando, ou faz um barulhinho. Mas aí você que vai decidir tudo." E a 26/11 23:43: "pode fazer o da app também, a melhoria na app também. Então vai."
A decisão já foi tomada pela Claude.ai (regras do Emil Kowalski, as mesmas do site novo): onda curta e rara, toque com resposta, SEM som nas categorias (toca-se nelas dezenas de vezes por dia, som ali cansa).

O QUE VAIS MEXER E PORQUÊ
- lib/screens/client_home_screen.dart (a grelha GridView.count de 4 colunas, por volta da linha 790): envolver cada mosaico na animação de convite. Porquê: é ali que vivem as categorias.
- lib/widgets/bora/bora_tile_card.dart (InkWell por volta da linha 75): resposta ao toque. Porquê: é o mosaico de todas as categorias.
- Um sinal novo ao lado do AssistantFlags (o mesmo padrão do amigo_mosaico_categorias), a ler platform_settings.home_convite_categorias. A chave JÁ EXISTE no Supabase com valor true (criada por MCP a 27/11) — não a cries outra vez.
- Painel admin (PT-BR): o interruptor "Convite nas categorias do início (animação)" no mesmo sítio onde está o do mosaico do Amigo, com a explicação "(faz as categorias da tela inicial darem um pulinho de vez em quando para convidar o cliente a tocar)". Regra do Danilo: tudo o que é novo tem de ter o seu lugar no painel.
- O mosaico do Amigo (AmigoMosaico) fica EXATAMENTE como está: já tem o rostinho animado. Não entra na onda.

COMO FICA (decidido, não inventar mais)
1. Onda de convite: 2,5 s depois de a tela inicial aparecer, se a pessoa ainda não tocou nem deslizou, cada mosaico faz escala 1 → 1,05 → 1 em 460 ms, curva Cubic(0.77, 0, 0.175, 1). Atraso por mosaico = coluna × 45 ms + linha × 70 ms (onda da esquerda para a direita e de cima para baixo). Só UMA repetição, 7 s depois, e mais nenhuma nessa visita à tela.
2. Pára para sempre nessa visita no primeiro toque em qualquer sítio, no primeiro deslizar da lista, ou quando a app vai para segundo plano. Não volta a correr ao voltar de outra tela no mesmo arranque da app (guardar em memória que já correu).
3. Sem onda quando: MediaQuery.disableAnimationsOf(context) ou MediaQuery.accessibleNavigationOf(context) estão ligados, ou home_convite_categorias = false.
4. Toque: ao pressionar, escala 0,96 em 120 ms com curva de saída Cubic(0.23, 1, 0.32, 1), volta a 1 ao largar; HapticFeedback.selectionClick() no toque. Isto vale sempre, mesmo com o convite desligado (é resposta ao toque, não convite). Com "reduzir animações" ligado fica só a vibração curta.
5. Nada de som nas categorias. Nada de animação infinita. Nada de mexer nas cores, fotos, rótulos, ordem ou tamanhos dos mosaicos.
6. Desempenho: um só AnimationController para a grelha inteira (cada mosaico lê um Interval dele), nunca um controlador por mosaico; Transform.scale com RepaintBoundary; zero rebuild da grelha durante a onda.

PROVAS (todas, por esta ordem)
a) flutter analyze sem erros novos.
b) Testes de widget novos: a onda arranca aos 2,5 s; pára ao toque; não arranca com disableAnimations; não arranca com a chave a false; o toque dá escala 0,96 e o onTap original continua a ser chamado uma vez só.
c) Os testes que já existiam continuam verdes (os Maestro usam os identificadores tile_restaurantes, tile_supermercados, tile_favores, tile_limpeza, tile_casa — não os estragues).
d) No emulador (vê primeiro se há pelo menos 3 GB de RAM livre; se não houver, salta este passo e regista): GIF de 12 s da tela inicial com a onda, guardado e registado no e2e_log.
e) No painel admin: o interruptor aparece, desliga e liga a chave de verdade (confirma por SELECT no platform_settings) e volta a deixá-la a true.
f) Publicar nas 3 (Play Store, Apple e web) pelo caminho de sempre: .claude/tools/publicar/publicar-pedido.mjs. O CI sobe o versionCode sozinho — nunca lhe mexer à mão. Provar as 3: build verde no Android, no iOS e a web no ar com a onda a correr (abrir https://app.boraguarda.com e ver).
g) git push origin autonomous-night-2026-04-29 no fim.

REGRAS
- Outro erro que encontres pelo caminho (mesmo fora disto): REPORTA no e2e_log, não corrijas calado.
- Não falas com o Danilo nem lhe dás passos; o que precisar dele vai ao e2e_log com estado precisa-danilo.
- Nunca acabas o turno à espera; se algo travar, salta, regista e segue.
- Não mexes em preços, comissões, Stripe nem dados de produção.
- No fim, resumo ao Telegram e registo no e2e_log de cada passo.

/ctx doctor
/ctx stats
