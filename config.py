# config.py - Parâmetros ajustáveis do FranziMath (RNF07)
#
# Tempo, penalidade, pinos, faixas numéricas dos níveis, pontuação e limiares
# da classificação ficam aqui. Para calibrar o jogo, mexa só neste arquivo.

# ---------------------------------------------------------------------------
# PARTIDA
# ---------------------------------------------------------------------------
TEMPO_PARTIDA_S = 60        # duração da partida (RF05)
PENALIDADE_S = 5            # segundos descontados a cada alternativa errada (RF06)
PAUSA_FIM_MS = 2000         # tempo mínimo do relatório final antes de aceitar novo toque

FREQ_BUZZER_HZ = 880        # tom do buzzer no erro (grave e longo)
DURACAO_BEEP_MS = 400       # duração do apito no erro
FREQ_ACERTO_HZ = 1500       # tom do buzzer no acerto (agudo e curto)
DURACAO_ACERTO_MS = 150     # duração do apito no acerto

FATOR_TOM_MUSICA = 0.50     # reduz as frequências das músicas

PASSOS_PROXIMIDADE = 4      # quão longe os distratores podem ficar (calibrar nos testes)

# ---------------------------------------------------------------------------
# PLACA: pinos, display e botões (Franzininho WiFi LAB01)
# ---------------------------------------------------------------------------
PIN_OLED_SDA = 8            # IO8  = OLED_SDA
PIN_OLED_SCL = 9            # IO9  = OLED_SCL
PIN_BUZZER = 17             # IO17 = BUZZER
PIN_LED_VERMELHO = 14       # IO14 = LED vermelho (erro)
PIN_LED_VERDE = 13          # IO13 = LED verde (acerto); IO12 = azul

LARGURA = 128               # display OLED SSD1306 128x64, I2C
ALTURA = 64
ENDERECO_OLED = 0x3C
LARG_CHAR = 8               # fonte padrão do SSD1306: 8x8 pixels por caractere

# Posição na tela -> pino do botão (BT1 = IO7, BT2 = IO6, BT3 = IO5, BT4 = IO4)
BOTOES = {
    "cima": 7,       # BT1
    "esquerda": 6,   # BT2
    "direita": 5,    # BT3
    "baixo": 4,      # BT4
}
POSICOES = ("cima", "direita", "baixo", "esquerda")      # alternativas da questão

# Menu de operações (tela "Escolha a operação"): botão -> operação
MENU_OPERACOES = {
    "cima": "+",        # BT1
    "esquerda": "x",    # BT2
    "direita": "/",     # BT3
    "baixo": "-",       # BT4
}
# Menu de dificuldade (tela "Escolha a dificuldade"): botão -> índice em NIVEIS.
# O botão de baixo (BT4) é o "voltar" (seta), por isso não aparece aqui.
# O nível EXPERIENTE (índice 3) continua definido abaixo, mas fica fora do menu
# porque o fluxograma tem só 3 dificuldades e o BT4 é o voltar.
MENU_NIVEIS = {
    "esquerda": 0,      # BT2 - Fácil
    "cima": 1,          # BT1 - Médio
    "direita": 2,       # BT3 - Difícil
}

# ---------------------------------------------------------------------------
# OPERAÇÕES
# ---------------------------------------------------------------------------
OPERACOES = ("+", "-", "x", "/")

# Nome da operação no registro do console (Shell)
NOMES_OPERACAO = {
    "+": "soma",
    "-": "subtracao",
    "x": "multiplicacao",
    "/": "divisao",
}

# ---------------------------------------------------------------------------
# NÍVEIS DE DIFICULDADE (tabela do projeto)
# ---------------------------------------------------------------------------
# Cada operação guarda duas faixas (mínimo, máximo), uma para cada número:
#   "+" e "-": primeiro e segundo número (na subtração, o maior vira minuendo)
#   "x":       multiplicando e multiplicador
#   "/":       dividendo e divisor (a divisão é sempre exata, divisor >= 1)
# "rotulo": nome mostrado no display (com acento, desenhado por telas.py).
# "erro":    True = os distratores incluem erros típicos de aluno (análise do erro).
# "pontos":  pontos por acerto neste nível (RF09: pontuação baseada nos acertos).
# "limiares": para "Regular", "Bom" e "Muito bom", nesta ordem, o par
#             (acertos mínimos, aproveitamento mínimo em %) exigido.
#             Valores INICIAIS, a calibrar com dados de protótipo e opinião
#             docente (RF11 e RP10): o documento de requisitos os marca como P.
NIVEIS = (
    {   # 0 - FÁCIL
        "nome": "FACIL",
        "rotulo": "Fácil",
        "+": ((0, 9), (0, 9)),
        "-": ((0, 9), (0, 9)),
        "x": ((0, 9), (0, 9)),
        "/": ((0, 9), (1, 9)),
        "erro": False,
        "pontos": 10,
        "limiares": ((6, 50), (12, 70), (18, 85)),
    },
    {   # 1 - MÉDIO
        "nome": "MEDIO",
        "rotulo": "Médio",
        "+": ((10, 99), (10, 99)),
        "-": ((10, 99), (10, 99)),
        "x": ((10, 99), (0, 9)),
        "/": ((10, 99), (1, 9)),
        "erro": True,
        "pontos": 20,
        "limiares": ((4, 50), (8, 70), (12, 85)),
    },
    {   # 2 - DIFÍCIL
        "nome": "DIFICIL",
        "rotulo": "Difícil",
        "+": ((100, 999), (100, 999)),
        "-": ((100, 999), (100, 999)),
        "x": ((10, 99), (10, 99)),
        "/": ((100, 999), (10, 99)),
        "erro": True,
        "pontos": 30,
        "limiares": ((2, 50), (4, 70), (6, 85)),
    },
    {   # 3 - EXPERIENTE
        "nome": "EXPERIENTE",
        "rotulo": "Experiente",
        "+": ((1000, 9999), (1000, 9999)),
        "-": ((1000, 9999), (1000, 9999)),
        "x": ((100, 999), (10, 99)),
        "/": ((1000, 9999), (10, 99)),
        "erro": True,
        "pontos": 40,
        "limiares": ((1, 50), (2, 70), (4, 85)),
    },
)

# ---------------------------------------------------------------------------
# CLASSIFICAÇÃO QUALITATIVA (RF11)
# ---------------------------------------------------------------------------
CLASSES = ("Precisa melhorar", "Regular", "Bom", "Muito bom")
