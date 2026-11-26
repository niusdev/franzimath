# hardware.py - Interface de entrada e saída: display OLED, botões, buzzer e LED
#
# É o único módulo que conhece os pinos da placa. Os outros módulos só chamam
# as funções daqui.

import time
from machine import Pin, PWM, I2C
import ssd1306
import config

# ---------------------------------------------------------------------------
# DISPOSITIVOS
# ---------------------------------------------------------------------------
i2c = I2C(0, scl=Pin(config.PIN_OLED_SCL), sda=Pin(config.PIN_OLED_SDA), freq=100000)
oled = ssd1306.SSD1306_I2C(config.LARGURA, config.ALTURA, i2c, config.ENDERECO_OLED)

# Botões com pull-up interno: solto = 1, pressionado = 0
botoes = {pos: Pin(pino, Pin.IN, Pin.PULL_UP) for pos, pino in config.BOTOES.items()}

led_vermelho = Pin(config.PIN_LED_VERMELHO, Pin.OUT, value=0)
led_verde = Pin(config.PIN_LED_VERDE, Pin.OUT, value=0)
pino_buzzer = Pin(config.PIN_BUZZER, Pin.OUT, value=0)


# ---------------------------------------------------------------------------
# ALERTAS DE ERRO E DE ACERTO (buzzer + LED), sem travar o cronômetro
# ---------------------------------------------------------------------------
# O apito não usa sleep: ele liga aqui e é desligado por alerta_atualizar(),
# chamada a cada volta do laço da partida. Assim o tempo e os botões continuam
# sendo lidos enquanto o buzzer toca.
_beep_pwm = None
_beep_inicio_ms = 0
_beep_dur_ms = 0


def alerta_parar():
    """Desliga o buzzer e os LEDs vermelho e verde."""
    global _beep_pwm
    if _beep_pwm is not None:
        _beep_pwm.deinit()
        _beep_pwm = None
        Pin(config.PIN_BUZZER, Pin.OUT, value=0)
    led_vermelho.value(0)
    led_verde.value(0)


def _alerta(led, freq, duracao_ms):
    """Acende o LED dado e toca o buzzer por duracao_ms milissegundos."""
    global _beep_pwm, _beep_inicio_ms, _beep_dur_ms
    alerta_parar()
    led.value(1)
    _beep_pwm = PWM(Pin(config.PIN_BUZZER), freq=freq)
    try:
        _beep_pwm.duty_u16(32768)    # 50% (versões novas do MicroPython)
    except AttributeError:
        _beep_pwm.duty(512)          # 50% (versões antigas, escala 0-1023)
    _beep_inicio_ms = time.ticks_ms()
    _beep_dur_ms = duracao_ms


def alerta_erro(freq=config.FREQ_BUZZER_HZ, duracao_ms=config.DURACAO_BEEP_MS):
    """Erro: LED vermelho e apito grave e longo."""
    _alerta(led_vermelho, freq, duracao_ms)


def alerta_acerto(freq=config.FREQ_ACERTO_HZ, duracao_ms=config.DURACAO_ACERTO_MS):
    """Acerto: LED verde e apito agudo e curto."""
    _alerta(led_verde, freq, duracao_ms)


def alerta_atualizar():
    """Desliga o alerta quando a duração do apito terminar."""
    if _beep_pwm is not None and time.ticks_diff(time.ticks_ms(), _beep_inicio_ms) >= _beep_dur_ms:
        alerta_parar()


# ---------------------------------------------------------------------------
# BOTÕES
# ---------------------------------------------------------------------------
def botao_pressionado():
    """Retorna a posição ('cima', 'direita', ...) do botão pressionado ou None."""
    for pos in config.POSICOES:
        if botoes[pos].value() == 0:
            time.sleep_ms(20)            # confirmação simples contra ruído
            if botoes[pos].value() == 0:
                return pos
    return None


def todos_soltos():
    return all(b.value() == 1 for b in botoes.values())


def esperar_soltar():
    """Espera todos os botões serem soltos."""
    while not todos_soltos():
        time.sleep_ms(10)


def aguardar_botao(pos=None):
    """Espera soltar tudo, espera um novo toque e espera soltar de novo.
    Com pos ("baixo", por exemplo), só vale o toque nesse botão."""
    esperar_soltar()
    while True:
        tocado = botao_pressionado()
        if tocado is not None and (pos is None or tocado == pos):
            break
        time.sleep_ms(10)
    esperar_soltar()
