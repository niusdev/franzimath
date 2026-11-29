# musica.py - trilhas sonoras originais do FranziMath
# Reproducao nao bloqueante: o jogo continua lendo controles enquanto a musica toca.
# As frequencias sao notas de buzzer passivo; 0 representa uma pausa.

import time
import hardware
import config

# Cada item e (frequencia_em_Hz, duracao_em_ms).
# As melodias sao originais e ficam em loop enquanto a respectiva tela estiver ativa.
MUSICAS = {
    "menu": (
        (659, 170), (784, 170), (988, 260), (784, 170),
        (659, 170), (523, 320), (0, 120),
        (587, 170), (698, 170), (880, 260), (698, 170),
        (784, 360), (0, 220),
    ),
    # Trilha de quiz: arpejos curtos, sincopados e ascendentes.
    "selecao": (
        (784, 110), (0, 55), (784, 110), (988, 150),
        (1175, 180), (988, 110), (784, 110), (659, 180),
        (784, 110), (0, 55), (880, 110), (1047, 150),
        (1319, 180), (1047, 110), (880, 110), (784, 180),
        (988, 110), (1175, 110), (1319, 150), (1568, 220),
        (1319, 110), (1175, 110), (988, 220), (0, 180),
    ),
    "resultado": (
        (523, 190), (659, 190), (784, 190), (1047, 360),
        (988, 150), (1047, 150), (1175, 420), (0, 180),
        (784, 190), (880, 190), (1047, 190), (1319, 420),
        (1175, 180), (1047, 180), (988, 420), (0, 260),
    ),
}

_ativa = False
_notas = ()
_indice = 0
_proxima_ms = 0


def iniciar(nome):
    """Inicia uma trilha em loop: 'menu', 'selecao' ou 'resultado'."""
    global _ativa, _notas, _indice, _proxima_ms
    if nome not in MUSICAS:
        raise ValueError("Trilha desconhecida: " + str(nome))

    parar()
    hardware.alerta_parar()
    _notas = MUSICAS[nome]
    _indice = 0
    _ativa = True
    _proxima_ms = time.ticks_ms()
    atualizar()


def atualizar():
    """Avança a trilha e processa os botões de volume sem bloquear."""
    global _indice, _proxima_ms
    hardware.volume_atualizar()
    if not _ativa:
        return

    agora = time.ticks_ms()
    if time.ticks_diff(agora, _proxima_ms) < 0:
        return

    frequencia, duracao = _notas[_indice]
    
    # Ajusta o tom da música para ficar mais grave
    if frequencia > 0:
        frequencia = int(frequencia * config.FATOR_TOM_MUSICA)
    
    hardware.musica_tocar(frequencia)
    
    _proxima_ms = time.ticks_add(agora, duracao)
    _indice = (_indice + 1) % len(_notas)


def parar():
    """Interrompe a trilha e silencia o buzzer."""
    global _ativa, _notas, _indice
    _ativa = False
    _notas = ()
    _indice = 0
    hardware.alerta_parar()
