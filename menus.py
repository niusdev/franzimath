# menus.py - Escolha da operação e do nível de dificuldade pelos botões

import time
import config
import hardware
import telas
import musica


def _esperar_escolha(validos):
    """Espera o toque e retorna imediatamente, sem aguardar a soltura."""
    while True:
        musica.atualizar()
        pos = hardware.botao_pressionado()
        if pos is not None and pos in validos:
            return pos
        time.sleep_ms(5)


def _mostrar_feedback_e_liberar():
    """Mantém o destaque visível e a trilha ativa enquanto o controle é solto."""
    inicio = time.ticks_ms()
    while time.ticks_diff(time.ticks_ms(), inicio) < 70:
        musica.atualizar()
        time.sleep_ms(2)
    while not hardware.todos_soltos():
        musica.atualizar()
        time.sleep_ms(2)


def escolher_operacao():
    """Tela "Escolha a operação". Retorna "+", "-", "x" ou "/"."""
    telas.tela_operacoes()
    pos = _esperar_escolha(list(config.MENU_OPERACOES.keys()))
    telas.destacar_operacao(pos)
    _mostrar_feedback_e_liberar()
    return config.MENU_OPERACOES[pos]


def escolher_nivel():
    """Tela "Escolha a dificuldade". Retorna o índice do nível em
    config.NIVEIS, ou None se o jogador apertou o voltar (BT4)."""
    telas.tela_niveis()
    validos = list(config.MENU_NIVEIS.keys()) + ["baixo"]
    pos = _esperar_escolha(validos)
    telas.destacar_nivel(pos)
    _mostrar_feedback_e_liberar()
    if pos == "baixo":
        return None
    return config.MENU_NIVEIS[pos]
