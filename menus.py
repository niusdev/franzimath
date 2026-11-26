# menus.py - Escolha da operação e do nível de dificuldade pelos botões

import time
import config
import hardware
import telas


def _esperar_escolha(validos):
    """Espera o toque em um dos botões de validos (lista de posições).
    Retorna a posição tocada, já depois de soltar o botão para o toque não
    valer também na tela seguinte."""
    while True:
        pos = hardware.botao_pressionado()
        if pos is not None and pos in validos:
            hardware.esperar_soltar()
            return pos
        time.sleep_ms(10)


def escolher_operacao():
    """Tela "Escolha a operação". Retorna "+", "-", "x" ou "/"."""
    telas.tela_operacoes()
    pos = _esperar_escolha(list(config.MENU_OPERACOES.keys()))
    return config.MENU_OPERACOES[pos]


def escolher_nivel():
    """Tela "Escolha a dificuldade". Retorna o índice do nível em
    config.NIVEIS, ou None se o jogador apertou o voltar (BT4)."""
    telas.tela_niveis()
    validos = list(config.MENU_NIVEIS.keys()) + ["baixo"]
    pos = _esperar_escolha(validos)
    if pos == "baixo":
        return None
    return config.MENU_NIVEIS[pos]
