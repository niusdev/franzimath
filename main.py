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
import musica


def _pausa_com_musica(duracao_ms):
    """Mantem a trilha atualizada durante uma pausa curta."""
    inicio = time.ticks_ms()
    while time.ticks_diff(time.ticks_ms(), inicio) < duracao_ms:
        musica.atualizar()
        time.sleep_ms(10)


def _aguardar_botao_com_musica(pos):
    """Espera uma direcao sem interromper a trilha da tela de resultados."""
    hardware.esperar_soltar()
    while True:
        musica.atualizar()
        tocado = hardware.botao_pressionado()
        if tocado == pos:
            # Feedback imediato da seta de voltar na tela de resultados.
            telas.destacar_voltar()
            _pausa_com_musica(70)
            while not hardware.todos_soltos():
                musica.atualizar()
                time.sleep_ms(2)
            return
        time.sleep_ms(10)


def relatorio_final(placar):
    """Mostra o resumo e toca a trilha de resultados ate o jogador voltar."""
    telas.tela_relatorio(placar)
    print(pontuacao.resumo_serial(placar))
    musica.iniciar("resultado")
    _pausa_com_musica(config.PAUSA_FIM_MS)
    _aguardar_botao_com_musica("baixo")
    musica.parar()


def reiniciar():
    """Rotina de reinicialização (RF12): deixa tudo pronto para nova partida,
    sem reiniciar a placa. Cada partida cria um Placar novo, então os
    contadores já começam zerados; aqui só garantimos buzzer e LED desligados."""
    hardware.alerta_parar()


def aguardar_inicio():
    """Pisca o prompt do menu até qualquer controle de início ser acionado."""
    mostrar_prompt = True
    musica.iniciar("menu")
    leitor = getattr(hardware, "botao_inicio_pressionado",
                     hardware.botao_pressionado)
    liberador = getattr(hardware, "esperar_inicio_soltar",
                        hardware.esperar_soltar)

    while True:
        telas.tela_inicial(mostrar_prompt)
        inicio_ms = time.ticks_ms()
        while time.ticks_diff(time.ticks_ms(), inicio_ms) < 500:
            musica.atualizar()
            if leitor() is not None:
                liberador()
                musica.parar()
                return
            time.sleep_ms(10)
        mostrar_prompt = not mostrar_prompt


def jogo():
    random.seed(time.ticks_us())
    aguardar_inicio()                        # Menu animado: qualquer botão
    while True:
        musica.iniciar("selecao")
        op = menus.escolher_operacao()       # Escolha das operações
        nivel = menus.escolher_nivel()       # Escolha da dificuldade
        if nivel is None:
            continue                         # seta de voltar: escolhe a operação de novo
        musica.parar()                       # nenhuma musica durante a partida
        placar = partida.jogar(op, nivel)    # Partida
        relatorio_final(placar)              # Relatório final
        reiniciar()                          # Nova partida


if __name__ == "__main__":
    try:
        jogo()
    finally:
        # Ao parar o programa no Thonny (botão Stop / Ctrl+C), o PWM do buzzer
        # continuaria ligado; isto o silencia e apaga os LEDs.
        musica.parar()
        hardware.alerta_parar()
