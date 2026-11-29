# partida.py - Motor de partida: cronômetro, penalidade, bloqueio e contadores

import time
import config
import hardware
import gerador
import telas
from pontuacao import Placar


def restante_ms(inicio, penalidade_ms):
    """Tempo que falta, em ms: duração - penalidades - tempo decorrido."""
    decorrido = time.ticks_diff(time.ticks_ms(), inicio)
    return config.TEMPO_PARTIDA_S * 1000 - penalidade_ms - decorrido


def segundos_na_tela(ms):
    return (ms + 999) // 1000        # arredonda para cima: 59,2 s mostra 60


def nova_questao(op, nivel):
    equacao, correta, alternativas = gerador.gerar_questao(nivel, op)
    print("Questao: %s = %d | alternativas: %s" % (equacao, correta, alternativas))
    return equacao, correta, alternativas


def jogar(op, nivel):
    """Roda uma partida inteira da operação e do nível dados.
    Retorna o Placar com os acertos e erros acumulados."""
    placar = Placar(op, nivel)
    penalidade_ms = 0
    bloqueadas = set()
    segurando = False        # True enquanto um botão continua apertado

    equacao, correta, alternativas = nova_questao(op, nivel)
    inicio = time.ticks_ms()
    ultimo_seg = config.TEMPO_PARTIDA_S
    telas.desenhar_questao(equacao, alternativas, bloqueadas, ultimo_seg)

    while True:
        falta = restante_ms(inicio, penalidade_ms)
        hardware.alerta_atualizar()
        if falta <= 0:
            break

        seg = segundos_na_tela(falta)
        if seg != ultimo_seg:
            ultimo_seg = seg
            telas.desenhar_tempo(seg)

        pos = hardware.botao_pressionado()
        if pos is None:
            segurando = False
        elif not segurando:
            # Só conta o toque quando o botão é apertado, não enquanto segura.
            segurando = True
            if pos in bloqueadas:
                pass                         # botão desabilitado: ignora
            else:
                telas.destacar_alternativa(pos, alternativas)
                time.sleep_ms(55)
            if pos not in bloqueadas and alternativas[pos] == correta:
                placar.registrar_acerto()
                hardware.alerta_acerto()
                print("ACERTOU | acertos: %d | erros: %d | restam %d s" % (placar.acertos, placar.erros, seg))
                equacao, correta, alternativas = nova_questao(op, nivel)
                bloqueadas = set()
                telas.desenhar_questao(equacao, alternativas, bloqueadas, seg)
            elif pos not in bloqueadas:
                placar.registrar_erro()
                bloqueadas.add(pos)
                penalidade_ms += config.PENALIDADE_S * 1000
                hardware.alerta_erro()
                falta = restante_ms(inicio, penalidade_ms)
                print("ERROU | -%d s | acertos: %d | erros: %d | restam %d s" % (
                    config.PENALIDADE_S, placar.acertos, placar.erros, max(falta, 0) // 1000))
                if falta <= 0:
                    break
                ultimo_seg = segundos_na_tela(falta)
                telas.desenhar_questao(equacao, alternativas, bloqueadas, ultimo_seg)

        time.sleep_ms(10)

    hardware.alerta_parar()
    return placar
