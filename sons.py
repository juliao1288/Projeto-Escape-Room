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
    if frequencia_final:   # a frequência "escorrega" até frequencia_final (ex.: rangido da porta)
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
        _nota(_pegar_contexto().currentTime + atraso, frequencia, duracao, tipo, volume, frequencia_final)
    except Exception:
        pass  # sem som, mas o jogo segue


def sequencia(frequencias, duracao, passo, atraso=0.0, **opcoes):
    """Toca as frequências uma depois da outra, com 'passo' segundos entre elas."""
    for i, frequencia in enumerate(frequencias):
        tocar_nota(frequencia, duracao, atraso + i * passo, **opcoes)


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


def porta():   # rangido: onda "serrote" grave que desce de frequência
    tocar_nota(140, 1.1, atraso=0.3, tipo="sawtooth", volume=0.06, frequencia_final=70)


def tique():
    tocar_nota(1000, 0.04, tipo="square", volume=0.05)


def tecla():
    tocar_nota(1200, 0.05, tipo="square", volume=0.05)


def item():
    sequencia([784, 988, 1175], 0.18, 0.08, tipo="triangle", volume=0.15)


def combo():
    sequencia([523, 659, 784, 1047, 1319], 0.12, 0.06, tipo="square", volume=0.06)


def vitoria():
    sequencia([523, 659, 784, 1047], 0.3, 0.15, tipo="triangle")


def derrota():
    sequencia([392, 330, 262, 196], 0.4, 0.22, tipo="triangle", volume=0.15)


def risada():   # risada grave do chefe: notas "serrote" descendo, uma atrás da outra
    for i, f in enumerate([220, 200, 180, 160, 140]):
        tocar_nota(f, 0.14, atraso=0.2 + i * 0.13, tipo="sawtooth", volume=0.08, frequencia_final=f * 0.8)


def chefe_derrotado():
    sequencia([2400, 1900, 2600, 1500, 2100, 1200], 0.08, 0.05, atraso=0.9, tipo="square", volume=0.04)  # vidro trincando
    sequencia([freq(n) for n in ["C5", "E5", "G5", "C6", "E6", "G6"]], 0.5, 0.12, atraso=1.4, volume=0.08)  # brilho subindo
    sequencia([freq(n) for n in ["C4", "E4", "G4", "C5"]], 2.5, 0, atraso=2.4, tipo="triangle", volume=0.07)  # acorde final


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


# Ajudantes para escrever as músicas. Cada nota é: (batida em que começa, nome da nota, duração em batidas)
def arpejo(acordes, notas_por_acorde, batidas_por_acorde, duracao=0.9):
    """Toca os acordes 'quebrados', uma nota de cada vez."""
    passo = batidas_por_acorde / notas_por_acorde
    return [(i * batidas_por_acorde + k * passo, acorde[k % len(acorde)], passo * duracao)
            for i, acorde in enumerate(acordes) for k in range(notas_por_acorde)]


def repetir(padrao, vezes, batidas_do_padrao):
    """Repete um pequeno padrão de notas várias vezes seguidas."""
    return [(v * batidas_do_padrao + inicio, nota, duracao) for v in range(vezes) for inicio, nota, duracao in padrao]


def acorde(batida, notas, duracao):
    """Várias notas tocando juntas na mesma batida. Ex.: acorde(0, "C4 E4 G4", 2)."""
    return [(batida, nota, duracao) for nota in notas.split()]


def baixo(raizes, batidas_por_nota, passo, duracao):
    """Linha de baixo: cada nota de 'raizes' é repetida durante suas batidas, a cada 'passo'."""
    vezes = int(batidas_por_nota / passo)
    return [(i * batidas_por_nota + k * passo, raiz, duracao) for i, raiz in enumerate(raizes) for k in range(vezes)]


def faixa(tipo, volume, ataque, notas):
    return {"tipo": tipo, "volume": volume, "ataque": ataque, "notas": notas}


# Cada música: andamento (bpm), tamanho da volta (em batidas) e as "faixas" (instrumentos).
MUSICAS = {
    # Salão central: misterioso, lento, em Lá menor
    "hub": {"bpm": 66, "batidas": 16, "faixas": [
        faixa("sine", 0.07, 0.3, baixo(["A2", "F2", "D2", "E2"], 4, 4, 4)),
        faixa("triangle", 0.05, 0.02, arpejo([["A3", "C4", "E4", "C4"], ["F3", "A3", "C4", "A3"],
                                              ["D3", "F3", "A3", "F3"], ["E3", "G#3", "B3", "G#3"]], 4, 4)),
    ]},
    # Cabana: violão "dedilhado", tom folclórico em Ré menor
    "cabana": {"bpm": 96, "batidas": 16, "faixas": [
        faixa("sine", 0.08, 0.01, baixo(["D2", "A2", "C2", "G2", "Bb1", "F2", "A1", "E2"], 2, 2, 2)),
        faixa("triangle", 0.05, 0.005, arpejo([["D3", "A3", "D4", "F4"], ["C3", "G3", "C4", "E4"],
                                               ["Bb2", "F3", "Bb3", "D4"], ["A2", "E3", "A3", "C#4"]], 8, 4, 0.6)),
        faixa("square", 0.012, 0.02, [(0, "A4", 1.5), (1.5, "F4", 0.5), (2, "D4", 2), (4, "E4", 1.5), (5.5, "G4", 0.5),
                                      (6, "E4", 2), (8, "D4", 1.5), (9.5, "F4", 0.5), (10, "Bb4", 2), (12, "A4", 3)]),
    ]},
    # Vagão: valsa em Sol maior (3 tempos) com o "tchuc-tchuc" do trem
    "trem": {"bpm": 138, "batidas": 12, "faixas": [
        faixa("sine", 0.08, 0.01, [(0, "G2", 1), (3, "C3", 1), (6, "D3", 1), (9, "G2", 1)]),
        faixa("triangle", 0.04, 0.01, [nota for compasso, notas in enumerate(["B3 D4", "C4 E4", "C4 F#4", "B3 D4"])
                                       for batida in (1, 2) for nota in acorde(compasso * 3 + batida, notas, 0.6)]),
        faixa("triangle", 0.035, 0.02, [(0, "D5", 2), (2, "B4", 1), (3, "E5", 2), (5, "C5", 1),
                                        (6, "A4", 1.5), (7.5, "B4", 0.5), (8, "C5", 1), (9, "B4", 3)]),
        faixa("square", 0.01, 0.002, repetir([(0, "E2", 0.15), (0.5, "E2", 0.1)], 12, 1)),
    ]},
    # Laboratório: estranho, escala de tons inteiros
    "lab": {"bpm": 72, "batidas": 16, "faixas": [
        faixa("sine", 0.05, 0.5, acorde(0, "C2 F#2", 8) + acorde(8, "D2 G#2", 8)),
        faixa("sine", 0.045, 0.01, arpejo([["C4", "E4", "G#4", "D5", "A#4", "F#4"]] * 2
                                          + [["D4", "F#4", "A#4", "E5", "C5", "G#4"]] * 2, 6, 4, 0.7)),
    ]},
    # Nave: sintetizador espacial em Mi menor
    "nave": {"bpm": 112, "batidas": 16, "faixas": [
        faixa("sawtooth", 0.012, 0.4, acorde(0, "E3 G3 B3", 4) + acorde(4, "C3 E3 G3", 4)
              + acorde(8, "G3 B3 D4", 4) + acorde(12, "D3 F#3 A3", 4)),
        faixa("sawtooth", 0.03, 0.01, baixo(["E2", "C2", "G2", "D2"], 4, 0.5, 0.4)),
        faixa("square", 0.018, 0.003, arpejo([["E4", "G4", "B4", "E5"], ["C4", "E4", "G4", "C5"],
                                              ["G4", "B4", "D5", "G5"], ["D4", "F#4", "A4", "D5"]], 16, 4, 0.5)),
    ]},
    # Chefe: tenso e rápido, em Dó menor, com baixo insistente
    "chefe": {"bpm": 132, "batidas": 16, "faixas": [
        faixa("sawtooth", 0.05, 0.005,
              repetir([(b / 2, n, 0.4) for b, n in enumerate("C2 C2 C3 C2 Eb2 C2 F#2 G2".split())], 3, 4)
              + [(12 + b / 2, n, 0.4) for b, n in enumerate("Ab1 Ab1 Ab2 Ab1 G1 G1 G2 B1".split())]),
        faixa("square", 0.02, 0.005, acorde(0, "C4 Eb4 G4", 0.5) + acorde(4, "C4 Eb4 G4", 0.5)
              + acorde(8, "C4 Eb4 F#4", 0.5) + acorde(12, "B3 D4 G4", 0.5)),
        faixa("triangle", 0.04, 0.01, [(0, "G5", 1), (1, "F#5", 0.5), (1.5, "G5", 0.5), (2, "Ab5", 2),
                                       (4, "G5", 1), (5, "Eb5", 1), (6, "D5", 2), (8, "C5", 1), (9, "Eb5", 1),
                                       (10, "F#5", 2), (12, "G5", 1.5), (13.5, "Ab5", 0.5), (14, "B5", 2)]),
        faixa("sine", 0.09, 0.002, repetir([(0, "C2", 0.25), (2, "C2", 0.25)], 4, 4)),
    ]},
}

tema_atual = None     # nome da música que está tocando
_tarefa = None        # o laço que repete a música
_canal = None         # "volume geral" da música (para poder silenciar na hora)


def _agendar_loop(musica, inicio, canal):
    """Agenda todas as notas de uma volta da música, a partir de 'inicio'. Devolve a duração."""
    segundos_por_batida = 60 / musica["bpm"]
    for f in musica["faixas"]:
        for batida, nota, duracao in f["notas"]:
            _nota(inicio + batida * segundos_por_batida, freq(nota), duracao * segundos_por_batida,
                  f["tipo"], f["volume"], destino=canal, ataque=f["ataque"])
    return musica["batidas"] * segundos_por_batida


async def _laco_musica(nome, canal):
    """Repete a música para sempre, agendando cada volta um pouco antes da anterior acabar."""
    contexto = _pegar_contexto()
    proxima = contexto.currentTime + 0.1
    while True:
        proxima += _agendar_loop(MUSICAS[nome], proxima, canal)
        await asyncio.sleep(max(0.1, proxima - contexto.currentTime - 0.5))


def _desconectar(canal):
    try:
        canal.disconnect()
    except Exception:
        pass


async def _desligar_canal(canal, espera):
    """Depois do 'fade out', desconecta o canal: nenhuma nota antiga toca mais."""
    await asyncio.sleep(espera)
    _desconectar(canal)


def parar_musica():
    """Para a música atual (com um pequeno 'fade out' de meio segundo)."""
    global _tarefa, _canal
    if _tarefa:
        _tarefa.cancel()
        _tarefa = None
    if not _canal:
        return
    canal_antigo, _canal = _canal, None
    try:
        agora = _pegar_contexto().currentTime
        volume = canal_antigo.gain
        volume.cancelScheduledValues(agora)             # apaga as mudanças de volume agendadas
        volume.setValueAtTime(volume.value, agora)      # parte do volume atual...
        volume.linearRampToValueAtTime(0, agora + 0.5)  # ...e vai a zero em 0,5 s
        asyncio.ensure_future(_desligar_canal(canal_antigo, 0.6))
    except Exception:
        _desconectar(canal_antigo)   # se algo der errado no fade, corta a música antiga na hora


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
    if not ligado:
        parar_musica()
    elif tema_atual:
        nome, tema_atual = tema_atual, None   # para a função musica() não achar que já está tocando
        musica(nome)
    return ligado
