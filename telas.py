# telas.py - Desenho de todas as telas no display OLED (128x64)
#
# A fonte do display não tem acentos nem texto girado; por isso este módulo
# desenha as letras acentuadas (á é í ó ú â ê ô ã õ ç) e gira textos
# (alternativas das laterais) por conta própria.

import math
import framebuf
import config
from hardware import oled

BRANCO = 1
PRETO = 0

# --- geometria (pixels) -----------------------------------------------------
CX = config.LARGURA // 2            # 64: centro horizontal
CY = config.ALTURA // 2             # 32: centro vertical
OVAL_H_ALTURA = 13                  # raio vertical das ovais de cima e de baixo
OVAL_H_MIN = 26                     # raio horizontal mínimo dessas ovais
OVAL_V_ALTURA = 31                  # raio vertical das ovais da esquerda e da direita
OVAL_V_MIN = 11                     # raio horizontal mínimo dessas ovais
Y_TEXTO_CIMA = 2                    # y do texto dentro da oval de cima
Y_TEXTO_BAIXO = 54                  # y do texto dentro da oval de baixo
Y_EQUACAO = 28
TEMPO_X, TEMPO_Y = 14, 15           # cronômetro (ampulheta + segundos)
AVANCO = 8                          # largura de cada letra (fonte 8x8)
AVANCO_GIRADO = 7                   # letra girada: um pouco mais junta, cabe mais texto

# --- pequenas imagens (# = pixel aceso) ------------------------------------
AMPULHETA = (
    "#######",
    ".#####.",
    "..###..",
    "...#...",
    "..#.#..",
    ".#####.",
    "#######",
)
SETA_VOLTAR = (
    "....#.........",
    "...##.........",
    "..###.........",
    ".#############",
    "##############",
    ".#############",
    "..###.........",
    "...##.........",
    "....#.........",
)

# --- letras acentuadas: letra base + marca desenhada nas 2 linhas de cima ---
ACENTOS = {
    "á": ("a", "agudo"), "é": ("e", "agudo"), "í": ("i", "agudo"),
    "ó": ("o", "agudo"), "ú": ("u", "agudo"),
    "â": ("a", "circ"), "ê": ("e", "circ"), "ô": ("o", "circ"),
    "ã": ("a", "til"), "õ": ("o", "til"),
    "ç": ("c", "cedilha"),
}
# Pixels (dx, dy) da marca, relativos ao canto da célula 8x8 da letra.
# Se alguma marca ficar feia no display, ajuste aqui.
MARCAS = {
    "agudo": ((4, 0), (3, 1)),
    "circ": ((2, 1), (3, 0), (4, 0), (5, 1)),
    "til": ((2, 1), (3, 0), (4, 1), (5, 0)),
    "cedilha": ((3, 7), (4, 7)),
}


def x_centro(texto):
    return (config.LARGURA - AVANCO * len(texto)) // 2


def _texto(alvo, s, x, y, cor=BRANCO, avanco=AVANCO):
    """Escreve s em alvo (display ou FrameBuffer), com letras acentuadas."""
    fundo = 1 - cor
    for ch in s:
        if ch in ACENTOS:
            base, tipo = ACENTOS[ch]
            if base == "i":
                alvo.fill_rect(x, y, 8, 2, fundo)      # tira o pingo do i
            alvo.text(base, x, y, cor)
            for dx, dy in MARCAS[tipo]:
                alvo.pixel(x + dx, y + dy, cor)
        else:
            alvo.text(ch, x, y, cor)
        x += avanco


def _buffer_texto(s, avanco):
    """Escreve s em um FrameBuffer pequeno. Retorna (buffer, largura)."""
    larg = avanco * len(s) + 1
    fb = framebuf.FrameBuffer(bytearray(larg), larg, 8, framebuf.MONO_VLSB)
    fb.fill(0)
    _texto(fb, s, 0, 0, 1, avanco)
    return fb, larg


def _texto_girado(s, x, y, sentido, cor):
    """Texto girado 90 graus. Ocupa 8 colunas a partir de x e altura de
    AVANCO_GIRADO * len(s) + 1 pixels a partir de y.
    sentido "ccw": lê de baixo para cima (lado esquerdo da tela);
    sentido "cw": lê de cima para baixo (lado direito da tela)."""
    fb, larg = _buffer_texto(s, AVANCO_GIRADO)
    for px in range(larg):
        for py in range(8):
            if fb.pixel(px, py):
                if sentido == "ccw":
                    oled.pixel(x + py, y + larg - 1 - px, cor)
                else:
                    oled.pixel(x + 7 - py, y + px, cor)


def _texto_ampliado(s, x, y, escala):
    """Texto com cada pixel ampliado escala vezes (título)."""
    fb, larg = _buffer_texto(s, AVANCO)
    for px in range(larg):
        for py in range(8):
            if fb.pixel(px, py):
                oled.fill_rect(x + px * escala, y + py * escala, escala, escala, BRANCO)


def _imagem(linhas, x, y, cor):
    for j in range(len(linhas)):
        for i in range(len(linhas[j])):
            if linhas[j][i] == "#":
                oled.pixel(x + i, y + j, cor)


def _simbolo(op, cx, cy, cor, r=5):
    """Símbolo da operação (+ - x /) centrado em (cx, cy), com raio r."""
    if op == "x":
        for i in range(-r, r + 1):
            oled.fill_rect(cx + i, cy + i, 2, 2, cor)
            oled.fill_rect(cx + i, cy - i, 2, 2, cor)
        return
    oled.fill_rect(cx - r, cy - 1, 2 * r + 1, 3, cor)          # traço horizontal
    if op == "+":
        oled.fill_rect(cx - 1, cy - r, 3, 2 * r + 1, cor)      # traço vertical
    elif op == "/":
        oled.fill_rect(cx - 1, cy - r, 3, 2, cor)              # ponto de cima
        oled.fill_rect(cx - 1, cy + r - 1, 3, 2, cor)          # ponto de baixo


# --- ovais dos botões -------------------------------------------------------
def _oval_cima(n):
    """Oval de cima para um texto de n letras. Retorna nada; texto vai em y=2."""
    rx = max(OVAL_H_MIN, int(6.3 * n) + 2)
    oled.ellipse(CX, 0, rx, OVAL_H_ALTURA, BRANCO, True)


def _oval_baixo(n):
    rx = max(OVAL_H_MIN, int(6.3 * n) + 2)
    oled.ellipse(CX, config.ALTURA - 1, rx, OVAL_H_ALTURA, BRANCO, True)


def _rx_lateral(n):
    """Largura da oval lateral para um texto girado de n letras."""
    metade = (AVANCO_GIRADO * n) // 2 + 1
    s = math.sqrt(max(1 - (metade / OVAL_V_ALTURA) ** 2, 0.05))
    return max(OVAL_V_MIN, int(9 / s) + 1)


def _lateral_esquerda(texto):
    n = len(texto)
    oled.ellipse(0, CY, _rx_lateral(n), OVAL_V_ALTURA, BRANCO, True)
    _texto_girado(texto, 1, CY - (AVANCO_GIRADO * n + 1) // 2, "ccw", PRETO)


def _lateral_direita(texto):
    n = len(texto)
    oled.ellipse(config.LARGURA - 1, CY, _rx_lateral(n), OVAL_V_ALTURA, BRANCO, True)
    _texto_girado(texto, config.LARGURA - 9, CY - (AVANCO_GIRADO * n + 1) // 2, "cw", PRETO)


def _texto_cima(texto):
    _oval_cima(len(texto))
    _texto(oled, texto, x_centro(texto), Y_TEXTO_CIMA, PRETO)


def _texto_baixo(texto):
    _oval_baixo(len(texto))
    _texto(oled, texto, x_centro(texto), Y_TEXTO_BAIXO, PRETO)


def _botao_voltar():
    oled.ellipse(CX, config.ALTURA - 1, 22, OVAL_H_ALTURA, BRANCO, True)
    _imagem(SETA_VOLTAR, CX - 7, 53, PRETO)


def _linhas_centro(linhas, y):
    for linha in linhas:
        _texto(oled, linha, x_centro(linha), y, BRANCO)
        y += 12


# --- telas ------------------------------------------------------------------
def _icone_operacao(op, x, y):
    """Quadrado arredondado 16x16 branco com o símbolo em preto (título)."""
    oled.fill_rect(x, y, 16, 16, BRANCO)
    for cx, cy in ((x, y), (x + 15, y), (x, y + 15), (x + 15, y + 15)):
        oled.pixel(cx, cy, PRETO)
    _simbolo(op, x + 7, y + 7, PRETO, 4)


def tela_inicial():
    """Menu do jogo (título)."""
    oled.fill(0)
    _texto_ampliado("Franzi", 0, 2, 2)
    _icone_operacao("+", 96, 2)
    _icone_operacao("-", 112, 2)
    _texto_ampliado("Math", 32, 22, 2)
    _icone_operacao("x", 96, 22)
    _icone_operacao("/", 112, 22)
    for texto, y in (("Aperte qualquer", 46), ("botão", 55)):
        _texto(oled, texto, x_centro(texto), y)
    oled.show()


def tela_operacoes():
    """Escolha da operação: cada símbolo fica na posição do seu botão."""
    m = config.MENU_OPERACOES
    oled.fill(0)
    oled.ellipse(CX, 0, OVAL_H_MIN, OVAL_H_ALTURA, BRANCO, True)
    _simbolo(m["cima"], CX, 6, PRETO)
    oled.ellipse(CX, config.ALTURA - 1, OVAL_H_MIN, OVAL_H_ALTURA, BRANCO, True)
    _simbolo(m["baixo"], CX, 57, PRETO)
    oled.ellipse(0, CY, OVAL_V_MIN + 1, OVAL_V_ALTURA, BRANCO, True)
    _simbolo(m["esquerda"], 5, CY, PRETO)
    oled.ellipse(config.LARGURA - 1, CY, OVAL_V_MIN + 1, OVAL_V_ALTURA, BRANCO, True)
    _simbolo(m["direita"], config.LARGURA - 6, CY, PRETO)
    _linhas_centro(("Escolha a", "operação"), 22)
    oled.show()


def tela_niveis():
    """Escolha da dificuldade; a seta embaixo (BT4) volta à escolha da operação."""
    m = config.MENU_NIVEIS
    rotulo = lambda pos: config.NIVEIS[m[pos]]["rotulo"]
    oled.fill(0)
    _texto_cima(rotulo("cima"))
    _lateral_esquerda(rotulo("esquerda"))
    _lateral_direita(rotulo("direita"))
    _botao_voltar()
    _linhas_centro(("Escolha a", "dificuldade"), 22)
    oled.show()


def _desenhar_cronometro(segundos):
    _imagem(AMPULHETA, TEMPO_X, TEMPO_Y, BRANCO)
    oled.text("%d" % segundos, TEMPO_X + 9, TEMPO_Y)


def desenhar_tempo(segundos):
    """Atualiza só o cronômetro (ampulheta e segundos)."""
    oled.fill_rect(TEMPO_X, TEMPO_Y, 26, 8, 0)
    _desenhar_cronometro(segundos)
    oled.show()


def desenhar_questao(equacao, alternativas, bloqueadas, segundos):
    """Equação no centro, uma alternativa em cada oval (na posição do botão
    que a escolhe) e o cronômetro no canto. Alternativa bloqueada vira X."""
    oled.fill(0)

    def texto(pos):
        return "X" if pos in bloqueadas else str(alternativas[pos])

    _texto_cima(texto("cima"))
    _texto_baixo(texto("baixo"))
    _lateral_esquerda(texto("esquerda"))
    _lateral_direita(texto("direita"))
    oled.text(equacao, x_centro(equacao), Y_EQUACAO)
    _desenhar_cronometro(segundos)
    oled.show()


def tela_relatorio(placar):
    """Relatório final: acertos, erros, pontuação e classificação. A seta
    embaixo (BT4) volta ao menu para uma nova partida."""
    oled.fill(0)
    _texto(oled, "Acertos: %d" % placar.acertos, 0, 0)
    _texto(oled, "Erros: %d" % placar.erros, 0, 10)
    _texto(oled, "Pontuação: %d" % placar.pontuacao(), 0, 20)
    oled.fill_rect(0, 32, config.LARGURA, 11, BRANCO)         # faixa da classificação
    classe = placar.classificacao()
    _texto(oled, classe, 0, 34, PRETO)
    _botao_voltar()
    oled.show()
