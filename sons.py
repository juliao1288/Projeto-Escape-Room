"""
Efeitos sonoros e músicas do jogo, gerados pelo próprio navegador (Web Audio).
Não precisa de nenhum arquivo de áudio: cada som é uma sequência de "notas"
com frequência (Hz), duração (segundos) e tipo de onda.

Tipos de onda: "sine" (suave), "triangle" (flauta), "square" (videogame),
"sawtooth" (áspero, bom para sintetizador e baixo).

Se o navegador não suportar áudio, os sons simplesmente não tocam
(o jogo continua funcionando normalmente).
"""
import asyncio

from js import window  # type: ignore  (só existe no navegador)

ligado = True
_contexto = None  # o "aparelho de som" do navegador; criado no primeiro som


def _pegar_contexto():
    global _contexto
    if _contexto is None:
        _contexto = window.AudioContext.new()
    if _contexto.state == "suspended":
        _contexto.resume()
    return _contexto


def _nota(inicio, frequencia, duracao, tipo="sine", volume=0.2, frequencia_final=None, destino=None, ataque=0.005):
    """Agenda uma nota para tocar no instante 'inicio' (relógio do áudio, em segundos)."""
    contexto = _pegar_contexto()

    oscilador = contexto.createOscillator()
    oscilador.type = tipo
    oscilador.frequency.setValueAtTime(frequencia, inicio)
    if frequencia_final:
        # a frequência "escorrega" até frequencia_final (ex.: rangido da porta)
        oscilador.frequency.exponentialRampToValueAtTime(frequencia_final, inicio + duracao)

    # volume: sobe rápido (ataque) e depois vai sumindo até o fim da nota
    ganho = contexto.createGain()
    ganho.gain.setValueAtTime(0.0001, inicio)
    ganho.gain.linearRampToValueAtTime(volume, inicio + ataque)
    ganho.gain.exponentialRampToValueAtTime(0.0001, inicio + duracao)

    oscilador.connect(ganho)
    ganho.connect(destino if destino else contexto.destination)
    oscilador.start(inicio)
    oscilador.stop(inicio + duracao + 0.05)


def tocar_nota(frequencia, duracao, atraso=0.0, tipo="sine", volume=0.2, frequencia_final=None):
    """Efeito sonoro: toca uma nota daqui a 'atraso' segundos."""
    if not ligado:
        return
    try:
        inicio = _pegar_contexto().currentTime + atraso
        _nota(inicio, frequencia, duracao, tipo, volume, frequencia_final)
    except Exception:
        pass  # sem som, mas o jogo segue


# ===========================================================================
# EFEITOS SONOROS
# ===========================================================================
def acerto():
    tocar_nota(660, 0.12)
    tocar_nota(880, 0.25, atraso=0.1)


def erro():
    tocar_nota(180, 0.35, tipo="sawtooth", volume=0.12)
    tocar_nota(120, 0.4, atraso=0.15, tipo="sawtooth", volume=0.12)


def dica():
    tocar_nota(520, 0.08, tipo="triangle")
    tocar_nota(780, 0.15, atraso=0.08, tipo="triangle")


def cadeado():
    tocar_nota(1500, 0.05, tipo="square", volume=0.08)
    tocar_nota(900, 0.08, atraso=0.07, tipo="square", volume=0.08)


def porta():
    # rangido: onda "serrote" grave que desce de frequência
    tocar_nota(140, 1.1, atraso=0.3, tipo="sawtooth", volume=0.06, frequencia_final=70)


def tique():
    tocar_nota(1000, 0.04, tipo="square", volume=0.05)


def item():
    for i, freq in enumerate([784, 988, 1175]):
        tocar_nota(freq, 0.18, atraso=i * 0.08, tipo="triangle", volume=0.15)


def combo():
    for i, freq in enumerate([523, 659, 784, 1047, 1319]):
        tocar_nota(freq, 0.12, atraso=i * 0.06, tipo="square", volume=0.06)


def tecla():
    tocar_nota(1200, 0.05, tipo="square", volume=0.05)


def risada():
    # risada grave do chefe: notas "serrote" descendo, uma atrás da outra
    for i, freq in enumerate([220, 200, 180, 160, 140]):
        tocar_nota(freq, 0.14, atraso=0.2 + i * 0.13, tipo="sawtooth", volume=0.08, frequencia_final=freq * 0.8)


def chefe_derrotado():
    # vidro trincando (notas agudas e curtas, descendo)...
    for i, f in enumerate([2400, 1900, 2600, 1500, 2100, 1200]):
        tocar_nota(f, 0.08, atraso=0.9 + i * 0.05, tipo="square", volume=0.04)
    # ...brilho mágico subindo...
    for i, nota in enumerate(["C5", "E5", "G5", "C6", "E6", "G6"]):
        tocar_nota(freq(nota), 0.5, atraso=1.4 + i * 0.12, tipo="sine", volume=0.08)
    # ...e um acorde suave de alívio
    for nota in ["C4", "E4", "G4", "C5"]:
        tocar_nota(freq(nota), 2.5, atraso=2.4, tipo="triangle", volume=0.07)


def vitoria():
    for i, freq in enumerate([523, 659, 784, 1047]):
        tocar_nota(freq, 0.3, atraso=i * 0.15, tipo="triangle")


def derrota():
    for i, freq in enumerate([392, 330, 262, 196]):
        tocar_nota(freq, 0.4, atraso=i * 0.22, tipo="triangle", volume=0.15)


# ===========================================================================
# MÚSICAS AMBIENTE
# ===========================================================================
# Distância (em semitons) de cada nota até o Lá (A)
SEMITONS = {"C": -9, "C#": -8, "Db": -8, "D": -7, "D#": -6, "Eb": -6, "E": -5, "F": -4,
            "F#": -3, "Gb": -3, "G": -2, "G#": -1, "Ab": -1, "A": 0, "A#": 1, "Bb": 1, "B": 2}


def freq(nome):
    """Converte o nome de uma nota em frequência. Ex.: 'A4' -> 440 Hz, 'C3' -> 130,8 Hz."""
    letra, oitava = nome[:-1], int(nome[-1])
    return 440 * 2 ** ((SEMITONS[letra] + (oitava - 4) * 12) / 12)


def arpejo(acordes, notas_por_acorde, batidas_por_acorde, duracao=0.9):
    """Monta uma lista de notas tocando os acordes 'quebrados', uma nota de cada vez."""
    notas = []
    passo = batidas_por_acorde / notas_por_acorde
    for i, acorde in enumerate(acordes):
        for k in range(notas_por_acorde):
            notas.append((i * batidas_por_acorde + k * passo, acorde[k % len(acorde)], passo * duracao))
    return notas


def repetir(padrao, vezes, batidas_do_padrao):
    """Repete um pequeno padrão de notas várias vezes seguidas."""
    notas = []
    for v in range(vezes):
        for inicio, nota, duracao in padrao:
            notas.append((v * batidas_do_padrao + inicio, nota, duracao))
    return notas


# Cada música: andamento (bpm), tamanho do loop (em batidas) e as "faixas" (instrumentos).
# Cada nota é: (batida em que começa, nome da nota, duração em batidas)
MUSICAS = {
    # Salão central: misterioso, lento, em Lá menor
    "hub": {
        "bpm": 66, "batidas": 16,
        "faixas": [
            {"tipo": "sine", "volume": 0.07, "ataque": 0.3,
             "notas": [(0, "A2", 4), (4, "F2", 4), (8, "D2", 4), (12, "E2", 4)]},
            {"tipo": "triangle", "volume": 0.05, "ataque": 0.02,
             "notas": arpejo([["A3", "C4", "E4", "C4"], ["F3", "A3", "C4", "A3"],
                              ["D3", "F3", "A3", "F3"], ["E3", "G#3", "B3", "G#3"]], 4, 4)},
        ],
    },
    # Cabana: violão "dedilhado", tom folclórico em Ré menor
    "cabana": {
        "bpm": 96, "batidas": 16,
        "faixas": [
            {"tipo": "sine", "volume": 0.08, "ataque": 0.01,
             "notas": [(0, "D2", 2), (2, "A2", 2), (4, "C2", 2), (6, "G2", 2),
                       (8, "Bb1", 2), (10, "F2", 2), (12, "A1", 2), (14, "E2", 2)]},
            {"tipo": "triangle", "volume": 0.05, "ataque": 0.005,
             "notas": arpejo([["D3", "A3", "D4", "F4"], ["C3", "G3", "C4", "E4"],
                              ["Bb2", "F3", "Bb3", "D4"], ["A2", "E3", "A3", "C#4"]], 8, 4, 0.6)},
            {"tipo": "square", "volume": 0.012, "ataque": 0.02,
             "notas": [(0, "A4", 1.5), (1.5, "F4", 0.5), (2, "D4", 2), (4, "E4", 1.5), (5.5, "G4", 0.5),
                       (6, "E4", 2), (8, "D4", 1.5), (9.5, "F4", 0.5), (10, "Bb4", 2), (12, "A4", 3)]},
        ],
    },
    # Vagão: valsa em Sol maior (3 tempos) com o "tchuc-tchuc" do trem
    "trem": {
        "bpm": 138, "batidas": 12,
        "faixas": [
            {"tipo": "sine", "volume": 0.08, "ataque": 0.01,
             "notas": [(0, "G2", 1), (3, "C3", 1), (6, "D3", 1), (9, "G2", 1)]},
            {"tipo": "triangle", "volume": 0.04, "ataque": 0.01,
             "notas": repetir([(1, "B3", 0.6), (1, "D4", 0.6), (2, "B3", 0.6), (2, "D4", 0.6)], 1, 3)
                      + repetir([(4, "C4", 0.6), (4, "E4", 0.6), (5, "C4", 0.6), (5, "E4", 0.6)], 1, 3)
                      + repetir([(7, "C4", 0.6), (7, "F#4", 0.6), (8, "C4", 0.6), (8, "F#4", 0.6)], 1, 3)
                      + repetir([(10, "B3", 0.6), (10, "D4", 0.6), (11, "B3", 0.6), (11, "D4", 0.6)], 1, 3)},
            {"tipo": "triangle", "volume": 0.035, "ataque": 0.02,
             "notas": [(0, "D5", 2), (2, "B4", 1), (3, "E5", 2), (5, "C5", 1),
                       (6, "A4", 1.5), (7.5, "B4", 0.5), (8, "C5", 1), (9, "B4", 3)]},
            {"tipo": "square", "volume": 0.01, "ataque": 0.002,
             "notas": repetir([(0, "E2", 0.15), (0.5, "E2", 0.1)], 12, 1)},
        ],
    },
    # Laboratório: estranho, escala de tons inteiros
    "lab": {
        "bpm": 72, "batidas": 16,
        "faixas": [
            {"tipo": "sine", "volume": 0.05, "ataque": 0.5,
             "notas": [(0, "C2", 8), (0, "F#2", 8), (8, "D2", 8), (8, "G#2", 8)]},
            {"tipo": "sine", "volume": 0.045, "ataque": 0.01,
             "notas": arpejo([["C4", "E4", "G#4", "D5", "A#4", "F#4"]] * 2
                             + [["D4", "F#4", "A#4", "E5", "C5", "G#4"]] * 2, 6, 4, 0.7)},
        ],
    },
    # Nave: sintetizador espacial em Mi menor
    "nave": {
        "bpm": 112, "batidas": 16,
        "faixas": [
            {"tipo": "sawtooth", "volume": 0.012, "ataque": 0.4,
             "notas": [(0, n, 4) for n in ["E3", "G3", "B3"]] + [(4, n, 4) for n in ["C3", "E3", "G3"]]
                      + [(8, n, 4) for n in ["G3", "B3", "D4"]] + [(12, n, 4) for n in ["D3", "F#3", "A3"]]},
            {"tipo": "sawtooth", "volume": 0.03, "ataque": 0.01,
             "notas": repetir([(0, "E2", 0.4), (0.5, "E2", 0.4)], 4, 1)
                      + [(4 + b, n, 0.4) for b, n in [(0, "C2"), (0.5, "C2"), (1, "C2"), (1.5, "C2"), (2, "C2"), (2.5, "C2"), (3, "C2"), (3.5, "C2")]]
                      + [(8 + b, n, 0.4) for b, n in [(0, "G2"), (0.5, "G2"), (1, "G2"), (1.5, "G2"), (2, "G2"), (2.5, "G2"), (3, "G2"), (3.5, "G2")]]
                      + [(12 + b, n, 0.4) for b, n in [(0, "D2"), (0.5, "D2"), (1, "D2"), (1.5, "D2"), (2, "D2"), (2.5, "D2"), (3, "D2"), (3.5, "D2")]]},
            {"tipo": "square", "volume": 0.018, "ataque": 0.003,
             "notas": arpejo([["E4", "G4", "B4", "E5"], ["C4", "E4", "G4", "C5"],
                              ["G4", "B4", "D5", "G5"], ["D4", "F#4", "A4", "D5"]], 16, 4, 0.5)},
        ],
    },
    # Chefe: tenso e rápido, em Dó menor, com baixo insistente
    "chefe": {
        "bpm": 132, "batidas": 16,
        "faixas": [
            {"tipo": "sawtooth", "volume": 0.05, "ataque": 0.005,
             "notas": repetir([(0, "C2", 0.4), (0.5, "C2", 0.4), (1, "C3", 0.4), (1.5, "C2", 0.4),
                               (2, "Eb2", 0.4), (2.5, "C2", 0.4), (3, "F#2", 0.4), (3.5, "G2", 0.4)], 3, 4)
                      + [(12, "Ab1", 0.4), (12.5, "Ab1", 0.4), (13, "Ab2", 0.4), (13.5, "Ab1", 0.4),
                         (14, "G1", 0.4), (14.5, "G1", 0.4), (15, "G2", 0.4), (15.5, "B1", 0.4)]},
            {"tipo": "square", "volume": 0.02, "ataque": 0.005,
             "notas": [(0, n, 0.5) for n in ["C4", "Eb4", "G4"]] + [(4, n, 0.5) for n in ["C4", "Eb4", "G4"]]
                      + [(8, n, 0.5) for n in ["C4", "Eb4", "F#4"]] + [(12, n, 0.5) for n in ["B3", "D4", "G4"]]},
            {"tipo": "triangle", "volume": 0.04, "ataque": 0.01,
             "notas": [(0, "G5", 1), (1, "F#5", 0.5), (1.5, "G5", 0.5), (2, "Ab5", 2),
                       (4, "G5", 1), (5, "Eb5", 1), (6, "D5", 2),
                       (8, "C5", 1), (9, "Eb5", 1), (10, "F#5", 2),
                       (12, "G5", 1.5), (13.5, "Ab5", 0.5), (14, "B5", 2)]},
            {"tipo": "sine", "volume": 0.09, "ataque": 0.002,
             "notas": repetir([(0, "C2", 0.25), (2, "C2", 0.25)], 4, 4)},
        ],
    },
}

tema_atual = None     # nome da música que está tocando
_tarefa = None        # o laço que repete a música
_canal = None         # "volume geral" da música (para poder silenciar na hora)


def _agendar_loop(musica, inicio, canal):
    """Agenda todas as notas de uma volta da música, a partir de 'inicio'. Devolve a duração."""
    segundos_por_batida = 60 / musica["bpm"]
    for faixa in musica["faixas"]:
        for batida, nota, duracao in faixa["notas"]:
            _nota(inicio + batida * segundos_por_batida, freq(nota), duracao * segundos_por_batida,
                  faixa["tipo"], faixa["volume"], destino=canal, ataque=faixa.get("ataque", 0.01))
    return musica["batidas"] * segundos_por_batida


async def _laco_musica(nome, canal):
    """Repete a música para sempre, agendando cada volta um pouco antes da anterior acabar."""
    contexto = _pegar_contexto()
    proxima = contexto.currentTime + 0.1
    while True:
        duracao = _agendar_loop(MUSICAS[nome], proxima, canal)
        proxima += duracao
        await asyncio.sleep(max(0.1, proxima - contexto.currentTime - 0.5))


async def _desligar_canal(canal, espera):
    """Depois do 'fade out', desconecta o canal: nenhuma nota antiga toca mais."""
    await asyncio.sleep(espera)
    try:
        canal.disconnect()
    except Exception:
        pass


def parar_musica():
    """Para a música atual (com um pequeno 'fade out' de meio segundo)."""
    global _tarefa, _canal
    if _tarefa:
        _tarefa.cancel()
        _tarefa = None
    if _canal:
        canal_antigo = _canal
        _canal = None
        try:
            agora = _pegar_contexto().currentTime
            volume = canal_antigo.gain
            volume.cancelScheduledValues(agora)        # apaga as mudanças de volume agendadas
            volume.setValueAtTime(volume.value, agora)  # parte do volume atual...
            volume.linearRampToValueAtTime(0, agora + 0.5)  # ...e vai a zero em 0,5 s
            asyncio.ensure_future(_desligar_canal(canal_antigo, 0.6))
        except Exception:
            # se algo der errado no fade, corta a música antiga na hora
            try:
                canal_antigo.disconnect()
            except Exception:
                pass


def musica(nome):
    """Toca a música de um ambiente: 'hub', 'cabana', 'trem', 'lab', 'nave' ou 'chefe'."""
    global tema_atual, _tarefa, _canal
    if nome == tema_atual and _tarefa:
        return  # já está tocando
    parar_musica()
    tema_atual = nome
    if not ligado:
        return
    try:
        contexto = _pegar_contexto()
        _canal = contexto.createGain()
        _canal.gain.setValueAtTime(0, contexto.currentTime)
        _canal.gain.linearRampToValueAtTime(1, contexto.currentTime + 1.5)  # entra devagar
        _canal.connect(contexto.destination)
        _tarefa = asyncio.ensure_future(_laco_musica(nome, _canal))
    except Exception:
        pass


def alternar_som():
    """Liga/desliga todos os sons e a música. Devolve True se ficou ligado."""
    global ligado, tema_atual
    ligado = not ligado
    if ligado:
        nome = tema_atual
        tema_atual = None   # para a função musica() não achar que já está tocando
        if nome:
            musica(nome)
    else:
        parar_musica()
    return ligado
