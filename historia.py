"""
Textos da história e dados de cada sala. Para mudar a história, é só editar aqui.

Cada sala tem:
    nome      -> aparece no salão central e na barra de cima
    arquivo   -> CSV com as questões daquela sala (o mesmo do jogo de terminal)
    texto     -> história mostrada ao entrar
    item      -> o que o jogador ganha ao sair da sala (vai para o inventário)
    objetos   -> coisas clicáveis da sala:
                 "enigma"    = guarda uma questão
                 "decoracao" = só mostra um texto
                 "secreto"   = escondido, dá um prêmio ("vida", "dica" ou "tempo")
"""

INTRODUCAO = (
    "Você acorda num salão de pedra, iluminado por tochas. Há quatro portas em arco "
    "e, no centro, uma enorme porta de cofre com quatro encaixes vazios.\n\n"
    "Uma voz rouca ecoa pelas paredes: \"Bem-vindo ao meu jogo. Cada porta esconde "
    "um pedaço da chave do cofre. Conte bem as possibilidades... ou fique aqui comigo "
    "para sempre.\"\n\n"
    "A lâmpada sobre a primeira porta se acende."
)

SALAS = [
    {
        "nome": "A Cabana",
        "arquivo": "fase1_facil.csv",
        "texto": (
            "Cheiro de madeira velha e de vela queimada. Dois lampiões balançam no teto, "
            "mas a cabana está quase toda no escuro.\n\n"
            "A porta de saída tem um teclado numérico. Procure nos objetos da sala "
            "os enigmas que acendem as luzes e revelam a senha."
        ),
        "item": {"nome": "Chave de ferro", "icone": "🗝️"},
        "objetos": {
            "quadro": {"tipo": "enigma", "nome": "Quadro de cartas"},
            "mesa": {"tipo": "decoracao", "nome": "Mesa",
                     "texto": "Uma caneca fria e uma vela quase no fim. Alguém saiu daqui com pressa."},
            "barril": {"tipo": "decoracao", "nome": "Barril",
                       "texto": "Um barril velho. Cheira a vinho azedo. Nada de útil aqui."},
            "ferradura": {"tipo": "secreto", "nome": "Ferradura da sorte", "premio": "vida",
                          "texto": "Uma ferradura da sorte escondida acima da porta! Você ganhou +1 vida."},
        },
    },
    {
        "nome": "O Vagão",
        "arquivo": "fase2_basico.csv",
        "texto": (
            "Você está dentro de um vagão de trem antigo, parado no meio do nada. "
            "Carpete verde, cortinas pesadas e malas abandonadas.\n\n"
            "A porta no fundo do vagão está trancada. Dizem que os passageiros "
            "deixaram pistas pelo caminho..."
        ),
        "item": {"nome": "Bilhete dourado", "icone": "🎫"},
        "objetos": {
            "malas": {"tipo": "enigma", "nome": "Pilha de malas"},
            "livro": {"tipo": "enigma", "nome": "Livro no chão"},
            "banco": {"tipo": "decoracao", "nome": "Poltrona",
                      "texto": "A poltrona ainda está morna. Quem estava sentado aqui?"},
            "lustre": {"tipo": "decoracao", "nome": "Lustre",
                       "texto": "O lustre balança sozinho, mesmo com o trem parado."},
            "bilhete": {"tipo": "secreto", "nome": "Bilhete perdido", "premio": "dica",
                        "texto": "Um bilhete caído embaixo da poltrona, com anotações de cálculo! Você ganhou +1 dica."},
        },
    },
    {
        "nome": "O Laboratório",
        "arquivo": "fase3_intermediario.csv",
        "texto": (
            "Azulejos verdes, cheiro de produto químico e um tubo de ensaio "
            "que borbulha sozinho.\n\n"
            "Alguém deixou fórmulas na lousa e frascos coloridos na estante. "
            "O cientista que trabalhava aqui gostava muito de anagramas."
        ),
        "item": {"nome": "Frasco brilhante", "icone": "🧪"},
        "objetos": {
            "lousa": {"tipo": "enigma", "nome": "Lousa"},
            "estante": {"tipo": "enigma", "nome": "Estante de frascos"},
            "tubo": {"tipo": "decoracao", "nome": "Tubo de ensaio",
                     "texto": "O líquido verde borbulha sem parar. Melhor não tocar."},
            "microscopio": {"tipo": "decoracao", "nome": "Microscópio",
                            "texto": "Na lâmina do microscópio dá para ler, bem pequeno: \"n!\"."},
            "ampulheta": {"tipo": "secreto", "nome": "Ampulheta", "premio": "tempo",
                          "texto": "Uma pequena ampulheta escondida na estante! O relógio ganhou +60 segundos."},
        },
    },
    {
        "nome": "A Nave",
        "arquivo": "fase4_avancado.csv",
        "texto": (
            "Luzes de neon, um zumbido constante e uma janela para o espaço. "
            "Como uma nave espacial foi parar atrás de uma porta de madeira?\n\n"
            "O reator, o painel e até a janela escondem enigmas. "
            "Três luzes precisam se acender."
        ),
        "item": {"nome": "Cartão de acesso", "icone": "💳"},
        "objetos": {
            "janela": {"tipo": "enigma", "nome": "Janela espacial"},
            "reator": {"tipo": "enigma", "nome": "Reator"},
            "painel": {"tipo": "enigma", "nome": "Painel de controle"},
            "caixa": {"tipo": "decoracao", "nome": "Caixa de carga",
                      "texto": "Caixa de carga lacrada. Na etiqueta: \"CUIDADO: 5! peças frágeis\"."},
            "robo": {"tipo": "secreto", "nome": "Robozinho", "premio": "vida",
                     "texto": "Um robozinho de manutenção! Ele te entrega um kit de reparo: +1 vida."},
        },
    },
]

CHEFE = {
    "nome": "O Contador",
    "arquivo": "fase5_dificil.csv",
    "texto": (
        "Os quatro itens se encaixam e a porta do cofre gira devagar. Lá dentro, "
        "atrás de uma mesa cheia de velas, uma figura encapuzada embaralha cartas.\n\n"
        "\"Então você chegou até aqui. Eu sou O Contador. Para sair, terá que quebrar "
        "minha máscara... com quatro respostas certas. Mas cuidado: minha ampulheta "
        "não espera ninguém.\""
    ),
    "falas_acerto": [
        "Hm... sorte de principiante.",
        "Minha máscara... está rachando?!",
        "Impossível! Ninguém conta tão rápido!",
        "NÃO! As possibilidades... acabaram...",
    ],
    "falas_erro": [
        "Hahaha! Errou as contas!",
        "Mais uma vida para a minha coleção.",
        "Você nunca vai sair daqui!",
        "Conte de novo... se tiver tempo.",
    ],
    "fala_inicio": "Vamos jogar. Primeira carta...",
}

VITORIA = (
    "A máscara do Contador se parte em mil pedaços e ele desaparece numa nuvem de cartas. "
    "Atrás dele, uma escada leva para fora. Você respira o ar da noite: escapou!"
)

DERROTA_VIDAS = (
    "Seus erros acordaram o Contador. Ele ri baixinho enquanto todas as portas "
    "se trancam de novo..."
)

DERROTA_TEMPO = (
    "O relógio chega a zero. Um clique ecoa pelas salas: "
    "todas as portas se trancaram de vez..."
)
