"""
Escape Room: Análise Combinatória - versão para navegador (PyScript).

Este arquivo faz o papel do main.py, só que em vez de print() e input()
ele mostra tudo na página (index.html) e reage aos cliques.

A lógica das questões NÃO foi reescrita: usamos o funcoes.py do projeto
(carregar_questoes, sortear_questao, verificar_resposta, formatar_resolucao,
mostrar_instrucao) e os mesmos arquivos CSV.

Arquivos de apoio da versão web:
    cenas.py    -> desenhos das salas (SVG)
    historia.py -> textos da história e objetos de cada sala
    sons.py     -> efeitos sonoros e músicas

Como o jogo funciona:
    Salão central -> 4 portas (uma de cada vez) -> em cada sala o jogador clica
    nos objetos, resolve os enigmas, junta os dígitos da senha e sai pela porta
    -> ganha um item -> volta ao salão. Com os 4 itens, abre o cofre do chefe.
"""
import asyncio
import json
import random
import sys
import types

# O funcoes.py importa "subprocess" (usado só no limpar_terminal, que não usamos aqui).
# Se o navegador não tiver esse módulo, criamos um vazio só para o import funcionar.
try:
    import subprocess  # noqa: F401
except ImportError:
    sys.modules["subprocess"] = types.ModuleType("subprocess")

# "js" e "pyscript" só existem dentro do navegador (PyScript).
# O "# type: ignore" faz o VS Code não sublinhar essas linhas no PC.
from js import localStorage  # type: ignore
from pyscript import document, when  # type: ignore

import cenas
import funcoes
import historia
import sons

# ---------------------------------------------------------------------------
# Regras do jogo (os acertos por fase são os mesmos do main.py)
# ---------------------------------------------------------------------------
ACERTOS_NECESSARIOS = [1, 2, 2, 3, 4]       # salas 1 a 4 e, por último, o chefe
TOTAL_ACERTOS = sum(ACERTOS_NECESSARIOS)    # 12 para vencer
VIDAS_INICIAIS = 5
TEMPO_LIMITE = 25 * 60          # 25 minutos (em segundos) para escapar
DICAS_INICIAIS = 3              # quantas dicas o jogador começa tendo
PENALIDADE_DICA = 60            # segundos descontados a cada dica
BONUS_COMBO = 30                # segundos ganhos a cada 3 acertos seguidos
TEMPO_PERGUNTA_CHEFE = 60       # a "ampulheta" do chefe, em segundos por pergunta
DURACAO_ANIMACAO_FINAL = 4.8    # segundos da animação do chefe sendo derrotado

CHAVE_RANKING = "escape_room_ranking"   # nome usado para salvar o ranking no navegador
LETRAS = ["A", "B", "C", "D"]

# Desenho e música de cada uma das 4 salas (na mesma ordem de historia.SALAS)
DESENHOS_SALAS = [cenas.cena_cabana, cenas.cena_trem, cenas.cena_laboratorio, cenas.cena_nave]
MUSICAS_SALAS = ["cabana", "trem", "lab", "nave"]

# Desenho de uma lâmpada (formato SVG) usado no botão de dica
LAMPADA = (
    '<svg class="lampada" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 18h6M10 21h4M12 3a6 6 0 '
    '0 0-3.5 10.9c.6.5 1 1.2 1 2.1h5c0-.9.4-1.6 1-2.1A6 6 0 0 0 12 3z"/></svg>'
)

# ---------------------------------------------------------------------------
# Estado da partida (tudo que muda enquanto o jogador joga)
# ---------------------------------------------------------------------------
estado = {
    "local": "hub",             # "hub" (salão), "sala" ou "chefe"
    "sala": 0,                  # qual sala o jogador está (0 a 3)
    "concluidas": [False] * 4,  # quais salas já foram concluídas
    "vidas": VIDAS_INICIAIS,
    "erros": 0,
    "acertos_total": 0,         # acertos na partida inteira (para vencer são 12)
    "tempo_restante": TEMPO_LIMITE,
    "segundos_jogados": 0,      # tempo real de jogo (vai para o ranking)
    "relogio_ativo": False,     # o relógio para enquanto o jogador lê textos
    "dicas": DICAS_INICIAIS,
    "seguidos": 0,              # acertos seguidos (para o combo)
    "inventario": [],           # itens ganhos nas salas
    "bancos": {},               # questões restantes de cada arquivo CSV
    "resolvidos": [],           # enigmas resolvidos na sala atual
    "pistas": [],               # dígitos da senha da sala atual
    "pendentes": {},            # questão que cada objeto está mostrando
    "secretos": [],             # objetos secretos já encontrados
    "objeto_atual": "",
    "questao_atual": None,
    "respondeu": False,
    "usou_dica": False,
    "proxima_acao": "",         # o que o botão "Continuar" da pergunta faz
    "acao_historia": "",        # o que o botão da história faz
    "acao_mensagem": "",        # o que o botão da mensagem faz
    "senha_digitada": "",
    "vida_chefe": ACERTOS_NECESSARIOS[4],
    "tempo_pergunta": TEMPO_PERGUNTA_CHEFE,
}


# ---------------------------------------------------------------------------
# Funções de apoio para mexer na página
# ---------------------------------------------------------------------------
def pegar(id_elemento):
    """Atalho para encontrar um elemento da página pelo id."""
    return document.getElementById(id_elemento)


def escrever(textos):
    """Coloca vários textos na página de uma vez: {"id-do-elemento": "texto", ...}."""
    for id_elemento, texto in textos.items():
        pegar(id_elemento).innerText = texto


def mostrar(id_elemento, visivel=True):
    """Mostra (ou esconde, com visivel=False) um elemento da página."""
    pegar(id_elemento).classList.toggle("escondido", not visivel)


def esconder(id_elemento):
    mostrar(id_elemento, False)


def pegar_botoes():
    """Devolve uma lista Python com os 4 botões de alternativa."""
    return list(document.querySelectorAll(".alternativa"))


def mostrar_tela(id_tela):
    """Esconde todas as telas e mostra só a tela escolhida."""
    for tela in document.querySelectorAll(".tela"):
        tela.classList.toggle("ativa", tela.id == id_tela)


def reiniciar_animacao(elemento, classe):
    """Tira e coloca uma classe de novo, para a animação CSS repetir."""
    for outra in ["entrando", "tremendo", classe]:   # "entrando" e "tremendo": só uma de cada vez
        elemento.classList.remove(outra)
    elemento.getBoundingClientRect()   # força o navegador a "perceber" a remoção
    elemento.classList.add(classe)


def trocar_cena(desenho_svg, foco=0.5):
    """Coloca o desenho de uma sala no palco, com uma transição (a sala "acende" aos poucos).
    No celular a sala é mais larga que a tela: 'foco' (0 = esquerda, 1 = direita)
    diz qual parte do desenho deve aparecer no meio da tela."""
    cena = pegar("cena")
    cena.className = "cena"          # limpa efeitos da sala anterior (ex.: chefe derrotado)
    cena.innerHTML = desenho_svg
    reiniciar_animacao(cena, "entrando")
    rolagem = pegar("rolagem")
    rolagem.scrollLeft = foco * rolagem.scrollWidth - rolagem.clientWidth / 2


def mostrar_aviso(texto):
    """Mensagem rápida que aparece e some sozinha (combo, senha errada...)."""
    pegar("aviso").innerText = texto
    reiniciar_animacao(pegar("aviso"), "mostrar")


def rodar_relogio(ativo=True):
    """Liga (ou pausa, com ativo=False) o relógio da partida."""
    estado["relogio_ativo"] = ativo


def formatar_tempo(segundos):
    """Transforma segundos em texto no formato mm:ss (ex.: 125 -> '02:05')."""
    segundos = max(0, int(segundos))
    return f"{segundos // 60:02d}:{segundos % 60:02d}"


def ultimo_digito(resposta):
    """Pega o último algarismo de uma resposta (ex.: '1.000' -> '0'). Vira dígito da senha."""
    algarismos = [c for c in str(resposta) if c.isdigit()]
    return algarismos[-1] if algarismos else "0"


def sortear(arquivo):
    """Sorteia uma questão do arquivo, sem repetir (usa o funcoes.sortear_questao)."""
    if not estado["bancos"].get(arquivo):
        estado["bancos"][arquivo] = funcoes.carregar_questoes(arquivo)
    return funcoes.sortear_questao(estado["bancos"][arquivo])


# ---------------------------------------------------------------------------
# Barra de cima, inventário e janelas
# ---------------------------------------------------------------------------
def desenhar_placar():
    """Indicador de progresso: acertos na partida e erros cometidos."""
    pegar("placar").innerHTML = (
        f'<span class="placar-acertos">✔ {estado["acertos_total"]}/{TOTAL_ACERTOS}</span>'
        f'<span class="placar-erros">✖ {estado["erros"]}</span>'
    )


def desenhar_vidas():
    """Um coração cheio para cada vida e um vazio para cada vida perdida."""
    vazias = max(0, VIDAS_INICIAIS - estado["vidas"])
    pegar("vidas").innerText = "♥" * estado["vidas"] + "♡" * vazias


def desenhar_relogio():
    relogio = pegar("relogio")
    relogio.innerText = formatar_tempo(estado["tempo_restante"])
    relogio.classList.toggle("urgente", estado["tempo_restante"] <= 60)   # pisca no último minuto


def desenhar_inventario():
    # Itens: 4 espaços, um para cada sala
    itens = [f'<span class="slot cheio" title="{i["nome"]}">{i["icone"]}</span>' for i in estado["inventario"]]
    pegar("itens").innerHTML = "".join(itens) + '<span class="slot"></span>' * (4 - len(itens))

    # Senha: dígitos já descobertos e "_" para os que faltam
    if estado["local"] == "sala":
        digitos = estado["pistas"] + ["_"] * (enigmas_da_sala() - len(estado["pistas"]))
        pegar("pistas").innerText = " ".join(digitos)
    else:
        pegar("pistas").innerText = "—"

    # Dicas: uma bolinha por dica
    pegar("contador-dicas").innerHTML = '<span class="carga cheia"></span>' * estado["dicas"] or "0"


def desenhar_botao_dica():
    botao = pegar("botao-dica")
    botao.innerHTML = (
        f'{LAMPADA}<span class="dica-texto">Dica</span><span class="dica-custo">−{PENALIDADE_DICA}s</span>'
        f'<span class="dica-numero">{estado["dicas"]}</span>'
    )
    botao.disabled = estado["dicas"] == 0 or estado["usou_dica"] or estado["respondeu"]


def mostrar_mensagem(titulo, texto, icone="", botao="OK", acao=""):
    """Janela simples com um texto e um botão (o botão executa 'acao')."""
    rodar_relogio(False)
    estado["acao_mensagem"] = acao
    escrever({"icone-mensagem": icone, "titulo-mensagem": titulo, "texto-mensagem": texto, "botao-mensagem": botao})
    mostrar("modal-mensagem")


def mostrar_historia(subtitulo, titulo, texto, botao, acao=""):
    """Janela de história (o relógio fica parado enquanto o jogador lê)."""
    rodar_relogio(False)
    estado["acao_historia"] = acao
    escrever({"numero-historia": subtitulo, "titulo-historia": titulo, "texto-historia": texto, "botao-entrar": botao})
    mostrar("historia")


def mostrar_local(numero, nome, ajuda):
    """Atualiza a barra de cima (onde o jogador está) e o texto de ajuda embaixo da cena."""
    escrever({"numero-sala": numero, "nome-sala": nome, "ajuda": ajuda})


# ---------------------------------------------------------------------------
# SALÃO CENTRAL
# ---------------------------------------------------------------------------
def proxima_sala():
    """Índice da próxima sala liberada (a primeira ainda não concluída), ou None."""
    return next((i for i in range(4) if not estado["concluidas"][i]), None)


def ir_para_hub():
    estado["local"] = "hub"
    estado["pistas"] = []
    liberada = proxima_sala()
    # No celular, a tela já começa mostrando a porta acesa
    foco = 0.5 if liberada is None else cenas.POSICOES_PORTAS[liberada] / cenas.LARGURA
    trocar_cena(cenas.cena_hub([sala["nome"] for sala in historia.SALAS]), foco)
    sons.musica("hub")
    esconder("hud-chefe")

    # Cada porta: concluída (luz verde), aberta (luz acesa) ou bloqueada (apagada)
    for i, concluida in enumerate(estado["concluidas"]):
        situacao = "concluida" if concluida else "aberta" if i == liberada else "bloqueada"
        pegar(f"porta-{i}").setAttribute("class", f"porta-hub {situacao}")
        if concluida:
            pegar(f"encaixe-{i}").setAttribute("class", "encaixe cheio")

    if liberada is None:
        pegar("porta-final").setAttribute("class", "porta-final pronta")
        ajuda = "Os quatro encaixes brilham. O cofre central está pronto para abrir..."
    else:
        ajuda = f"A porta de {historia.SALAS[liberada]['nome']} está aberta. Clique nela para entrar."
    mostrar_local("Salão", "Salão Central", ajuda)
    desenhar_inventario()
    rodar_relogio()


def clicou_porta_hub(indice):
    if estado["concluidas"][indice]:
        mostrar_mensagem("Sala concluída", "Você já pegou o item desta sala. A luz verde indica que ela está resolvida.", "✅")
    elif indice != proxima_sala():
        mostrar_mensagem("Porta trancada", "A lâmpada desta porta ainda está apagada. Conclua as outras salas primeiro.", "🔒")
    else:
        sons.porta()
        entrar_sala(indice)


def clicou_porta_final():
    if proxima_sala() is None:
        return entrar_chefe()
    tem = len(estado["inventario"])
    mostrar_mensagem("O cofre", f"Uma enorme porta de aço com quatro encaixes. Você tem {tem} dos 4 itens. Faltam {4 - tem}.", "🔒")


# ---------------------------------------------------------------------------
# AS QUATRO SALAS
# ---------------------------------------------------------------------------
def sala_atual():
    return historia.SALAS[estado["sala"]]


def enigmas_da_sala():
    """Quantos enigmas a sala atual tem (é o número de acertos necessários)."""
    return ACERTOS_NECESSARIOS[estado["sala"]]


def entrar_sala(indice):
    estado.update(local="sala", sala=indice, resolvidos=[], pistas=[], pendentes={})
    sala = sala_atual()
    trocar_cena(DESENHOS_SALAS[indice]())
    sons.musica(MUSICAS_SALAS[indice])

    # Esconde os objetos secretos que já foram achados
    for id_objeto in estado["secretos"]:
        elemento = pegar(f"obj-{id_objeto}")
        if elemento:
            elemento.classList.add("achado")

    atualizar_luzes_da_sala()
    pegar("numero-sala").innerText = f"Sala {indice + 1} de 4"
    pegar("nome-sala").innerText = sala["nome"]
    desenhar_inventario()
    mostrar_historia(f"Sala {indice + 1} de 4", sala["nome"], sala["texto"], "Explorar")


def atualizar_luzes_da_sala():
    """A sala clareia a cada enigma resolvido (escuridão diminui)."""
    total, resolvidos = enigmas_da_sala(), len(estado["resolvidos"])
    pegar("escuridao").setAttribute("opacity", str(round(0.72 * (1 - resolvidos / total), 2)))
    for id_objeto in estado["resolvidos"]:
        pegar(f"marca-{id_objeto}").classList.add("resolvido")

    if resolvidos == total:
        pegar("luz-saida").classList.add("liberada")
        pegar("ajuda").innerText = "Todas as luzes estão acesas! Use a senha do inventário na porta de saída."
    else:
        pegar("ajuda").innerText = f"Enigmas resolvidos: {resolvidos} de {total}. Clique nos objetos da sala para investigar."


def clicou_objeto(id_objeto):
    objeto = sala_atual()["objetos"][id_objeto]

    if objeto["tipo"] == "decoracao":
        mostrar_mensagem(objeto["nome"], objeto["texto"], "🔍")

    elif objeto["tipo"] == "secreto" and id_objeto not in estado["secretos"]:
        estado["secretos"].append(id_objeto)
        pegar(f"obj-{id_objeto}").classList.add("achado")
        # Prêmio do segredo: o que aumenta e quanto
        campo, quanto = {"vida": ("vidas", 1), "dica": ("dicas", 1), "tempo": ("tempo_restante", 60)}[objeto["premio"]]
        estado[campo] += quanto
        desenhar_vidas()
        desenhar_relogio()
        desenhar_inventario()
        sons.item()
        mostrar_mensagem("Segredo encontrado!", objeto["texto"], "✨")

    elif objeto["tipo"] == "enigma":
        if id_objeto in estado["resolvidos"]:
            return mostrar_mensagem(objeto["nome"], "Você já resolveu este enigma. A luz dele está acesa.", "✅")
        # Se o jogador fechou a pergunta sem responder, o objeto mostra a mesma questão
        if id_objeto not in estado["pendentes"]:
            estado["pendentes"][id_objeto] = sortear(sala_atual()["arquivo"])
        estado["objeto_atual"] = id_objeto
        progresso = f"{objeto['nome']} · enigma {len(estado['resolvidos']) + 1} de {enigmas_da_sala()}"
        abrir_pergunta(estado["pendentes"][id_objeto], progresso)


def clicou_saida():
    faltam = enigmas_da_sala() - len(estado["resolvidos"])
    if faltam > 0:
        return mostrar_mensagem("Porta trancada", f"O teclado está apagado. Ainda faltam {faltam} enigma(s) nesta sala.", "🔒")
    estado["senha_digitada"] = ""
    desenhar_visor()
    mostrar("modal-teclado")


def desenhar_visor():
    digitado = list(estado["senha_digitada"])
    pegar("visor").innerText = " ".join(digitado + ["_"] * (len(estado["pistas"]) - len(digitado)))


def apertou_tecla(tecla):
    senha = "".join(estado["pistas"])
    sons.tecla()

    if tecla == "apagar":
        estado["senha_digitada"] = estado["senha_digitada"][:-1]
    elif tecla == "ok" and estado["senha_digitada"] == senha:
        esconder("modal-teclado")
        return concluir_sala()
    elif tecla == "ok":
        sons.erro()
        reiniciar_animacao(pegar("visor"), "tremendo")
        mostrar_aviso("Senha errada! Confira os dígitos no inventário.")
        estado["senha_digitada"] = ""
    elif len(estado["senha_digitada"]) < len(senha):
        estado["senha_digitada"] += tecla
    desenhar_visor()


def concluir_sala():
    item = sala_atual()["item"]
    estado["concluidas"][estado["sala"]] = True
    estado["inventario"].append(item)
    sons.cadeado()
    sons.item()
    desenhar_inventario()
    mostrar_mensagem(
        f"Você encontrou: {item['nome']}",
        "A porta se abre com um clique. O item parece encaixar perfeitamente em um dos buracos do cofre central...",
        item["icone"], "Voltar ao salão", "hub",
    )


# ---------------------------------------------------------------------------
# PERGUNTAS (usadas nas salas e no chefe)
# ---------------------------------------------------------------------------
def abrir_pergunta(questao, texto_progresso):
    estado.update(questao_atual=questao, respondeu=False, usou_dica=False)
    escrever({"progresso": texto_progresso, "pergunta": questao["pergunta"]})

    for i, botao in enumerate(pegar_botoes()):
        botao.className = "alternativa"
        botao.disabled = False
        botao.style.display = "" if i < len(questao["respostas"]) else "none"
        if i < len(questao["respostas"]):
            botao.innerHTML = f'<span class="letra">{LETRAS[i]}</span>{questao["respostas"][i]}'

    # No chefe não dá para fugir da pergunta, e a ampulheta aparece
    no_chefe = estado["local"] == "chefe"
    mostrar("botao-fechar-pergunta", not no_chefe)
    mostrar("ampulheta", no_chefe)
    estado["tempo_pergunta"] = TEMPO_PERGUNTA_CHEFE
    desenhar_ampulheta()
    esconder("feedback")
    desenhar_botao_dica()
    mostrar("modal-pergunta")
    rodar_relogio()


def mostrar_feedback(titulo, texto, classe, texto_botao, proxima_acao):
    """Mostra a caixa de resultado (acertou/errou) e guarda o que o botão vai fazer."""
    estado["proxima_acao"] = proxima_acao
    pegar("feedback").className = f"feedback {classe}"
    escrever({"titulo-feedback": titulo, "texto-feedback": texto, "botao-continuar": texto_botao})
    esconder("botao-fechar-pergunta")


def responder(indice):
    """Chamada quando o jogador clica numa alternativa (indice None = tempo da ampulheta acabou)."""
    if estado["respondeu"]:
        return
    estado["respondeu"] = True
    rodar_relogio(False)
    questao = estado["questao_atual"]
    botoes = pegar_botoes()

    # Trava os botões e pinta de verde a alternativa certa
    for botao, resposta in zip(botoes, questao["respostas"]):
        botao.classList.toggle("certa", resposta == questao["resposta_certa"])
    for botao in botoes:
        botao.disabled = True
    desenhar_botao_dica()

    # Usa a mesma função do terminal para conferir a resposta
    if funcoes.verificar_resposta(questao, LETRAS[indice] if indice is not None else ""):
        acertou()
    else:
        if indice is not None:
            botoes[indice].classList.add("errada")
        errou(acabou_ampulheta=indice is None)


def acertou():
    estado["seguidos"] += 1
    estado["acertos_total"] += 1
    desenhar_placar()

    # Combo: a cada 3 acertos seguidos, ganha tempo
    if estado["seguidos"] % 3 == 0:
        estado["tempo_restante"] += BONUS_COMBO
        desenhar_relogio()
        sons.combo()
        mostrar_aviso(f"COMBO! {estado['seguidos']} acertos seguidos: +{BONUS_COMBO} s")
    else:
        sons.acerto()

    if estado["local"] == "sala":
        id_objeto = estado["objeto_atual"]
        estado["resolvidos"].append(id_objeto)
        estado["pendentes"].pop(id_objeto, None)
        digito = ultimo_digito(estado["questao_atual"]["resposta_certa"])
        estado["pistas"].append(digito)
        atualizar_luzes_da_sala()
        desenhar_inventario()
        texto = f"Uma luz se acendeu. Atrás do objeto há um número riscado: {digito}\n(anotado na senha do inventário)."
        if len(estado["resolvidos"]) == enigmas_da_sala():
            texto += "\n\nTodas as luzes da sala estão acesas! Vá até a porta de saída."
        return mostrar_feedback("Acertou!", texto, "acerto", "Continuar explorando", "fechar")

    # Chefe: a máscara racha (dano 1 a 4)
    estado["vida_chefe"] -= 1
    dano = ACERTOS_NECESSARIOS[4] - estado["vida_chefe"]
    pegar("chefe").setAttribute("class", f"chefe dano-{dano}")
    reiniciar_animacao(pegar("cena"), "tremendo")
    desenhar_vida_chefe()
    falar_chefe(historia.CHEFE["falas_acerto"][dano - 1])
    if estado["vida_chefe"] == 0:
        derrotar_chefe()
    else:
        mostrar_feedback("Acertou!", "Uma rachadura se abre na máscara do Contador.", "acerto", "Próxima carta", "proxima_chefe")


def errou(acabou_ampulheta=False):
    sons.erro()
    estado["seguidos"] = 0
    estado["vidas"] -= 1
    estado["erros"] += 1
    desenhar_placar()
    desenhar_vidas()
    reiniciar_animacao(pegar("cena"), "tremendo")

    if estado["local"] == "sala":
        # O objeto vai mostrar uma questão nova na próxima vez (igual ao main.py)
        estado["pendentes"].pop(estado["objeto_atual"], None)
    else:
        sons.risada()
        reiniciar_animacao(pegar("chefe"), "rindo")
        falar_chefe(random.choice(historia.CHEFE["falas_erro"]))

    # Mostra a resolução usando a mesma função do terminal
    resolucao = funcoes.formatar_resolucao(estado["questao_atual"])
    titulo = "A ampulheta esvaziou!" if acabou_ampulheta else "Que pena, você errou."
    if estado["vidas"] < 1:
        mostrar_feedback(titulo + " Suas vidas acabaram.", resolucao, "erro", "Ver resultado", "derrota")
    elif estado["local"] == "chefe":
        mostrar_feedback(titulo, resolucao, "erro", "Próxima carta", "proxima_chefe")
    else:
        mostrar_feedback(titulo, resolucao + "\n\nO objeto vai mostrar outro enigma.", "erro", "Continuar explorando", "fechar")


def usar_dica():
    """Elimina 2 alternativas erradas e desconta tempo do relógio."""
    if estado["respondeu"] or estado["usou_dica"] or estado["dicas"] == 0:
        return
    questao, botoes = estado["questao_atual"], pegar_botoes()

    # Sorteia 2 alternativas erradas para eliminar
    erradas = [i for i, resposta in enumerate(questao["respostas"]) if resposta != questao["resposta_certa"]]
    for i in random.sample(erradas, min(2, len(erradas))):
        botoes[i].disabled = True
        botoes[i].classList.add("eliminada")

    estado["dicas"] -= 1
    estado["usou_dica"] = True
    estado["tempo_restante"] -= PENALIDADE_DICA
    sons.dica()
    desenhar_botao_dica()
    desenhar_relogio()
    desenhar_inventario()
    if estado["tempo_restante"] <= 0:
        fim_de_jogo(historia.DERROTA_TEMPO)


def continuar():
    """O que acontece ao clicar no botão depois de responder."""
    acao = estado["proxima_acao"]
    if acao == "proxima_chefe":
        return nova_pergunta_chefe()
    esconder("modal-pergunta")
    if acao == "derrota":
        fim_de_jogo(historia.DERROTA_VIDAS)
    else:   # "fechar": volta a explorar a sala
        rodar_relogio()


# ---------------------------------------------------------------------------
# CHEFE: O CONTADOR
# ---------------------------------------------------------------------------
def entrar_chefe():
    estado.update(local="chefe", vida_chefe=ACERTOS_NECESSARIOS[4])
    sons.porta()
    trocar_cena(cenas.cena_chefe())
    sons.musica("chefe")
    mostrar_local("Cofre", historia.CHEFE["nome"], "Quebre a máscara do Contador acertando as perguntas antes que a ampulheta esvazie.")
    pegar("fala-chefe").innerText = ""
    mostrar("hud-chefe")
    desenhar_vida_chefe()
    desenhar_inventario()
    mostrar_historia("Porta final", historia.CHEFE["nome"], historia.CHEFE["texto"], "Enfrentar", "chefe")


def desenhar_vida_chefe():
    total = ACERTOS_NECESSARIOS[4]
    pegar("vida-chefe").innerHTML = "".join(
        f'<span class="segmento{" cheio" if i < estado["vida_chefe"] else ""}"></span>' for i in range(total)
    )


def falar_chefe(texto):
    pegar("fala-chefe").innerText = texto
    reiniciar_animacao(pegar("fala-chefe"), "mostrar")


def nova_pergunta_chefe():
    dano = ACERTOS_NECESSARIOS[4] - estado["vida_chefe"]
    abrir_pergunta(sortear(historia.CHEFE["arquivo"]), f"Carta do Contador · máscara {dano} de {ACERTOS_NECESSARIOS[4]} rachada")


def desenhar_ampulheta():
    ampulheta = pegar("ampulheta")
    ampulheta.innerText = f"⏳ {estado['tempo_pergunta']}s"
    ampulheta.classList.toggle("urgente", estado["tempo_pergunta"] <= 10)


def derrotar_chefe():
    """Começa a animação final: a máscara quebra, as cartas voam e a luz da saída aparece."""
    rodar_relogio(False)
    esconder("modal-pergunta")
    sons.parar_musica()
    sons.chefe_derrotado()
    pegar("cena").classList.add("chefe-derrotado")
    asyncio.ensure_future(esperar_animacao_final())


async def esperar_animacao_final():
    """Espera a animação terminar e só então mostra o botão para escapar."""
    await asyncio.sleep(DURACAO_ANIMACAO_FINAL)
    mostrar_mensagem(
        "A máscara se partiu!",
        "O Contador desaparece numa nuvem de cartas. No lugar dele, uma luz quente mostra o caminho para fora.",
        "✨", "Escapar", "vitoria",
    )


# ---------------------------------------------------------------------------
# Ranking (salvo no próprio navegador, com localStorage)
# ---------------------------------------------------------------------------
def carregar_ranking():
    """Devolve a lista dos melhores resultados salvos neste navegador."""
    try:
        return json.loads(localStorage.getItem(CHAVE_RANKING) or "[]")
    except Exception:
        return []


def salvar_no_ranking(resultado):
    """Adiciona um resultado e guarda só os 5 melhores (menor tempo primeiro)."""
    ranking = sorted(carregar_ranking() + [resultado], key=lambda r: (r["tempo"], r["erros"]))[:5]
    try:
        localStorage.setItem(CHAVE_RANKING, json.dumps(ranking))
    except Exception:
        pass


def desenhar_ranking(id_elemento, destaque=None):
    """Mostra o ranking na página. 'destaque' marca o resultado da partida atual."""
    ranking = carregar_ranking()
    linhas = "".join(
        f"<li{' class=destaque' if r == destaque else ''}>{formatar_tempo(r['tempo'])} · {r['erros']} erro(s)</li>"
        for r in ranking
    )
    pegar(id_elemento).innerHTML = f"<p class='titulo-ranking'>Melhores tempos</p><ol>{linhas}</ol>" if ranking else ""


# ---------------------------------------------------------------------------
# Fim de jogo, vitória, início e menu
# ---------------------------------------------------------------------------
def fechar_janelas():
    for id_janela in ["modal-pergunta", "modal-mensagem", "modal-teclado", "historia"]:
        esconder(id_janela)


def mostrar_fim(titulo, texto_historia, resumo, classe, destaque=None):
    """Tela final (vitória ou derrota), com o ranking embaixo."""
    rodar_relogio(False)
    fechar_janelas()
    sons.parar_musica()
    escrever({"titulo-fim": titulo, "historia-fim": texto_historia, "texto-fim": resumo})
    desenhar_ranking("ranking-fim", destaque)
    mostrar_tela("tela-fim")
    pegar("tela-fim").className = f"tela ativa {classe}"


def fim_de_jogo(texto_historia):
    sons.derrota()
    onde = {"chefe": "diante do Contador", "hub": "no salão central"}.get(estado["local"]) or f"em {sala_atual()['nome']}"
    mostrar_fim("FIM DE JOGO", texto_historia,
                f"Você parou {onde}, com {len(estado['inventario'])} de 4 itens e "
                f"{estado['acertos_total']} de {TOTAL_ACERTOS} acertos. Tente novamente!", "derrota")


def vitoria():
    sons.vitoria()
    resultado = {"tempo": estado["segundos_jogados"], "erros": estado["erros"]}
    salvar_no_ranking(resultado)
    mostrar_fim("VOCÊ ESCAPOU!", historia.VITORIA,
                f"Tempo: {formatar_tempo(resultado['tempo'])} · Acertos: {estado['acertos_total']}/{TOTAL_ACERTOS} · "
                f"Erros: {estado['erros']} · Vidas sobrando: {estado['vidas']} · "
                f"Segredos achados: {len(estado['secretos'])} de 4", "vitoria", resultado)


def iniciar_partida():
    estado.update(concluidas=[False] * 4, vidas=VIDAS_INICIAIS, erros=0, acertos_total=0, tempo_restante=TEMPO_LIMITE,
                  segundos_jogados=0, dicas=DICAS_INICIAIS, seguidos=0, inventario=[], secretos=[], bancos={})
    fechar_janelas()
    desenhar_vidas()
    desenhar_placar()
    desenhar_relogio()
    mostrar_tela("tela-jogo")
    ir_para_hub()
    mostrar_historia("Prólogo", "O Salão Central", historia.INTRODUCAO, "Começar")


def voltar_ao_menu():
    rodar_relogio(False)
    sons.parar_musica()
    desenhar_ranking("ranking-menu")
    mostrar_tela("tela-menu")


def mostrar_instrucoes():
    """Instruções do funcoes.py + as regras novas da versão web."""
    pegar("texto-instrucoes").innerText = (
        funcoes.mostrar_instrucao() + "\n\nNA VERSÃO WEB:\n"
        "• As 4 primeiras fases são salas ao redor do salão central; a 5ª é o chefe, atrás do cofre.\n"
        "• Clique nos objetos das salas para achar os enigmas. Cada acerto acende uma luz e revela um dígito da senha da porta.\n"
        "• Cada sala dá um item. Com os 4 itens você abre o cofre do chefe.\n"
        "• Algumas salas escondem um objeto secreto que dá vida, dica ou tempo extra.\n"
        f"• Você tem {TEMPO_LIMITE // 60} minutos. A cada 3 acertos seguidos ganha +{BONUS_COMBO} s.\n"
        f"• Dicas eliminam 2 alternativas erradas e custam {PENALIDADE_DICA} s.\n"
        f"• Contra o chefe, cada pergunta tem uma ampulheta de {TEMPO_PERGUNTA_CHEFE} s."
    )
    mostrar_tela("tela-instrucoes")


# ---------------------------------------------------------------------------
# Relógio: chamado a cada segundo pelo laço no fim do arquivo
# ---------------------------------------------------------------------------
def passar_um_segundo():
    if not estado["relogio_ativo"]:
        return
    estado["tempo_restante"] -= 1
    estado["segundos_jogados"] += 1
    desenhar_relogio()
    if 0 < estado["tempo_restante"] <= 10:
        sons.tique()
    if estado["tempo_restante"] <= 0:
        return fim_de_jogo(historia.DERROTA_TEMPO)

    # Ampulheta do chefe: só corre enquanto a pergunta está aberta e sem resposta
    if estado["local"] == "chefe" and not estado["respondeu"]:
        estado["tempo_pergunta"] -= 1
        desenhar_ampulheta()
        if estado["tempo_pergunta"] <= 0:
            responder(None)


async def laco_do_relogio():
    """Roda "em paralelo" com o jogo e chama passar_um_segundo() a cada 1 s."""
    while True:
        await asyncio.sleep(1)
        passar_um_segundo()


# ---------------------------------------------------------------------------
# Cliques
# ---------------------------------------------------------------------------
def clicou_na_cena(evento):
    """Um único 'ouvinte' para a cena toda: descobre em qual objeto o jogador clicou."""
    alvo = evento.target.closest("[data-acao]")
    if not alvo:   # clicou fora de um objeto (o JavaScript devolve "null", que é "falso")
        return
    acao = alvo.getAttribute("data-acao")
    if acao == "porta-hub":
        clicou_porta_hub(int(alvo.getAttribute("data-indice")))
    elif acao == "porta-final":
        clicou_porta_final()
    elif acao == "objeto":
        clicou_objeto(alvo.getAttribute("data-objeto"))
    elif acao == "saida":
        clicou_saida()


def clicou_botao_historia():
    esconder("historia")
    if estado["acao_historia"] == "chefe":
        falar_chefe(historia.CHEFE["fala_inicio"])
        nova_pergunta_chefe()
    else:
        rodar_relogio()


def clicou_botao_mensagem():
    esconder("modal-mensagem")
    if estado["acao_mensagem"] == "vitoria":
        vitoria()
    elif estado["acao_mensagem"] == "hub":
        ir_para_hub()
        mostrar_aviso("Uma nova lâmpada se acendeu no salão!" if proxima_sala() is not None else "O cofre central está brilhando...")
    else:
        rodar_relogio()


def clicou_som():
    pegar("botao-som").innerText = "Som: ligado" if sons.alternar_som() else "Som: desligado"


# Cada botão da página e a função que ele chama (o "when" liga um ao outro)
CLIQUES = {
    "#botao-iniciar": iniciar_partida,
    "#botao-jogar-novamente": iniciar_partida,
    "#botao-instrucoes": mostrar_instrucoes,
    "#botao-voltar": voltar_ao_menu,
    "#botao-menu": voltar_ao_menu,
    "#botao-entrar": clicou_botao_historia,
    "#botao-mensagem": clicou_botao_mensagem,
    "#botao-dica": usar_dica,
    "#botao-continuar": continuar,
    "#botao-fechar-pergunta": lambda: esconder("modal-pergunta"),
    "#botao-fechar-teclado": lambda: esconder("modal-teclado"),
    "#botao-som": clicou_som,
}
for seletor, funcao in CLIQUES.items():
    when("click", seletor)(lambda evento, funcao=funcao: funcao())

# Cliques que precisam saber em QUAL elemento o jogador clicou
when("click", "#cena")(clicou_na_cena)
when("click", ".alternativa")(lambda evento: responder(int(evento.target.closest(".alternativa").getAttribute("data-indice"))))
when("click", ".tecla")(lambda evento: apertou_tecla(evento.target.closest(".tecla").getAttribute("data-tecla")))

# Python carregou: liga o relógio e vai para o menu
asyncio.ensure_future(laco_do_relogio())
voltar_ao_menu()
