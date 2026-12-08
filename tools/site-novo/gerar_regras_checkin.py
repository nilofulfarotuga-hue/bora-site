# Gera regras-checkin.html (missão checkin-niveis-2026-12-08) com a moldura de termos.html.
# Uso: python3 tools/site-novo/gerar_regras_checkin.py <raiz do site>. Valores lidos de platform_settings (checkin_*) a 08/12/2026.
import re, sys
raiz = sys.argv[1]
t = open(f'{raiz}/termos.html', encoding='utf-8').read()

titulo = 'Regras do check-in diário — Bora'
desc = 'Regras completas do check-in diário do Bora App: tokens por dia, prémios, pedidos precisos por nível, validade e limites.'
t = t.replace('<title>Termos e Condições — Bora</title>', f'<title>{titulo}</title>')
t = t.replace('content="Termos e Condições do Bora App, Guarda."', f'content="{desc}"')
t = t.replace('content="Termos e Condições — Bora"', f'content="{titulo}"')
t = t.replace('https://boraguarda.com/termos"', 'https://boraguarda.com/regras-checkin"')
t = t.replace('site-termos', 'site-regras-checkin').replace('site-rodape-termos', 'site-rodape-regras-checkin').replace('site-barra-termos', 'site-barra-regras-checkin')

ESTILO = """<style>
.regras .destaque{background:#F0FDF4;border:1px solid #BBF7D0;border-radius:16px;padding:16px 18px;margin:18px 0}
.regras .aviso{background:#FFF7ED;border:1px solid #FED7AA;border-radius:16px;padding:16px 18px;margin:18px 0}
.regras .aviso strong{color:#C2410C}
.regras table{width:100%;border-collapse:collapse;margin:12px 0 4px;font-size:15px}
.regras th,.regras td{text-align:left;padding:9px 10px;border-bottom:1px solid #E5E7EB;vertical-align:top}
.regras th{background:#16A34A;color:#fff;font-weight:700}
.regras tr:nth-child(even) td{background:#F9FAFB}
.regras .num{white-space:nowrap;font-weight:700;color:#15803D}
.regras .laranja{color:#F97316;font-weight:800}
.regras ol,.regras ul{padding-left:22px}
.regras li{margin:4px 0}
.regras h2 small{font-weight:600;color:#6B7280;font-size:15px}
</style>
</head>"""
t = t.replace('</head>', ESTILO, 1)

MAIN = """<main><section class="cabeca" data-marco-topo>
  <div class="wrap">
    <p class="migalha"><a href="index.html">Início</a> › Regras do check-in</p>
    <h1>Regras do check-in diário</h1>
    <p>Como ganhas tokens e prémios ao abrir o Bora todos os dias.</p>
    <span data-portas-topo></span>
  </div>
</section>

<section class="band"><div class="wrap legal regras">
    <p>Atualizado a 8 de dezembro de 2026</p>

    <div class="destaque">
      <p><strong>Em resumo:</strong> faz o check-in todos os dias para ganhar tokens. A partir do dia 8 da sequência começas a chegar a prémios. Para libertar um prémio precisas de <strong>pedidos entregues e pagos nos últimos 30 dias, cada um com pelo menos 10 € em produtos</strong>: <span class="laranja">1 pedido</span> para um prémio pequeno, <span class="laranja">2 pedidos</span> para um médio e <span class="laranja">3 pedidos</span> para um grande.</p>
    </div>

    <h2>1. Quem pode participar</h2>
    <ul>
      <li>Qualquer cliente com conta no Bora App e com o <strong>número de telemóvel confirmado</strong>.</li>
      <li>O check-in faz-se na própria app, no cartão «Check-in diário» do ecrã inicial. Só conta um check-in por dia (dia de Portugal continental).</li>
    </ul>

    <h2>2. Tokens por dia</h2>
    <p>Cada dia seguido de check-in dá tokens, num ciclo de 7 dias:</p>
    <table>
      <thead><tr><th>Dia</th><th>1</th><th>2</th><th>3</th><th>4</th><th>5</th><th>6</th><th>7</th></tr></thead>
      <tbody><tr><td>Tokens</td><td class="num">5</td><td class="num">5</td><td class="num">10</td><td class="num">10</td><td class="num">15</td><td class="num">15</td><td class="num">40</td></tr></tbody>
    </table>
    <ul>
      <li>Depois do Dia 7 o ciclo dos tokens volta ao Dia 1 e continua.</li>
      <li><strong>Se falhares um dia, a sequência recomeça no Dia 1.</strong></li>
      <li><strong>Perdão do mês:</strong> uma vez por mês, um dia falhado é perdoado sozinho e a sequência continua. O perdão só existe para quem tem um pedido pago nos últimos 30 dias.</li>
      <li>Os tokens do check-in <strong>expiram 60 dias</strong> depois de serem ganhos.</li>
    </ul>

    <h2>3. A escada de prémios</h2>
    <ul>
      <li>A sequência de prémios tem 30 dias. <strong>A partir do dia 8, cada dia abre um prémio maior</strong>; vês todos no calendário do check-in, na app. Nos dias sem prémio novo continuas a ganhar os tokens do dia.</li>
      <li>Em cada sequência levas <strong>um prémio</strong>: o mais valioso a que chegares.</li>
      <li>Quando chegas a um prémio escolhes:
        <ul>
          <li><strong>«Quero este»</strong> — levas o prémio e a escada dos prémios volta ao dia 1 (os tokens de cada dia continuam);</li>
          <li><strong>«Continuar»</strong> — o prémio fica guardado e trocas por um maior nos dias seguintes.</li>
        </ul>
      </li>
      <li>Podes levantar <strong>um prémio a cada 30 dias</strong>. Antes disso, o prémio a que chegaste fica guardado.</li>
      <li>Depois de levantado, o prémio é válido durante <strong>30 dias</strong>. Passado esse prazo expira.</li>
      <li>O prémio é o artigo indicado (por exemplo, «só o hambúrguer»). <strong>A entrega e as taxas pagam-se à parte</strong>, como num pedido normal. Nos prémios de desconto há uma compra mínima em produtos, indicada no próprio prémio.</li>
    </ul>

    <h2>4. Pedidos precisos para libertar um prémio</h2>
    <p>Para um prémio ficar livre para usar, precisas de pedidos que contam. Um pedido conta quando:</p>
    <ul>
      <li>foi <strong>entregue e pago</strong> nos <strong>últimos 30 dias</strong>;</li>
      <li>tem <strong>pelo menos 10 € em produtos</strong> (só o valor dos produtos, sem entrega nem taxas);</li>
      <li><strong>não é o pedido em que usaste um prémio</strong>.</li>
    </ul>
    <p>As limpezas concluídas e pagas também contam como pedido.</p>
    <p>Quantos pedidos precisas depende do valor do prémio (o preço do artigo na app):</p>
    <table>
      <thead><tr><th>Nível</th><th>Valor do prémio</th><th>Pedidos precisos</th><th>Exemplos de prémios atuais</th></tr></thead>
      <tbody>
        <tr><td><strong>Pequeno</strong></td><td>menos de 6,50 €</td><td class="num">1 pedido</td><td>barra de chocolate Leonidas (2,80 €), Big Mac (5,82 €), 2 salgados da Keli (6,30 €), 3 € de desconto no Continente</td></tr>
        <tr><td><strong>Médio</strong></td><td>de 6,50 € a menos de 10 €</td><td class="num">2 pedidos</td><td>Whopper do Burger King (7,35 €), pizza Marguerita do Tiago's (8,00 €), açaí do Goola (9,22 €), menu de sushi do Fuku (9,90 €)</td></tr>
        <tr><td><strong>Grande</strong></td><td>10 € ou mais</td><td class="num">3 pedidos</td><td>hambúrguer do mês da Boom (16,10 €), 10 € de desconto no Continente, 2 horas de limpeza ou uma lavagem exterior do carro</td></tr>
      </tbody>
    </table>
    <p><strong>Limpeza e lavagem do carro contam sempre como prémio grande.</strong></p>
    <ul>
      <li>Se chegares a um prémio sem os pedidos todos, o prémio <strong>fica à tua espera durante 30 dias</strong> e liberta-se sozinho assim que tiveres os pedidos. Na app vês quantos faltam («Faltam 2 pedidos…»).</li>
      <li>Se os 30 dias passarem sem os pedidos precisos, esse prémio expira.</li>
    </ul>
    <div class="aviso">
      <p><strong>Exemplo:</strong> a Ana chegou ao açaí do Goola (9,22 €, prémio médio). Nos últimos 30 dias fez 1 pedido de 14 € em produtos. Faltam-lhe 2 − 1 = <strong>1 pedido</strong> de pelo menos 10 € em produtos. Quando esse pedido for entregue e pago, o açaí fica livre para usar.</p>
    </div>

    <h2>5. Limite mensal de prémios</h2>
    <p>O Bora tem um limite mensal para o total de prémios que oferece. Quando esse limite é atingido, o teu prémio <strong>não se perde</strong>: fica guardado e fica disponível no mês seguinte. Na app aparece quando fica disponível.</p>

    <h2>6. Utilização justa</h2>
    <ul>
      <li>Os prémios e os tokens são pessoais, não se trocam por dinheiro e não se transferem para outra conta.</li>
      <li>Contas falsas, pedidos feitos para enganar a contagem ou qualquer abuso levam à anulação dos prémios e dos tokens, de acordo com os <a href="termos.html">Termos e Condições</a>.</li>
    </ul>

    <h2>7. Mudanças nas regras e nos prémios</h2>
    <p>O Bora pode mudar os prémios, os valores e estas regras. Qualquer mudança é publicada <strong>nesta página</strong>, com a data de atualização no topo. Os prémios que já levantaste mantêm-se válidos até ao fim do seu prazo.</p>

    <h2>8. Dúvidas</h2>
    <p>Escreve-nos para <a href="mailto:suporte@boraguarda.com?subject=Check-in%20di%C3%A1rio">suporte@boraguarda.com</a> ou fala connosco pelo <a href="https://wa.me/351937501673?text=Ol%C3%A1%21%20Tenho%20uma%20d%C3%BAvida%20sobre%20o%20check-in">WhatsApp 937 501 673</a>.</p>
</div></section>
<span data-portas-fim></span>
</main>"""
t = re.sub(r'<main>.*?</main>', lambda m: MAIN, t, count=1, flags=re.S)
open(f'{raiz}/regras-checkin.html', 'w', encoding='utf-8').write(t)
print('ok', len(t))
