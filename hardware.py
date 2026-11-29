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

# KEY5=IO3 diminui o volume; KEY6=IO2 aumenta.
botao_volume_menos = Pin(3, Pin.IN, Pin.PULL_UP)
botao_volume_mais = Pin(2, Pin.IN, Pin.PULL_UP)

led_vermelho = Pin(config.PIN_LED_VERMELHO, Pin.OUT, value=0)
led_verde = Pin(config.PIN_LED_VERDE, Pin.OUT, value=0)
pino_buzzer = Pin(config.PIN_BUZZER, Pin.OUT, value=0)


# ---------------------------------------------------------------------------
# ALERTAS DE ERRO E DE ACERTO (buzzer + LED), sem travar o cronômetro
# ---------------------------------------------------------------------------
# O apito não usa sleep: ele liga aqui e é desligado por alerta_atualizar(),
# chamada a cada volta do laço da partida. Assim o tempo e os botões continuam
# sendo lidos enquanto o buzzer toca.
_beep_inicio_ms = 0
_beep_dur_ms = 0
_beep_ativo = False
_beep_pwm = PWM(Pin(config.PIN_BUZZER), freq=1000)
try:
    _beep_pwm.duty_u16(0)
except AttributeError:
    _beep_pwm.duty(0)

VOLUME_MAX = 32768
VOLUME_PASSO = 3277
_volume = 16384
_volume_menos_anterior = 1
_volume_mais_anterior = 1
_audio_ativo = False

def _aplicar_volume():
    if _beep_ativo or _audio_ativo:
        try:
            _beep_pwm.duty_u16(_volume)
        except AttributeError:
            _beep_pwm.duty(_volume * 1023 // 65535)

def volume_atualizar():
    """KEY5 diminui e KEY6 aumenta, um passo por pressão."""
    global _volume, _volume_menos_anterior, _volume_mais_anterior
    menos = botao_volume_menos.value()
    mais = botao_volume_mais.value()
    if menos == 0 and _volume_menos_anterior == 1 and mais == 1:
        _volume = max(0, _volume - VOLUME_PASSO)
        _aplicar_volume()
    elif mais == 0 and _volume_mais_anterior == 1 and menos == 1:
        _volume = min(VOLUME_MAX, _volume + VOLUME_PASSO)
        _aplicar_volume()
    _volume_menos_anterior = menos
    _volume_mais_anterior = mais

def alerta_parar():
    """Silencia buzzer e desliga LEDs sem destruir o PWM."""
    global _beep_ativo, _audio_ativo
    try:
        _beep_pwm.duty_u16(0)
    except AttributeError:
        _beep_pwm.duty(0)
    _beep_ativo = False
    _audio_ativo = False
    led_vermelho.value(0)
    led_verde.value(0)


def _alerta(led, freq, duracao_ms):
    """Acende o LED e toca o buzzer pelo tempo indicado."""
    global _beep_inicio_ms, _beep_dur_ms, _beep_ativo
    alerta_parar()
    led.value(1)
    _beep_pwm.freq(freq)
    try:
        _beep_pwm.duty_u16(_volume)
    except AttributeError:
        _beep_pwm.duty(_volume * 1023 // 65535)
    _beep_inicio_ms = time.ticks_ms()
    _beep_dur_ms = duracao_ms
    _beep_ativo = True


def alerta_erro(freq=config.FREQ_BUZZER_HZ, duracao_ms=config.DURACAO_BEEP_MS):
    """Erro: LED vermelho e apito grave e longo."""
    _alerta(led_vermelho, freq, duracao_ms)


def alerta_acerto(freq=config.FREQ_ACERTO_HZ, duracao_ms=config.DURACAO_ACERTO_MS):
    """Acerto: LED verde e apito agudo e curto."""
    _alerta(led_verde, freq, duracao_ms)


def alerta_atualizar():
    """Atualiza volume e desliga o alerta ao fim da duração."""
    volume_atualizar()
    if _beep_ativo and time.ticks_diff(time.ticks_ms(), _beep_inicio_ms) >= _beep_dur_ms:
        alerta_parar()


# ---------------------------------------------------------------------------
# AUDIO: trilha musical fora da partida (compartilha o buzzer dos alertas)
# ---------------------------------------------------------------------------
def musica_tocar(freq):
    """Toca uma nota usando PWM persistente e volume mestre."""
    global _audio_ativo
    if freq <= 0 or _volume <= 0:
        _audio_ativo = False
        try:
            _beep_pwm.duty_u16(0)
        except AttributeError:
            _beep_pwm.duty(0)
        return
    _audio_ativo = True
    _beep_pwm.freq(freq)
    try:
        _beep_pwm.duty_u16(_volume)
    except AttributeError:
        _beep_pwm.duty(_volume * 1023 // 65535)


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


# ---------------------------------------------------------------------------
# CONTROLES DE INÍCIO: qualquer botão, incluindo os de volume
# ---------------------------------------------------------------------------
def botao_inicio_pressionado():
    """Qualquer botão inicia a tela inicial; KEY5/KEY6 também ajustam volume."""
    if botao_volume_menos.value() == 0 or botao_volume_mais.value() == 0:
        return "volume"
    return botao_pressionado()


def esperar_inicio_soltar():
    """Aguarda os quatro controles direcionais e KEY5/KEY6 serem liberados."""
    while (not todos_soltos() or botao_volume_menos.value() == 0
           or botao_volume_mais.value() == 0):
        time.sleep_ms(5)
    esperar_soltar()
