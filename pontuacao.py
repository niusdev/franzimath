# pontuacao.py - Registro de desempenho, pontuação e classificação qualitativa
#
# Não conhece display nem botões: só números. Também pode ser testado no
# computador.

import config


def calcular_pontuacao(acertos, nivel):
    """Pontuação final, baseada nos acertos (RF09). Cada nível vale um tanto
    por acerto (config.NIVEIS[nivel]["pontos"]). Os erros já custam tempo
    (-5 s) e aparecem no relatório, mas não tiram pontos."""
    return acertos * config.NIVEIS[nivel]["pontos"]


def calcular_aproveitamento(acertos, erros):
    """Percentual de acertos entre as tentativas, arredondado para baixo.
    Sem nenhuma tentativa, vale 0."""
    tentativas = acertos + erros
    if tentativas == 0:
        return 0
    return acertos * 100 // tentativas


def classificar(acertos, erros, nivel):
    """Classificação qualitativa (RF11): "Precisa melhorar", "Regular", "Bom"
    ou "Muito bom". Para chegar a uma faixa é preciso ter, ao mesmo tempo, o
    mínimo de acertos (rapidez) e o mínimo de aproveitamento (precisão) do
    nível. Assim, chutar botões rápido não dá nota alta."""
    aproveitamento = calcular_aproveitamento(acertos, erros)
    limiares = config.NIVEIS[nivel]["limiares"]
    for i in range(len(limiares) - 1, -1, -1):          # da melhor faixa para a pior
        min_acertos, min_aproveitamento = limiares[i]
        if acertos >= min_acertos and aproveitamento >= min_aproveitamento:
            return config.CLASSES[i + 1]
    return config.CLASSES[0]


class Placar:
    """Contadores de uma partida: acertos e erros acumulados."""

    def __init__(self, op, nivel):
        self.op = op
        self.nivel = nivel
        self.acertos = 0
        self.erros = 0

    def registrar_acerto(self):
        self.acertos += 1

    def registrar_erro(self):
        self.erros += 1

    def aproveitamento(self):
        return calcular_aproveitamento(self.acertos, self.erros)

    def pontuacao(self):
        return calcular_pontuacao(self.acertos, self.nivel)

    def classificacao(self):
        return classificar(self.acertos, self.erros, self.nivel)


def resumo_serial(placar):
    """Linha de registro da partida para o console (operação, nível, acertos,
    erros e pontuação, como pede a Seção 5.6 do documento de requisitos)."""
    return "RESUMO | operacao=%s | nivel=%s | acertos=%d | erros=%d | aproveitamento=%d%% | pontos=%d | classificacao=%s" % (
        config.NOMES_OPERACAO[placar.op],
        config.NIVEIS[placar.nivel]["nome"],
        placar.acertos,
        placar.erros,
        placar.aproveitamento(),
        placar.pontuacao(),
        placar.classificacao(),
    )
