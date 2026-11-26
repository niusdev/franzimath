# main.py - FranziMath: fluxo da gameplay
# Placa: Franzininho WiFi LAB01 (ESP32-S2) | Linguagem: MicroPython
#
# Fluxo (fluxograma da gameplay):
#   Menu do jogo (qualquer botão) -> Escolha da operação -> Escolha da
#   dificuldade (a seta de BT4 volta à operação) -> Partida de 60 s
#   -> Relatório final (BT4 = voltar) -> nova partida (volta à escolha da
#   operação, sem reiniciar a placa).
#
# Módulos (todos precisam estar na placa):
#   config.py     parâmetros ajustáveis, níveis, pontuação e limiares
#   hardware.py   display, botões, buzzer e LED
#   gerador.py    gerador de questões e distratores
#   pontuacao.py  placar, pontuação e classificação qualitativa
#   telas.py      desenho das telas
#   menus.py      escolha da operação e do nível
#   partida.py    motor de partida (cronômetro, penalidade, bloqueio)

import time
import random
import config
import hardware
import telas
import menus
import partida
import pontuacao


def relatorio_final(placar):
    """Relatório final: mostra o resumo, registra no console e espera um toque."""
    telas.tela_relatorio(placar)
    print(pontuacao.resumo_serial(placar))
    time.sleep_ms(config.PAUSA_FIM_MS)       # evita pular o relatório sem querer
    hardware.aguardar_botao("baixo")         # BT4 = seta de voltar


def reiniciar():
    """Rotina de reinicialização (RF12): deixa tudo pronto para nova partida,
    sem reiniciar a placa. Cada partida cria um Placar novo, então os
    contadores já começam zerados; aqui só garantimos buzzer e LED desligados."""
    hardware.alerta_parar()


def jogo():
    random.seed(time.ticks_us())
    telas.tela_inicial()                     # Menu do jogo
    hardware.aguardar_botao()
    while True:
        op = menus.escolher_operacao()       # Escolha das operações
        nivel = menus.escolher_nivel()       # Escolha da dificuldade
        if nivel is None:
            continue                         # seta de voltar: escolhe a operação de novo
        placar = partida.jogar(op, nivel)    # Partida
        relatorio_final(placar)              # Relatório final
        reiniciar()                          # Nova partida


if __name__ == "__main__":
    jogo()
