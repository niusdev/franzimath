# telas.py - Desenho de todas as telas no display OLED (128x64)
#
# A fonte do display não tem acentos nem texto girado; por isso este módulo
# desenha as letras acentuadas (á é í ó ú â ê ô ã õ ç) e gira textos
# (alternativas das laterais) por conta própria.

import math
import framebuf
import config
import menu_imagens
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

# Guarda o ultimo quadro enviado ao OLED. Assim, quando apenas uma oval muda,
# transmitimos somente a pequena regiao alterada em vez dos 1024 bytes da tela.
_ultimo_quadro_oled = None

def _mostrar_completo():
    """Envia a tela inteira e sincroniza a copia usada na proxima atualizacao."""
    global _ultimo_quadro_oled
    oled.show()
    _ultimo_quadro_oled = bytes(oled.buffer)

def _enviar_regiao(x0, page0, x1, page1):
    """Envia colunas/paginas alteradas, compatível com drivers SSD1306 comuns."""
    if hasattr(oled, "show_region"):
        oled.show_region(x0, page0 * 8, x1 - x0 + 1, (page1 - page0 + 1) * 8)
        return

    # Compatibilidade com o driver SSD1306 padrão usado na Franzininho.
    # O buffer do SSD1306 é organizado em páginas de 8 pixels.
    if hasattr(oled, "write_cmd") and hasattr(oled, "write_data"):
        oled.write_cmd(0x21)  # SET_COLUMN_ADDR
        oled.write_cmd(x0)
        oled.write_cmd(x1)
        oled.write_cmd(0x22)  # SET_PAGE_ADDR
        oled.write_cmd(page0)
        oled.write_cmd(page1)
        dados = bytearray()
        for pagina in range(page0, page1 + 1):
            inicio = pagina * config.LARGURA + x0
            fim = pagina * config.LARGURA + x1 + 1
            dados.extend(oled.buffer[inicio:fim])
        oled.write_data(dados)
        return

    # Ultimo recurso para drivers que não exponham a escrita por região.
    oled.show()


def _mostrar_diferencas():
    """Atualiza somente o retângulo que mudou desde o último quadro enviado."""
    global _ultimo_quadro_oled
    atual = bytes(oled.buffer)
    anterior = _ultimo_quadro_oled
    if anterior is None or len(anterior) != len(atual):
        _mostrar_completo()
        return
    if atual == anterior:
        return

    x0 = config.LARGURA
    x1 = -1
    page0 = (config.ALTURA + 7) // 8
    page1 = -1
    largura = config.LARGURA
    for indice in range(len(atual)):
        if atual[indice] != anterior[indice]:
            pagina, coluna = divmod(indice, largura)
            if coluna < x0:
                x0 = coluna
            if coluna > x1:
                x1 = coluna
            if pagina < page0:
                page0 = pagina
            if pagina > page1:
                page1 = pagina

    _enviar_regiao(x0, page0, x1, page1)
    _ultimo_quadro_oled = atual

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
        elif ch == "÷":
            # Glifo de divisão 8x8: dois pontos e traço horizontal.
            alvo.fill_rect(x + 3, y + 0, 2, 2, cor)
            alvo.fill_rect(x + 1, y + 3, 6, 2, cor)
            alvo.fill_rect(x + 3, y + 6, 2, 2, cor)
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
        # X compacto, com pontas um pouco mais longas e traços grossos.
        alcance = max(2, r - 2)
        for i in range(-alcance, alcance + 1):
            oled.fill_rect(cx + i, cy + i, 3, 3, cor)
            oled.fill_rect(cx + i, cy - i, 3, 3, cor)
        return
    oled.fill_rect(cx - r, cy - 1, 2 * r + 1, 3, cor)          # traço horizontal
    if op == "+":
        oled.fill_rect(cx - 1, cy - r, 3, 2 * r + 1, cor)      # traço vertical
    elif op == "/":
        oled.fill_rect(cx - 1, cy - r, 3, 2, cor)              # ponto de cima
        oled.fill_rect(cx - 1, cy + r - 1, 3, 2, cor)          # ponto de baixo


# --- ovais dos botões -------------------------------------------------------
def _desenhar_oval(cx, cy, rx, ry, invertida=False):
    """Desenha oval normal ou invertida, mantendo borda branca de 1 pixel."""
    oled.ellipse(cx, cy, rx, ry, BRANCO, True)
    if invertida:
        # A oval preta interna deixa apenas um arco branco fino ao redor.
        oled.ellipse(cx, cy, max(1, rx - 1), max(1, ry - 1), PRETO, True)


def _oval_cima(n, invertida=False):
    """Oval de cima para um texto de n letras. Texto vai em y=2."""
    rx = max(OVAL_H_MIN, int(6.3 * n) + 2)
    _desenhar_oval(CX, 0, rx, OVAL_H_ALTURA, invertida)


def _oval_baixo(n, invertida=False):
    rx = max(OVAL_H_MIN, int(6.3 * n) + 2)
    _desenhar_oval(CX, config.ALTURA - 1, rx, OVAL_H_ALTURA, invertida)


def _rx_lateral(n):
    """Largura da oval lateral para um texto girado de n letras."""
    metade = (AVANCO_GIRADO * n) // 2 + 1
    s = math.sqrt(max(1 - (metade / OVAL_V_ALTURA) ** 2, 0.05))
    return max(OVAL_V_MIN, int(9 / s) + 1)


def _lateral_esquerda(texto, invertida=False):
    n = len(texto)
    _desenhar_oval(0, CY, _rx_lateral(n), OVAL_V_ALTURA, invertida)
    _texto_girado(texto, 1, CY - (AVANCO_GIRADO * n + 1) // 2,
                  "ccw", BRANCO if invertida else PRETO)


def _lateral_direita(texto, invertida=False):
    n = len(texto)
    _desenhar_oval(config.LARGURA - 1, CY, _rx_lateral(n), OVAL_V_ALTURA, invertida)
    _texto_girado(texto, config.LARGURA - 9, CY - (AVANCO_GIRADO * n + 1) // 2,
                  "cw", BRANCO if invertida else PRETO)


def _texto_cima(texto, invertida=False):
    _oval_cima(len(texto), invertida)
    _texto(oled, texto, x_centro(texto), Y_TEXTO_CIMA,
           BRANCO if invertida else PRETO)


def _texto_baixo(texto, invertida=False):
    _oval_baixo(len(texto), invertida)
    _texto(oled, texto, x_centro(texto), Y_TEXTO_BAIXO,
           BRANCO if invertida else PRETO)


def _botao_voltar(invertida=False):
    _desenhar_oval(CX, config.ALTURA - 1, 22, OVAL_H_ALTURA, invertida)
    _imagem(SETA_VOLTAR, CX - 7, 53, BRANCO if invertida else PRETO)


def _linhas_centro(linhas, y):
    for linha in linhas:
        _texto(oled, linha, x_centro(linha), y, BRANCO)
        y += 12


# Imagens do menu inicial: dois framebuffers 128x64 pré-carregados.
# Os bytes de menu_imagens têm o bit 0 como pixel mais à esquerda, que no
# MicroPython é o formato MONO_HMSB (MONO_HLSB seria o contrário e embaralha a imagem).
_FB_MENU_COM_PROMPT = framebuf.FrameBuffer(
    bytearray(menu_imagens.LOGO_COM_PROMPT),
    config.LARGURA, config.ALTURA, framebuf.MONO_HMSB
)
_FB_MENU_SEM_PROMPT = framebuf.FrameBuffer(
    bytearray(menu_imagens.LOGO_SEM_PROMPT),
    config.LARGURA, config.ALTURA, framebuf.MONO_HMSB
)

# --- telas ------------------------------------------------------------------
def _icone_operacao(op, x, y):
    """Quadrado arredondado 16x16 branco com o símbolo em preto (título)."""
    oled.fill_rect(x, y, 16, 16, BRANCO)
    for cx, cy in ((x, y), (x + 15, y), (x, y + 15), (x + 15, y + 15)):
        oled.pixel(cx, cy, PRETO)
    _simbolo(op, x + 7, y + 7, PRETO, 4)


def tela_inicial(mostrar_prompt=True):
    """Mostra uma das duas artes monocromáticas do menu inicial."""
    oled.fill(0)
    imagem = _FB_MENU_COM_PROMPT if mostrar_prompt else _FB_MENU_SEM_PROMPT
    oled.blit(imagem, 0, 0)
    _mostrar_completo()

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
    _mostrar_completo()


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
    _mostrar_completo()


def _desenhar_cronometro(segundos):
    _imagem(AMPULHETA, TEMPO_X, TEMPO_Y, BRANCO)
    oled.text("%d" % segundos, TEMPO_X + 9, TEMPO_Y)


def desenhar_tempo(segundos):
    """Atualiza só o cronômetro (ampulheta e segundos)."""
    oled.fill_rect(TEMPO_X, TEMPO_Y, 26, 8, 0)
    _desenhar_cronometro(segundos)
    _mostrar_diferencas()


def desenhar_questao(equacao, alternativas, bloqueadas, segundos):
    """Equação no centro, uma alternativa em cada oval (na posição do botão
    que a escolhe) e o cronômetro no canto. Alternativa bloqueada vira X."""
    oled.fill(0)

    def texto(pos):
        return "X" if pos in bloqueadas else str(alternativas[pos])

    _texto_cima(texto("cima"), "cima" in bloqueadas)
    _texto_baixo(texto("baixo"), "baixo" in bloqueadas)
    _lateral_esquerda(texto("esquerda"), "esquerda" in bloqueadas)
    _lateral_direita(texto("direita"), "direita" in bloqueadas)
    equacao_visual = equacao.replace("/", "÷")
    _texto(oled, equacao_visual, x_centro(equacao_visual), Y_EQUACAO)
    _desenhar_cronometro(segundos)
    _mostrar_diferencas()



def destacar_operacao(pos):
    """Inverte somente a oval da operação que acabou de ser selecionada."""
    m = config.MENU_OPERACOES
    if pos == "cima":
        _desenhar_oval(CX, 0, OVAL_H_MIN, OVAL_H_ALTURA, True)
        _simbolo(m[pos], CX, 6, BRANCO)
    elif pos == "baixo":
        _desenhar_oval(CX, config.ALTURA - 1, OVAL_H_MIN, OVAL_H_ALTURA, True)
        _simbolo(m[pos], CX, 57, BRANCO)
    elif pos == "esquerda":
        _desenhar_oval(0, CY, OVAL_V_MIN + 1, OVAL_V_ALTURA, True)
        _simbolo(m[pos], 5, CY, BRANCO)
    elif pos == "direita":
        _desenhar_oval(config.LARGURA - 1, CY, OVAL_V_MIN + 1, OVAL_V_ALTURA, True)
        _simbolo(m[pos], config.LARGURA - 6, CY, BRANCO)
    _mostrar_diferencas()


def destacar_nivel(pos):
    """Inverte a oval da dificuldade (ou a seta de voltar) selecionada."""
    m = config.MENU_NIVEIS
    if pos == "baixo":
        _botao_voltar(True)
    elif pos == "cima":
        _texto_cima(config.NIVEIS[m[pos]]["rotulo"], True)
    elif pos == "esquerda":
        _lateral_esquerda(config.NIVEIS[m[pos]]["rotulo"], True)
    elif pos == "direita":
        _lateral_direita(config.NIVEIS[m[pos]]["rotulo"], True)
    _mostrar_diferencas()

def destacar_alternativa(pos, alternativas):
    """Inverte brevemente a alternativa escolhida, sem acrescentar X."""
    valor = str(alternativas[pos])
    if pos == "cima":
        _texto_cima(valor, True)
    elif pos == "baixo":
        _texto_baixo(valor, True)
    elif pos == "esquerda":
        _lateral_esquerda(valor, True)
    elif pos == "direita":
        _lateral_direita(valor, True)
    _mostrar_diferencas()


def destacar_voltar():
    """Inverte a oval com a seta de voltar na tela de resultados."""
    _botao_voltar(True)
    _mostrar_diferencas()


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
    _mostrar_completo()
