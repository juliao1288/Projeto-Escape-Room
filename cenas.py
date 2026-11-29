"""
Desenhos das salas do jogo, feitos em SVG (desenho vetorial que o navegador entende).

Cada função devolve um texto SVG que o jogo.py coloca na página.
Os objetos clicáveis têm o atributo data-acao, que diz ao jogo o que fazer no clique:
    data-acao="porta-hub"   -> porta do salão central (data-indice = número da sala)
    data-acao="porta-final" -> porta-cofre do chefe
    data-acao="objeto"      -> objeto da sala (data-objeto = id do objeto)
    data-acao="saida"       -> porta de saída da sala (com teclado de senha)

Todas as cenas usam o mesmo tamanho: 800 x 500.
"""

import math

LARGURA = 800
ALTURA = 500


def svg(conteudo, classe=""):
    """Envolve o desenho numa tag <svg> do tamanho padrão."""
    return (
        f'<svg class="desenho {classe}" viewBox="0 0 {LARGURA} {ALTURA}" '
        f'preserveAspectRatio="xMidYMid slice" xmlns="http://www.w3.org/2000/svg">'
        f"{conteudo}</svg>"
    )


def objeto(id_objeto, desenho):
    """Um objeto clicável da sala."""
    return f'<g class="objeto" id="obj-{id_objeto}" data-acao="objeto" data-objeto="{id_objeto}">{desenho}</g>'


def marca(id_objeto, x, y):
    """Brilho que indica onde há um enigma; vira um 'visto' verde quando é resolvido."""
    return (
        f'<g class="marca" id="marca-{id_objeto}" transform="translate({x} {y})">'
        '<g class="faisca"><path d="M0 -11 L3 -3 L11 0 L3 3 L0 11 L-3 3 L-11 0 L-3 -3 Z"/></g>'
        '<g class="check"><circle r="13"/><path d="M-6 0 L-2 5 L7 -5"/></g>'
        "</g>"
    )


def escuridao(cor="#000"):
    """Camada escura por cima da sala. O jogo diminui a opacidade a cada acerto."""
    return f'<rect id="escuridao" class="escuridao" width="{LARGURA}" height="{ALTURA}" fill="{cor}" opacity="0.7"/>'


def teclado_parede(x, y):
    """Pequeno teclado numérico ao lado da porta de saída (com luz vermelha/verde)."""
    botoes = ""
    for linha in range(3):
        for coluna in range(3):
            botoes += f'<rect x="{x + 6 + coluna * 9}" y="{y + 16 + linha * 9}" width="6" height="6" rx="1" fill="#444"/>'
    return (
        f'<rect x="{x}" y="{y}" width="39" height="48" rx="4" fill="#1b1b1f" stroke="#555"/>'
        f'<rect x="{x + 6}" y="{y + 5}" width="27" height="7" rx="1" fill="#0c2a12"/>'
        f"{botoes}"
        f'<circle id="luz-saida" class="luz-saida" cx="{x + 32}" cy="{y + 43}" r="3"/>'
    )


def porta_saida(x_teclado, y_teclado, desenho):
    """Porta de saída da sala (clicável), com o teclado de senha ao lado."""
    return f'<g id="saida" class="saida" data-acao="saida">{desenho}{teclado_parede(x_teclado, y_teclado)}</g>'


def escuridao_e_marcas(cor, **enigmas):
    """Camada escura da sala + o brilho de cada enigma. Ex.: escuridao_e_marcas("#000", quadro=(645, 95))."""
    return escuridao(cor) + "".join(marca(id_objeto, x, y) for id_objeto, (x, y) in enigmas.items())


def lampiao(x, y, comprimento=60):
    """Lampião pendurado por uma corrente, com brilho."""
    return (
        f'<circle class="brilho-luz" cx="{x}" cy="{y + comprimento + 18}" r="90" fill="url(#gradLuz)"/>'
        f'<line x1="{x}" y1="{y}" x2="{x}" y2="{y + comprimento}" stroke="#2b2118" stroke-width="3" stroke-dasharray="5 3"/>'
        f'<path d="M{x - 12} {y + comprimento} h24 l-4 8 h-16 z" fill="#3b2a1a"/>'
        f'<rect x="{x - 10}" y="{y + comprimento + 8}" width="20" height="24" rx="3" fill="#ffcf73" stroke="#3b2a1a" stroke-width="3"/>'
        f'<path d="M{x - 12} {y + comprimento + 32} h24 l-3 6 h-18 z" fill="#3b2a1a"/>'
    )


GRADIENTE_LUZ = (
    '<radialGradient id="gradLuz"><stop offset="0" stop-color="#ffcf73" stop-opacity="0.55"/>'
    '<stop offset="1" stop-color="#ffcf73" stop-opacity="0"/></radialGradient>'
)


# ===========================================================================
# SALÃO CENTRAL (o "hub" com as 4 portas e a porta-cofre do chefe)
# ===========================================================================
POSICOES_PORTAS = [95, 225, 575, 705]   # centro (x) de cada porta, da sala 1 até a 4
ALGARISMOS_ROMANOS = ["I", "II", "III", "IV"]


def porta_hub(indice, nome):
    x = POSICOES_PORTAS[indice]
    esquerda = x - 42
    return f"""
    <g id="porta-{indice}" class="porta-hub" data-acao="porta-hub" data-indice="{indice}">
        <circle class="aura-porta" cx="{x}" cy="300" r="85" fill="url(#gradPorta)"/>
        <path d="M{esquerda - 8} 390 V230 a50 50 0 0 1 100 0 V390 Z" fill="#2a2430" stroke="#4a4152" stroke-width="3"/>
        <path class="vao" d="M{esquerda} 390 V232 a42 42 0 0 1 84 0 V390 Z" fill="url(#gradVao)"/>
        <g class="folha">
            <path d="M{esquerda} 390 V232 a42 42 0 0 1 84 0 V390 Z" fill="#4b3424" stroke="#24180f" stroke-width="2"/>
            <line x1="{x - 14}" y1="200" x2="{x - 14}" y2="390" stroke="#2f2016" stroke-width="2"/>
            <line x1="{x + 14}" y1="200" x2="{x + 14}" y2="390" stroke="#2f2016" stroke-width="2"/>
            <circle cx="{x + 30}" cy="310" r="4" fill="#c9a24a"/>
            <text x="{x}" y="270" class="romano">{ALGARISMOS_ROMANOS[indice]}</text>
        </g>
        <circle class="lampada-porta" cx="{x}" cy="160" r="10"/>
        <text x="{x}" y="420" class="rotulo-porta">{nome}</text>
    </g>"""


def porta_final():
    encaixes = ""
    # Os 4 encaixes ao redor da porta-cofre (onde entram os itens das salas)
    for i, (dx, dy) in enumerate([(0, -78), (78, 0), (0, 78), (-78, 0)]):
        encaixes += f'<circle id="encaixe-{i}" class="encaixe" cx="{400 + dx}" cy="{265 + dy}" r="11"/>'
    raios = ""
    for angulo in range(0, 360, 45):
        raios += f'<rect x="396" y="205" width="8" height="40" rx="3" fill="#6d6f78" transform="rotate({angulo} 400 265)"/>'
    return f"""
    <g id="porta-final" class="porta-final" data-acao="porta-final">
        <circle class="aura-final" cx="400" cy="265" r="140" fill="url(#gradFinal)"/>
        <circle cx="400" cy="265" r="102" fill="#1a1a20" stroke="#3a3a44" stroke-width="6"/>
        <circle cx="400" cy="265" r="90" fill="url(#gradAco)" stroke="#2a2a30" stroke-width="3"/>
        {raios}
        <circle cx="400" cy="265" r="26" fill="#2a2a30" stroke="#8a8c96" stroke-width="4"/>
        <circle class="olho-cofre" cx="400" cy="265" r="9"/>
        {encaixes}
        <text x="400" y="420" class="rotulo-porta">O Cofre</text>
    </g>"""


def cena_hub(nomes_salas):
    portas = "".join(porta_hub(i, nome) for i, nome in enumerate(nomes_salas))
    tochas = ""
    for x in [160, 300, 500, 640]:
        tochas += (
            f'<circle cx="{x}" cy="150" r="60" fill="url(#gradLuz)" class="brilho-luz"/>'
            f'<rect x="{x - 4}" y="150" width="8" height="26" fill="#3b2a1a"/>'
            f'<path class="chama" d="M{x} 128 q9 12 0 24 q-9 -12 0 -24z" fill="#ffb347"/>'
        )
    return svg(f"""
    <defs>
        {GRADIENTE_LUZ}
        <pattern id="tijolos" width="60" height="30" patternUnits="userSpaceOnUse">
            <rect width="60" height="30" fill="#24202b"/>
            <path d="M0 0 H60 M0 15 H60 M30 0 V15 M0 15 V30 M60 15 V30" stroke="#17141b" stroke-width="2"/>
        </pattern>
        <radialGradient id="gradVao"><stop offset="0" stop-color="#fff1c9"/><stop offset="1" stop-color="#d98a2b"/></radialGradient>
        <radialGradient id="gradPorta"><stop offset="0" stop-color="#ffcf73" stop-opacity="0.45"/><stop offset="1" stop-color="#ffcf73" stop-opacity="0"/></radialGradient>
        <radialGradient id="gradFinal"><stop offset="0" stop-color="#ff3b3b" stop-opacity="0.5"/><stop offset="1" stop-color="#ff3b3b" stop-opacity="0"/></radialGradient>
        <radialGradient id="gradAco" cx="0.4" cy="0.35"><stop offset="0" stop-color="#9a9ca6"/><stop offset="1" stop-color="#3c3e46"/></radialGradient>
        <radialGradient id="gradChao" cx="0.5" cy="0"><stop offset="0" stop-color="#2d2733"/><stop offset="1" stop-color="#0b090d"/></radialGradient>
    </defs>
    <rect width="800" height="500" fill="url(#tijolos)"/>
    <rect width="800" height="120" fill="url(#gradChao)" opacity="0.6"/>
    <path d="M0 390 H800 V500 H0 Z" fill="url(#gradChao)"/>
    <ellipse cx="400" cy="440" rx="330" ry="45" fill="none" stroke="#3a3242" stroke-width="2"/>
    <text x="400" y="465" class="inscricao">n! · C(n,p) · A(n,p) · P(n)</text>
    {tochas}
    {portas}
    {porta_final()}
    """, "cena-hub")


# ===========================================================================
# SALA 1 - A CABANA (madeira e lampiões)
# ===========================================================================
def cena_cabana():
    troncos = ""
    for y in range(40, 380, 30):
        troncos += f'<rect x="-10" y="{y}" width="820" height="27" rx="13" fill="url(#gradTronco)"/>'
    tabuas = ""
    for x in range(-200, 1000, 70):
        tabuas += f'<line x1="400" y1="380" x2="{x}" y2="500" stroke="#1a0f07" stroke-width="2"/>'
    teto = ""
    for x in range(0, 800, 40):
        teto += f'<rect x="{x}" y="0" width="36" height="40" fill="#3d2513"/>'

    quadro = objeto("quadro", """
        <rect x="560" y="105" width="170" height="140" rx="6" fill="#6b4a1e" stroke="#c49a45" stroke-width="5"/>
        <rect x="575" y="120" width="140" height="110" fill="#1d120a"/>
        <g class="cartas-quadro">
            <rect x="582" y="127" width="38" height="46" fill="#7a2c1c"/><text x="601" y="156">3!</text>
            <rect x="626" y="127" width="38" height="46" fill="#a0461e"/><text x="645" y="156">C</text>
            <rect x="670" y="127" width="38" height="46" fill="#7a2c1c"/><text x="689" y="156">P</text>
            <rect x="582" y="178" width="38" height="46" fill="#a0461e"/><text x="601" y="207">A</text>
            <rect x="626" y="178" width="38" height="46" fill="#7a2c1c"/><text x="645" y="207">?</text>
            <rect x="670" y="178" width="38" height="46" fill="#a0461e"/><text x="689" y="207">n</text>
        </g>""")

    mesa = objeto("mesa", """
        <rect x="330" y="300" width="170" height="14" fill="#5a3519"/>
        <rect x="342" y="314" width="10" height="66" fill="#3d2410"/>
        <rect x="478" y="314" width="10" height="66" fill="#3d2410"/>
        <rect x="370" y="270" width="10" height="30" fill="#efe3c4"/>
        <path class="chama" d="M375 256 q7 8 0 15 q-7 -7 0 -15z" fill="#ffb347"/>
        <rect x="430" y="280" width="24" height="20" rx="3" fill="#8a6a4a"/>
        <path d="M454 284 q10 6 0 12" stroke="#8a6a4a" stroke-width="3" fill="none"/>""")

    barril = objeto("barril", """
        <ellipse cx="740" cy="318" rx="38" ry="10" fill="#4a2c14"/>
        <path d="M702 318 q-8 32 0 64 h76 q8 -32 0 -64 z" fill="#6b4220"/>
        <rect x="700" y="333" width="80" height="6" fill="#2b2b2b"/>
        <rect x="700" y="362" width="80" height="6" fill="#2b2b2b"/>""")

    ferradura = objeto("ferradura", """
        <path d="M118 128 a10 10 0 1 1 20 0 v8 h-5 v-8 a5 5 0 1 0 -10 0 v8 h-5 z" fill="#8f8f96" opacity="0.8"/>""")

    saida = porta_saida(205, 235, """
        <rect x="55" y="145" width="140" height="235" fill="#2a180b"/>
        <rect x="63" y="153" width="124" height="227" fill="#7a5a32" stroke="#3a2412" stroke-width="3"/>
        <rect x="75" y="168" width="100" height="85" fill="none" stroke="#4a2f16" stroke-width="3"/>
        <rect x="75" y="268" width="100" height="100" fill="none" stroke="#4a2f16" stroke-width="3"/>
        <rect x="100" y="185" width="50" height="12" fill="#1a0f07"/>
        <circle cx="175" cy="275" r="5" fill="#c9a24a"/>""")

    return svg(f"""
    <defs>
        {GRADIENTE_LUZ}
        <linearGradient id="gradTronco" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stop-color="#7a4a22"/><stop offset="0.5" stop-color="#5a3317"/><stop offset="1" stop-color="#2a160a"/>
        </linearGradient>
    </defs>
    <rect width="800" height="500" fill="#24140a"/>
    {troncos}
    {teto}
    <rect y="380" width="800" height="120" fill="#2e1b0d"/>
    {tabuas}
    {lampiao(260, 40)}
    {lampiao(320, 40, 45)}
    {saida}{quadro}{mesa}{barril}{ferradura}
    {escuridao_e_marcas("#0a0502", quadro=(645, 95))}
    """, "cena-sala tema-cabana")


# ===========================================================================
# SALA 2 - O VAGÃO DE TREM (carpete verde, madeira, cortinas)
# ===========================================================================
def cena_trem():
    janelas_esq = ""
    janelas_dir = ""
    for i, (x1, x2) in enumerate([(30, 110), (150, 210), (240, 280)]):
        y1 = 120 + i * 25
        y2 = 300 - i * 20
        janelas_esq += f'<polygon points="{x1},{y1} {x2},{y1 + 20} {x2},{y2 - 15} {x1},{y2}" fill="#16302a"/>'
        janelas_esq += f'<polygon points="{x1},{y1 - 10} {x1 + 25},{y1 - 3} {x1 + 25},{y2 + 3} {x1},{y2 + 10}" fill="#1f6b55"/>'
        janelas_dir += f'<polygon points="{800 - x1},{y1} {800 - x2},{y1 + 20} {800 - x2},{y2 - 15} {800 - x1},{y2}" fill="#16302a"/>'
        janelas_dir += f'<polygon points="{800 - x1},{y1 - 10} {775 - x1},{y1 - 3} {775 - x1},{y2 + 3} {800 - x1},{y2 + 10}" fill="#1f6b55"/>'
    losangos = ""
    for linha in range(6):
        y = 300 + linha * 34
        largura = 70 + linha * 60
        for k in range(-3, 4):
            cx = 400 + k * largura / 3.5
            losangos += f'<path d="M{cx} {y} l8 8 l-8 8 l-8 -8 z" fill="#2c8a6c" opacity="0.5"/>'

    malas = objeto("malas", """
        <rect x="40" y="410" width="170" height="60" rx="6" fill="#5a3a22" stroke="#2a1a0e" stroke-width="3"/>
        <rect x="55" y="365" width="140" height="48" rx="6" fill="#6e4a2c" stroke="#2a1a0e" stroke-width="3"/>
        <rect x="75" y="330" width="100" height="38" rx="5" fill="#4a5a3a" stroke="#1a220e" stroke-width="3"/>
        <rect x="110" y="320" width="30" height="10" rx="3" fill="none" stroke="#c9a24a" stroke-width="3"/>
        <rect x="120" y="432" width="14" height="14" fill="#c9a24a"/>""")

    livro = objeto("livro", """
        <path d="M290 455 l45 -18 l45 18 l-45 14 z" fill="#efe3c4" stroke="#8a7a5a" stroke-width="2"/>
        <line x1="335" y1="437" x2="335" y2="469" stroke="#8a7a5a" stroke-width="2"/>
        <rect x="392" y="440" width="20" height="24" rx="3" fill="#e0a93b"/>
        <text x="402" y="458" class="marcador">3</text>""")

    banco = objeto("banco", """
        <path d="M590 470 L620 330 L790 300 L800 470 Z" fill="#244a3c"/>
        <path d="M600 470 L612 400 L800 380 L800 470 Z" fill="#1c3a2f"/>
        <path d="M620 330 L790 300" stroke="#c9a24a" stroke-width="4"/>""")

    lustre = objeto("lustre", """
        <line x1="400" y1="40" x2="400" y2="80" stroke="#c9a24a" stroke-width="3"/>
        <path d="M360 95 q40 -25 80 0" stroke="#c9a24a" stroke-width="4" fill="none"/>
        <circle cx="360" cy="100" r="8" fill="#fff2d0"/><circle cx="400" cy="88" r="8" fill="#fff2d0"/><circle cx="440" cy="100" r="8" fill="#fff2d0"/>""")

    bilhete = objeto("bilhete", """
        <rect x="655" y="476" width="30" height="14" rx="2" fill="#d9b85a" opacity="0.75" transform="rotate(-12 670 483)"/>""")

    saida = porta_saida(450, 220, """
        <rect x="355" y="160" width="90" height="140" fill="#3a2414"/>
        <rect x="362" y="166" width="76" height="134" fill="#245044" stroke="#1a120a" stroke-width="3"/>
        <rect x="370" y="175" width="26" height="40" fill="#8fd0c0" opacity="0.6"/>
        <rect x="404" y="175" width="26" height="40" fill="#8fd0c0" opacity="0.6"/>
        <circle cx="428" cy="240" r="3" fill="#c9a24a"/>""")

    return svg(f"""
    <defs>{GRADIENTE_LUZ}</defs>
    <rect width="800" height="500" fill="#2a1a0e"/>
    <polygon points="0,0 800,0 520,140 280,140" fill="#163a30"/>
    <polygon points="0,0 280,140 280,300 0,500" fill="#5a3a20"/>
    <polygon points="800,0 520,140 520,300 800,500" fill="#4e321b"/>
    <rect x="280" y="140" width="240" height="160" fill="#3e2816"/>
    <polygon points="280,300 520,300 800,500 0,500" fill="#1b5e48"/>
    {losangos}
    {janelas_esq}{janelas_dir}
    <circle cx="400" cy="100" r="140" fill="url(#gradLuz)" class="brilho-luz"/>
    {saida}{banco}{malas}{livro}{lustre}{bilhete}
    {escuridao_e_marcas("#020806", malas=(125, 310), livro=(335, 420))}
    """, "cena-sala tema-trem")


# ===========================================================================
# SALA 3 - O LABORATÓRIO (azulejos, lousa, frascos)
# ===========================================================================
def cena_laboratorio():
    azulejos = ""
    for y in range(0, 360, 40):
        for x in range(0, 800, 40):
            azulejos += f'<rect x="{x + 1}" y="{y + 1}" width="38" height="38" fill="#1d3b38"/>'
    piso = ""
    for y in range(360, 500, 35):
        for x in range(0, 800, 70):
            if (x // 70 + y // 35) % 2 == 0:
                piso += f'<rect x="{x}" y="{y}" width="70" height="35" fill="#162423"/>'

    lousa = objeto("lousa", """
        <rect x="50" y="70" width="270" height="180" rx="4" fill="#5a3a20"/>
        <rect x="60" y="80" width="250" height="160" fill="#1e3a2c"/>
        <g class="giz">
            <text x="75" y="112">C(n,p) = n! / p!(n-p)!</text>
            <text x="75" y="145">P(n) = n!</text>
            <text x="75" y="178">A(n,p) = n!/(n-p)!</text>
            <text x="75" y="215">BANANA → ?</text>
        </g>""")

    cores = ["#4cff7a", "#ff4f9a", "#4fc3ff", "#ffd24f", "#b06bff"]
    frascos = ""
    for prateleira in range(3):
        y = 120 + prateleira * 85
        frascos += f'<rect x="555" y="{y + 50}" width="210" height="8" fill="#5a4a3a"/>'
        for k in range(5):
            x = 570 + k * 40
            cor = cores[(k + prateleira) % 5]
            altura = 30 + ((k * 7 + prateleira * 5) % 16)
            frascos += (
                f'<rect x="{x}" y="{y + 50 - altura}" width="22" height="{altura}" rx="5" fill="{cor}" opacity="0.75"/>'
                f'<rect x="{x + 6}" y="{y + 40 - altura}" width="10" height="12" fill="#cfd8d6" opacity="0.6"/>'
            )
    estante = objeto("estante", f"""
        <rect x="548" y="90" width="224" height="270" fill="#2a2018" opacity="0.8"/>
        {frascos}""")

    tubo = objeto("tubo", """
        <rect x="140" y="340" width="300" height="16" fill="#4a3a2c"/>
        <rect x="150" y="356" width="12" height="80" fill="#33281e"/>
        <rect x="418" y="356" width="12" height="80" fill="#33281e"/>
        <path d="M250 340 v-60 h-10 v-10 h50 v10 h-10 v60 z" fill="#4cff7a" opacity="0.55"/>
        <circle class="bolha" cx="262" cy="320" r="4" fill="#bfffd0"/>
        <circle class="bolha b2" cx="270" cy="330" r="3" fill="#bfffd0"/>
        <circle class="bolha b3" cx="258" cy="335" r="2.5" fill="#bfffd0"/>""")

    microscopio = objeto("microscopio", """
        <rect x="165" y="330" width="50" height="10" fill="#666"/>
        <path d="M182 330 v-40 l18 -25 l8 6 l-16 22 v37 z" fill="#888"/>
        <rect x="195" y="255" width="12" height="20" fill="#aaa" transform="rotate(35 201 265)"/>""")

    ampulheta = objeto("ampulheta", """
        <path d="M735 330 h16 l-8 10 l8 10 h-16 l8 -10 z" fill="#d9b85a" opacity="0.7"/>""")

    saida = porta_saida(490, 200, """
        <rect x="360" y="110" width="120" height="220" fill="#1a2422"/>
        <rect x="368" y="118" width="104" height="212" fill="#5f6b6c" stroke="#2c3434" stroke-width="3"/>
        <rect x="380" y="135" width="80" height="50" fill="#9fd8cf" opacity="0.35"/>
        <path d="M380 210 h80 M380 250 h80" stroke="#3c4646" stroke-width="3"/>
        <path d="M400 290 l20 -20 l20 20" fill="#ffd24f" stroke="#222" stroke-width="2"/>""")

    return svg(f"""
    <defs>
        <radialGradient id="gradLuzVerde"><stop offset="0" stop-color="#7dffb0" stop-opacity="0.35"/><stop offset="1" stop-color="#7dffb0" stop-opacity="0"/></radialGradient>
    </defs>
    <rect width="800" height="500" fill="#10201e"/>
    {azulejos}
    <rect y="360" width="800" height="140" fill="#0e1716"/>
    {piso}
    <rect x="250" y="0" width="300" height="10" fill="#cfe"/>
    <circle cx="400" cy="20" r="200" fill="url(#gradLuzVerde)" class="brilho-luz"/>
    {saida}{lousa}{estante}{tubo}{microscopio}{ampulheta}
    {escuridao_e_marcas("#010605", lousa=(185, 60), estante=(660, 80))}
    """, "cena-sala tema-lab")


# ===========================================================================
# SALA 4 - A NAVE ESPACIAL (neon, reator, painel)
# ===========================================================================
def cena_nave():
    paineis = ""
    for x in range(0, 800, 100):
        paineis += f'<rect x="{x + 4}" y="40" width="92" height="330" rx="6" fill="#2a2d44" stroke="#3a3e5c" stroke-width="2"/>'
    estrelas = ""
    for i in range(18):
        estrelas += f'<circle cx="{70 + (i * 37) % 140}" cy="{130 + (i * 53) % 140}" r="{1 + i % 2}" fill="#fff"/>'

    janela = objeto("janela", f"""
        <circle cx="140" cy="200" r="92" fill="#3a3e5c"/>
        <circle cx="140" cy="200" r="80" fill="#070816"/>
        {estrelas}
        <circle cx="170" cy="225" r="28" fill="#ff7a59"/>
        <ellipse cx="170" cy="225" rx="44" ry="8" fill="none" stroke="#ffc2a8" stroke-width="3"/>
        <circle cx="140" cy="200" r="80" fill="none" stroke="#7fd0ff" stroke-width="3"/>""")

    reator = objeto("reator", """
        <rect x="350" y="40" width="100" height="40" rx="6" fill="#4a4e6a"/>
        <rect x="350" y="400" width="100" height="60" rx="6" fill="#4a4e6a"/>
        <rect x="370" y="80" width="60" height="320" rx="10" fill="#0b1030" stroke="#9aa6ff" stroke-width="3"/>
        <rect class="energia" x="382" y="90" width="36" height="300" rx="8" fill="#7f5cff"/>
        <circle cx="400" cy="430" r="14" fill="#1a1e33" stroke="#7fd0ff" stroke-width="3"/>""")

    painel = objeto("painel", """
        <path d="M545 420 l20 -110 h200 l20 110 z" fill="#3a3e5c" stroke="#7fd0ff" stroke-width="2"/>
        <rect x="575" y="322" width="180" height="40" rx="4" fill="#0b1030"/>
        <path class="grafico" d="M580 350 l20 -12 l20 8 l20 -16 l20 10 l20 -6 l20 4 l20 -14 l20 8" stroke="#4cff7a" stroke-width="2" fill="none"/>
        <circle cx="590" cy="390" r="8" fill="#ff4f9a" class="pisca"/>
        <circle cx="620" cy="390" r="8" fill="#ffd24f"/>
        <circle cx="650" cy="390" r="8" fill="#4cff7a" class="pisca p2"/>
        <rect x="680" y="382" width="60" height="16" rx="3" fill="#7fd0ff"/>""")

    caixa = objeto("caixa", """
        <rect x="235" y="380" width="90" height="80" rx="4" fill="#5a5e78" stroke="#2a2d44" stroke-width="3"/>
        <path d="M235 380 l90 80 M325 380 l-90 80" stroke="#2a2d44" stroke-width="3"/>
        <rect x="258" y="410" width="44" height="18" fill="#ffd24f"/>""")

    robo = objeto("robo", """
        <rect x="748" y="452" width="26" height="20" rx="4" fill="#9aa6ff" opacity="0.75"/>
        <circle cx="756" cy="460" r="3" fill="#4cff7a"/><circle cx="766" cy="460" r="3" fill="#4cff7a"/>
        <line x1="761" y1="452" x2="761" y2="444" stroke="#9aa6ff" stroke-width="2"/>""")

    saida = porta_saida(560, 150, """
        <rect x="610" y="70" width="140" height="220" rx="8" fill="#1a1e33" stroke="#7fd0ff" stroke-width="3"/>
        <rect x="620" y="80" width="58" height="200" fill="#4a4e6a"/>
        <rect x="682" y="80" width="58" height="200" fill="#4a4e6a"/>
        <path d="M640 120 l20 20 l-20 20 M720 120 l-20 20 l20 20" stroke="#ffd24f" stroke-width="4" fill="none"/>""")

    return svg(f"""
    <defs>
        <radialGradient id="gradNeon"><stop offset="0" stop-color="#b06bff" stop-opacity="0.45"/><stop offset="1" stop-color="#b06bff" stop-opacity="0"/></radialGradient>
    </defs>
    <rect width="800" height="500" fill="#14162a"/>
    {paineis}
    <rect y="0" width="800" height="40" fill="#0d0f1f"/>
    <rect y="30" width="800" height="5" fill="#7fd0ff" class="neon"/>
    <rect y="370" width="800" height="130" fill="#0d0f1f"/>
    <rect y="372" width="800" height="4" fill="#b06bff" class="neon"/>
    <circle cx="400" cy="250" r="260" fill="url(#gradNeon)" class="brilho-luz"/>
    {saida}{janela}{reator}{painel}{caixa}{robo}
    {escuridao_e_marcas("#02020a", janela=(140, 100), reator=(400, 30), painel=(665, 300))}
    """, "cena-sala tema-nave")


# ===========================================================================
# CHEFE - O CONTADOR (personagem original do jogo)
# ===========================================================================
def efeitos_derrota_chefe():
    """Elementos que só aparecem na animação final (máscara quebrando, cartas voando, luz).
    Cada peça recebe --dx, --dy (para onde vai) e --r (quanto gira), usados pelo CSS."""

    # Pedaços da máscara: a elipse é dividida em 8 fatias, como uma pizza
    fragmentos = ""
    for k in range(8):
        a0 = math.radians(k * 45)
        a1 = math.radians((k + 1) * 45)
        meio = (a0 + a1) / 2
        pontos = [(400, 205)]
        for a in (a0, meio, a1):
            pontos.append((400 + 82 * math.cos(a), 205 + 100 * math.sin(a)))
        texto_pontos = " ".join(f"{x:.0f},{y:.0f}" for x, y in pontos)
        dx = 170 * math.cos(meio)
        dy = 150 * math.sin(meio) + 60     # todos caem um pouco
        giro = 90 if k % 2 == 0 else -110
        fragmentos += (
            f'<polygon class="fragmento" points="{texto_pontos}" fill="url(#gradMascara)" '
            f'stroke="#6a5a44" stroke-width="2" style="--dx:{dx:.0f}px; --dy:{dy:.0f}px; --r:{giro}deg"/>'
        )

    # Cartas que saem voando da mesa
    simbolos = ["n!", "C", "A", "P", "?", "Σ", "n!", "C", "A", "P"]
    cartas = ""
    for k, simbolo in enumerate(simbolos):
        angulo = math.radians(-160 + k * 15)
        dx = 340 * math.cos(angulo)
        dy = 320 * math.sin(angulo)
        giro = (k * 73) % 360 - 180
        cartas += (
            f'<g class="carta-voando" style="--dx:{dx:.0f}px; --dy:{dy:.0f}px; --r:{giro}deg; '
            f'animation-delay:{1.3 + k * 0.06:.2f}s">'
            f'<rect x="384" y="350" width="32" height="46" rx="3" fill="#e8dcc0" stroke="#5a1a1a" stroke-width="2"/>'
            f'<text x="400" y="379" class="simbolo-carta pequeno">{simbolo}</text></g>'
        )

    # Faíscas douradas subindo
    faiscas = ""
    for k in range(18):
        x = 300 + (k * 37) % 200
        y = 180 + (k * 53) % 160
        faiscas += (
            f'<circle class="particula" cx="{x}" cy="{y}" r="{2 + k % 3}" '
            f'style="--dy:{-120 - (k * 29) % 140}px; animation-delay:{1.0 + (k % 6) * 0.15:.2f}s"/>'
        )

    return f"""
    <g class="efeitos-derrota">
        <circle class="luz-final" cx="400" cy="215" r="70" fill="url(#gradLuzFinal)"/>
        {fragmentos}
        {cartas}
        {faiscas}
    </g>"""


def cena_chefe():
    correntes = ""
    for x in [80, 190, 610, 720]:
        correntes += f'<line x1="{x}" y1="0" x2="{x}" y2="{150 + (x % 7) * 15}" stroke="#2a2226" stroke-width="5" stroke-dasharray="10 5"/>'
    velas = ""
    for x in [150, 230, 570, 650]:
        velas += (
            f'<circle class="brilho-vela" cx="{x}" cy="365" r="55" fill="url(#gradVela)"/>'
            f'<rect x="{x - 7}" y="365" width="14" height="40" fill="#e8dcc0"/>'
            f'<path class="chama" d="M{x} 345 q8 10 0 20 q-8 -10 0 -20z" fill="#ffb347"/>'
        )
    cartas = ""
    for i, simbolo in enumerate(["n!", "C", "A", "P"]):
        angulo = -24 + i * 16
        cartas += (
            f'<g transform="rotate({angulo} 400 470)">'
            f'<rect x="376" y="355" width="48" height="68" rx="4" fill="#e8dcc0" stroke="#5a1a1a" stroke-width="2"/>'
            f'<text x="400" y="397" class="simbolo-carta">{simbolo}</text></g>'
        )
    return svg(f"""
    <defs>
        <radialGradient id="gradVela"><stop offset="0" stop-color="#ff9a3b" stop-opacity="0.45"/><stop offset="1" stop-color="#ff9a3b" stop-opacity="0"/></radialGradient>
        <radialGradient id="gradFundoChefe" cx="0.5" cy="0.35"><stop offset="0" stop-color="#3a0d10"/><stop offset="1" stop-color="#050203"/></radialGradient>
        <radialGradient id="gradMascara" cx="0.45" cy="0.35"><stop offset="0" stop-color="#efe4cc"/><stop offset="1" stop-color="#a89878"/></radialGradient>
        <radialGradient id="gradLuzFinal"><stop offset="0" stop-color="#fffbe8"/><stop offset="0.4" stop-color="#ffe7a8" stop-opacity="0.9"/><stop offset="1" stop-color="#ffcf73" stop-opacity="0"/></radialGradient>
    </defs>
    <rect width="800" height="500" fill="url(#gradFundoChefe)"/>
    {correntes}
    <g id="chefe" class="chefe">
        <!-- capuz e corpo -->
        <g class="corpo-chefe">
            <path d="M400 40 C300 40 250 130 245 230 C240 320 200 360 170 390 H630 C600 360 560 320 555 230 C550 130 500 40 400 40 Z" fill="#14080a"/>
            <path d="M400 40 C300 40 250 130 245 230" stroke="#6a1a1a" stroke-width="4" fill="none" opacity="0.7"/>
            <path d="M400 40 C500 40 550 130 555 230" stroke="#6a1a1a" stroke-width="4" fill="none" opacity="0.7"/>
        </g>
        <!-- máscara de osso -->
        <g class="mascara">
            <ellipse cx="400" cy="205" rx="82" ry="100" fill="url(#gradMascara)"/>
            <circle cx="380" cy="135" r="6" fill="#3a2a20"/>
            <circle cx="400" cy="125" r="6" fill="#3a2a20"/>
            <circle cx="420" cy="115" r="6" fill="#3a2a20"/>
            <path d="M345 190 q20 -18 42 0 q-20 14 -42 0z" fill="#120606"/>
            <path d="M413 190 q22 -18 42 0 q-22 14 -42 0z" fill="#120606"/>
            <circle class="olho" cx="366" cy="190" r="6"/>
            <circle class="olho" cx="434" cy="190" r="6"/>
            <path d="M355 255 q45 25 90 0" stroke="#3a2a20" stroke-width="4" fill="none"/>
            <path d="M365 252 l6 12 M380 258 l4 12 M400 261 v12 M420 258 l-4 12 M435 252 l-6 12" stroke="#3a2a20" stroke-width="3"/>
            <!-- rachaduras: aparecem a cada acerto -->
            <path class="rachadura r1" d="M340 170 l25 15 l-8 20 l20 12" />
            <path class="rachadura r2" d="M460 150 l-20 25 l12 18 l-18 22" />
            <path class="rachadura r3" d="M400 110 l-6 40 l14 25 l-10 30 l10 30" />
            <path class="rachadura r4" d="M330 230 l40 -5 l20 25 l30 -10 l40 15 l20 -20" />
        </g>
        <!-- mãos ossudas -->
        <g class="maos">
            <path d="M285 380 q10 -40 40 -45 l10 30 M295 380 l-5 -35 M310 380 l0 -42" stroke="#d8cbb0" stroke-width="7" fill="none" stroke-linecap="round"/>
            <path d="M515 380 q-10 -40 -40 -45 l-10 30 M505 380 l5 -35 M490 380 l0 -42" stroke="#d8cbb0" stroke-width="7" fill="none" stroke-linecap="round"/>
        </g>
    </g>
    <rect x="0" y="400" width="800" height="100" fill="#2a1408"/>
    <rect x="0" y="400" width="800" height="8" fill="#4a2410"/>
    {velas}
    <g class="cartas-mesa">{cartas}</g>
    {efeitos_derrota_chefe()}
    """, "cena-chefe")
