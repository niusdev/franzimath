# gerador.py - Gerador de questões: operação, resposta correta e 3 distratores
#
# Não conhece display nem botões: só números. Por isso pode ser testado até no
# computador, sem a placa.

import random
import config


def embaralhar(lista):
    """Fisher-Yates. O módulo random do MicroPython não tem shuffle()."""
    for i in range(len(lista) - 1, 0, -1):
        j = random.randint(0, i)
        lista[i], lista[j] = lista[j], lista[i]


def calcular(op, a, b):
    if op == "+":
        return a + b
    if op == "-":
        return a - b
    if op == "x":
        return a * b
    return a // b


# --- operandos e filtros ---------------------------------------------------
def gerar_divisao(faixa_dividendo, faixa_divisor):
    """Divisão sempre exata. Sorteia o divisor (>= 1) e, depois, um quociente
    tal que dividendo = divisor * quociente cai dentro da faixa do dividendo.
    Retorna (dividendo, divisor)."""
    dmin, dmax = faixa_dividendo
    vmin, vmax = faixa_divisor
    if vmin < 1:
        vmin = 1                                   # divisor zero não existe
    while True:
        divisor = random.randint(vmin, vmax)
        qmin = (dmin + divisor - 1) // divisor     # menor quociente que cabe na faixa
        qmax = dmax // divisor                     # maior quociente que cabe na faixa
        if qmin <= qmax:
            return divisor * random.randint(qmin, qmax), divisor


def gerar_operandos(op, nivel):
    """Sorteia os dois números da operação dentro da faixa do nível."""
    f1, f2 = config.NIVEIS[nivel][op]
    if op == "/":
        return gerar_divisao(f1, f2)
    a = random.randint(f1[0], f1[1])
    b = random.randint(f2[0], f2[1])
    if op == "-" and a < b:
        a, b = b, a                                # resultado nunca negativo
    return a, b


def questao_valida(op, a, b, correta):
    """Filtro final: resultado não negativo, divisor válido e divisão sem resto."""
    if correta < 0:
        return False
    if op == "/" and (b < 1 or a % b != 0):
        return False
    return True


# --- distratores -----------------------------------------------------------
def filtrar(candidatos, correta, ja):
    """Mantém só valores >= 0, diferentes da correta e sem repetição."""
    saida = []
    for v in candidatos:
        if v >= 0 and v != correta and v not in ja and v not in saida:
            saida.append(v)
    return saida


def passo_proximidade(correta):
    """Tamanho do 'degrau' dos distratores: 1 até 99, 10 até 999, 100 até 9999..."""
    passo = 1
    limite = 100
    while correta >= limite:
        passo *= 10
        limite *= 10
    return passo


def erros_tipicos(op, a, b, correta, nivel):
    """Respostas erradas que um aluno costuma dar (teoria da análise do erro)."""
    if op == "+" or op == "-":
        # esqueceu ou errou o "vai um" / o empréstimo: erra uma casa decimal
        deltas = [10 ** k for k in range(nivel + 1)]
    elif op == "x":
        # contou um grupo a mais ou a menos, ou errou o vai um do produto parcial
        deltas = [a, b, 10]
    else:
        # erro de tabuada ou de subtração parcial na divisão
        deltas = [1, 2, 10]
    candidatos = []
    for d in deltas:
        candidatos.append(correta + d)
        candidatos.append(correta - d)
    return candidatos


def gerar_distratores(op, a, b, correta, nivel):
    """Calcula os 3 distratores: valores próximos da resposta correta, todos
    diferentes entre si, diferentes da correta e nunca negativos.
    A partir do nível MEDIO, até 2 deles são erros típicos de aluno."""
    escolhidos = []
    if config.NIVEIS[nivel]["erro"]:
        # Um erro típico só entra se ficar perto da resposta (no máximo o dobro
        # dela): 111 não serve de distrator para 11, só denunciaria a correta.
        perto = max(correta, 10)
        tipicos = [v for v in erros_tipicos(op, a, b, correta, nivel) if abs(v - correta) <= perto]
        tipicos = filtrar(tipicos, correta, escolhidos)
        embaralhar(tipicos)
        escolhidos += tipicos[:2]

    passo = passo_proximidade(correta)
    proximos = []
    for k in range(1, config.PASSOS_PROXIMIDADE + 1):
        proximos.append(correta + k * passo)
        proximos.append(correta - k * passo)
    proximos = filtrar(proximos, correta, escolhidos)
    embaralhar(proximos)
    escolhidos += proximos[:3 - len(escolhidos)]

    extra = 1
    while len(escolhidos) < 3:                     # segurança: nunca deve ocorrer
        v = correta + (config.PASSOS_PROXIMIDADE + extra) * passo
        if v not in escolhidos:
            escolhidos.append(v)
        extra += 1
    return escolhidos


# --- questão completa ------------------------------------------------------
def gerar_questao(nivel, op=None):
    """Gera uma questão do nível dado, da operação op (ou de uma sorteada, se
    op for None).
    Retorna (equacao, correta, alternativas), com alternativas = {posição: valor}."""
    while True:
        escolhida = op if op is not None else config.OPERACOES[random.randint(0, 3)]
        a, b = gerar_operandos(escolhida, nivel)
        correta = calcular(escolhida, a, b)
        if questao_valida(escolhida, a, b, correta):
            break
    valores = gerar_distratores(escolhida, a, b, correta, nivel) + [correta]
    embaralhar(valores)
    alternativas = {pos: valores[i] for i, pos in enumerate(config.POSICOES)}
    return "%d %s %d" % (a, escolhida, b), correta, alternativas
