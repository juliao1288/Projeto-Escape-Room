# 🔐 Escape Room: Análise Combinatória

Jogo digital educativo no estilo **Escape Room**, em que o jogador só escapa resolvendo problemas de **Análise Combinatória** do Ensino Médio. São cinco fases de dificuldade crescente, com narrativa, cenários ilustrados, música e um chefe final.

O projeto tem duas versões que compartilham o mesmo banco de questões e as mesmas regras:

- **Versão web:** roda no navegador do computador ou do celular, sem instalar nada.
- **Versão de terminal:** a versão original, em Python puro.

### 🎮 [Jogar agora](https://juliao1288.github.io/Projeto-Escape-Room/)

---

## 📖 A história

Você acorda num salão de pedra iluminado por tochas. Há quatro portas em arco e, no centro, a porta de um cofre com quatro encaixes vazios. Uma voz ecoa: *"Cada porta esconde um pedaço da chave do cofre. Conte bem as possibilidades... ou fique aqui comigo para sempre."*

Cada porta leva a uma sala temática, e atrás do cofre espera **O Contador**, o guardião do jogo.

| Fase | Sala | Nível | Acertos para avançar |
|:---:|---|---|:---:|
| 1 | 🪵 A Cabana | Fácil | 1 |
| 2 | 🚂 O Vagão | Básico | 2 |
| 3 | 🧪 O Laboratório | Intermediário | 2 |
| 4 | 🚀 A Nave | Avançado | 3 |
| 5 | 🎴 O Cofre (chefe: O Contador) | Difícil | 4 |

Para vencer, é preciso acumular **12 respostas corretas**.

---

## 🕹️ Como jogar (versão web)

1. No **Salão Central**, só a porta com a lâmpada acesa está aberta. Ao concluir uma sala, a lâmpada dela fica verde e a próxima se acende.
2. As salas começam **no escuro**. Clique nos objetos para investigar: os que brilham escondem enigmas, os outros contam um pouco da história.
3. Cada acerto **acende uma luz** da sala e revela um dígito da senha da porta: o último algarismo da resposta, anotado no inventário.
4. Com todos os enigmas resolvidos, digite a **senha no teclado** da porta de saída e ganhe um **item** (chave, bilhete, frasco, cartão).
5. Com os 4 itens, a porta do **cofre** se abre para o confronto final: quebre a máscara do Contador com 4 acertos antes que a ampulheta esvazie.

### Regras

- **Ao errar**, você perde uma vida, vê a resolução completa da questão e recebe uma questão nova do mesmo nível, sem perder os acertos anteriores.
- **As questões não se repetem** enquanto houver questões inéditas na fase.
- **Condições de derrota:** perder as **5 vidas** ou deixar o **relógio de 25 minutos** zerar. Contra o chefe, cada pergunta tem uma ampulheta de 60 segundos, e se ela esvaziar conta como erro.
- **Dicas:** 3 por partida. Cada uma elimina 2 alternativas erradas e custa 60 segundos.
- **Combo:** 3 acertos seguidos dão +30 segundos.
- **Segredos:** cada sala esconde um objeto que dá vida, dica ou tempo extra a quem o encontrar.
- Ao final, é possível **iniciar uma nova partida**, e os 5 melhores tempos ficam no **ranking** do navegador.

---

## ✨ Funcionalidades

- **Cenários ilustrados**: salão central, 4 salas temáticas e o chefe, todos desenhados em SVG, com luzes, chamas, bolhas e neon animados.
- **Exploração com mecânicas integradas**: escuridão que clareia, objetos clicáveis, senha por dígitos, inventário e objetos secretos.
- **Chefe final** com barra de vida, falas, máscara que racha a cada acerto e animação de derrota.
- **Música de fundo para cada ambiente** e efeitos sonoros, todos gerados por código (sem arquivos de áudio), com botão para desligar o som.
- **Indicadores de progresso**: placar de acertos (x/12) e erros, vidas, relógio, inventário e luzes das portas.
- **Transições** entre as fases e telas de início, instruções, vitória e derrota.
- **Feedback educativo**: a cada erro, o jogo mostra a resposta correta e a resolução passo a passo.
- **Responsivo**: no celular, a pergunta aparece embaixo e a sala pode ser arrastada para os lados.

---

## 🧮 Conteúdos e banco de questões

São **75 questões** (15 por fase) com enunciado, quatro alternativas, resposta correta e resolução. Elas cobrem:

- Princípio Fundamental da Contagem
- Permutação simples, com repetição e circular
- Arranjo simples
- Combinação simples
- Problemas com restrições e integração de conceitos (anagramas com condições, distribuições, permutações caóticas, princípio da inclusão-exclusão, entre outros)

**Verificação:** todas as 75 respostas foram conferidas por um programa que conta as possibilidades por força bruta (gera todas as filas, grupos, senhas e anagramas e conta um por um). Todas bateram com o gabarito.

---

## 📂 Estrutura do projeto

```
Projeto-Escape-Room/
├── main.py                 # Versão de terminal: menu e fluxo da partida
├── funcoes.py              # Núcleo lógico (usado pelas duas versões)
├── fase1_facil.csv         # Banco de questões da fase 1
├── fase2_basico.csv        #   ... fase 2
├── fase3_intermediario.csv #   ... fase 3
├── fase4_avancado.csv      #   ... fase 4
├── fase5_dificil.csv       #   ... fase 5
│
├── index.html              # Versão web: estrutura das telas
├── estilo.css              # Versão web: aparência, animações e layout de celular
├── jogo.py                 # Versão web: regras, estado e cliques (papel do main.py)
├── cenas.py                # Versão web: desenhos das salas (SVG)
├── historia.py             # Versão web: textos e objetos de cada sala
├── sons.py                 # Versão web: efeitos sonoros e músicas
└── pyscript.toml           # Versão web: arquivos levados para o Python do navegador
```

### Como as duas versões se conectam

O **funcoes.py** concentra a lógica das questões em funções puras e tipadas (*type hints*), separadas da exibição. Graças a isso, a versão web reaproveita o arquivo **sem nenhuma alteração**:

| Função (funcoes.py) | Para que serve |
|---|---|
| `carregar_questoes()` | Lê o CSV de uma fase e transforma cada questão em dicionário |
| `sortear_questao()` | Sorteia uma questão e a retira do banco, para não repetir |
| `verificar_resposta()` | Confere se a alternativa escolhida está correta |
| `formatar_resolucao()` | Monta o texto com a resposta e a resolução |
| `mostrar_instrucao()` | Texto das regras do jogo |

Nos CSVs, a coluna `respostas` guarda as alternativas em formato JSON, por exemplo `["30", "720", "100", "1000"]`.

---

## 🛠️ Tecnologias

| Tecnologia | Uso |
|---|---|
| **Python** | Toda a lógica do jogo, nas duas versões |
| **PyScript** | Executa o Python dentro do navegador |
| **HTML e CSS** | Estrutura e aparência da versão web |
| **SVG** | Ilustrações dos cenários |
| **Web Audio** | Músicas e efeitos sonoros gerados por código |
| **GitHub Pages** | Publicação do jogo por link |

---

## 🚀 Como executar

### Versão web (online)

Acesse o link de **[Jogar agora](https://juliao1288.github.io/Projeto-Escape-Room/)** no navegador do computador ou do celular. Na primeira vez, o carregamento leva alguns segundos, porque o navegador baixa o Python (PyScript).

### Versão web (no computador)

O PyScript precisa de um servidor local; abrir o `index.html` com dois cliques não funciona.

1. Clone o repositório: `git clone https://github.com/juliao1288/Projeto-Escape-Room.git`
2. Abra a pasta no **VS Code** e instale a extensão **Live Server**.
3. Clique com o botão direito no `index.html` e escolha **Open with Live Server**.

Outra opção, sem o VS Code: na pasta do projeto, rode `python -m http.server` e acesse `http://localhost:8000`.

### Versão de terminal

1. Tenha o **Python 3.12 ou superior** instalado. O código usa aspas duplas dentro de f-strings, recurso do Python 3.12.
2. Na pasta do projeto, execute:
   ```bash
   python main.py
   ```

---

## 👥 Equipe

Projeto desenvolvido para a disciplina de **Matemática Discreta**: *Projeto 2 – Escape Room: Jogo Digital de Análise Combinatória*.

- [juliao1288](https://github.com/juliao1288): versão de terminal, lógica do jogo e banco de questões
- [phtc2004](https://github.com/phtc2004): versão web (cenários, mecânicas, sons e interface)

Ferramentas de Inteligência Artificial foram usadas como apoio ao desenvolvimento, como o enunciado permite. As soluções foram compreendidas e validadas pela equipe.
