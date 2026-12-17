# 🧮 FranziMath

**Um jogo educativo embarcado para revisão e prática de cálculo mental na placa Franzininho WiFi LAB01.**

Desenvolvido no **Instituto Federal de Educação, Ciência e Tecnologia do Ceará (IFCE) – Campus Tianguá**, o **FranziMath** é um quiz cronometrado de matemática voltado a estudantes do Ensino Médio. O projeto busca combater a defasagem nas quatro operações aritméticas básicas sem depender de celulares pessoais, computadores ou conexão com a Internet em sala de aula.

---

## 🎯 Objetivos e Fundamentação Pedagógica

* **Contexto Escolar:** Atende à necessidade de recursos didáticos autônomos e institucionais frente às restrições de uso de smartphones nas escolas (Lei nº 15.100/2025) e à ausência de laboratórios de informática universais.
* **Alinhamento à BNCC:** Foca no reforço e na automatização do cálculo mental correspondentes às habilidades **EF04MA03** (adição e subtração), **EF04MA04** e **EF05MA08** (multiplicação e divisão).
* **Mecânica Lúdica (Design Centrado no Usuário):** Ciclos rápidos de **60 segundos**, progressão gradual em **3 níveis de dificuldade**, alternativas numericamente próximas (para evitar chutes por estimativa grosseira) e pensadas para análise de erro e **feedback imediato** (visual e sonoro).

---

## ⚙️ Funcionalidades e Regras do Jogo

1. **Seleção Personalizada:** Antes da partida, o jogador escolhe uma das **4 operações** ($+$, $-$, $\times$, $\div$) e um dos **3 níveis de dificuldade** (*Fácil*, *Médio* e *Difícil*).
2. **Desafio Cronometrado (1 Minuto):** O jogador deve resolver o maior número possível de questões dentro de 60 segundos.
3. **Sistema de Tentativas e Penalidades:**
   * Cada questão apresenta **4 alternativas distintas e próximas**, mapeadas diretamente nos 4 botões físicos da placa.
   * **Acerto:** Sinalização positiva (LED RGB + efeito sonoro), incremento de pontuação e avanço imediato para a próxima questão.
   * **Erro:** Sinalização sonora (no buzzer) e no LED RGB, **subtração de 5 segundos** no cronômetro e **bloqueio da alternativa incorreta**, permitindo novas tentativas na mesma questão até acertar ou o tempo acabar.
4. **Resumo e Classificação Qualitativa:** Ao zerar o cronômetro, o sistema exibe o total de acertos, erros, pontuação final e uma classificação motivacional (*"Precisa melhorar"*, *"Regular"*, *"Bom"* ou *"Muito bom"*), permitindo iniciar uma nova partida sem reiniciar a placa.

---

## 🛠️ Hardware Necessário

O software foi projetado para rodar nativamente na placa **Franzininho WiFi LAB01** (MicroPython / CircuitPython), utilizando seus periféricos integrados:

| Componente | Função no FranziMath |
| :--- | :--- |
| **4 Botões Físicos** | Navegação nos menus e seleção das alternativas (A, B, C e D). |
| **Display (OLED / LCD)** | Exibição de menus, telas gráficas, operação atual, alternativas, cronômetro e placar. |
| **LED RGB** | Feedback visual imediato de acerto, erro e status de fim de partida. |
| **Buzzer** | Feedback sonoro de interação, alertas de erro, efeitos de vitória/derrota e trilha sonora. |

---

## 📂 Arquitetura e Estrutura dos Arquivos

O código foi estruturado de forma **modular** (atendendo ao requisito não funcional `RNF07`), permitindo calibrar tempos, penalidades, faixas numéricas e limiares de pontuação sem alterar a lógica central do jogo:

```text
franzimath/
├── main.py            # Ponto de entrada e máquina de estados principal (loop do jogo)
├── config.py          # Parâmetros globais (tempo, penalidades, pinos, faixas e limiares)
├── hardware.py        # Camada de abstração de hardware (botões com debounce, LED RGB, display)
├── gerador.py         # Motor matemático (gera operações, respostas exatas e distratores próximos)
├── partida.py         # Lógica da rodada (cronômetro, controle de tentativas, bloqueio e placar)
├── pontuacao.py       # Cálculo de pontos e classificação qualitativa do desempenho
├── menus.py           # Lógica de navegação e seleção de operação e dificuldade
├── telas.py           # Renderização de interfaces textuais e HUD (cronômetro, questões, resumo)
├── menu_imagens.py    # Bitmaps, ícones e elementos gráficos exibidos no display
└── musica.py          # Composição de melodias, efeitos sonoros e controle do buzzer
```

---

## 🔗 Diagrama de Dependências dos Módulos

O diagrama abaixo ilustra o fluxo de importação e acoplamento entre os módulos do sistema, evidenciando a separação entre **configuração**, **camada de hardware**, **regras de negócio** e **interface visual/sonora**:

```mermaid
graph TD
    %% Estilo dos nós
    classDef entry fill:#1e3a8a,stroke:#3b82f6,stroke-width:2px,color:#ffffff;
    classDef core fill:#065f46,stroke:#10b981,stroke-width:2px,color:#ffffff;
    classDef ui fill:#5b21b6,stroke:#8b5cf6,stroke-width:2px,color:#ffffff;
    classDef hw fill:#9a3412,stroke:#f97316,stroke-width:2px,color:#ffffff;
    classDef cfg fill:#374151,stroke:#9ca3af,stroke-width:2px,color:#ffffff;

    MAIN["main.py<br/>(Orquestrador Principal)"]:::entry

    subgraph Camada_Apresentacao ["Interface Visual & Sonora"]
        MENUS["menus.py<br/>(Navegação)"]:::ui
        TELAS["telas.py<br/>(Renderização HUD)"]:::ui
        IMG["menu_imagens.py<br/>(Ícones & Bitmaps)"]:::ui
        MUS["musica.py<br/>(Efeitos & Trilha)"]:::ui
    end

    subgraph Camada_Logica ["Regras de Negócio & Motor"]
        PART["partida.py<br/>(Ciclo de 60s)"]:::core
        GER["gerador.py<br/>(Questões & Distratores)"]:::core
        PONT["pontuacao.py<br/>(Score & Classificação)"]:::core
    end

    subgraph Camada_Base ["Infraestrutura & Parâmetros"]
        HW["hardware.py<br/>(Botões, Display, LED)"]:::hw
        CFG["config.py<br/>(Constantes & Calibração)"]:::cfg
    end

    %% Dependências do main.py
    MAIN --> CFG
    MAIN --> HW
    MAIN --> MENUS
    MAIN --> PART
    MAIN --> TELAS
    MAIN --> MUS

    %% Dependências da Camada de Apresentação
    MENUS --> HW
    MENUS --> TELAS
    TELAS --> HW
    TELAS --> IMG
    TELAS --> CFG
    MUS --> HW
    MUS --> CFG

    %% Dependências da Camada de Lógica
    PART --> CFG
    PART --> HW
    PART --> GER
    PART --> PONT
    PART --> TELAS
    PART --> MUS
    GER --> CFG
    PONT --> CFG

    %% Dependências da Camada Base
    HW --> CFG
```

### Fluxo de Execução (Resumo Arquitetural)
1. **`main.py`** inicializa os periféricos via **`hardware.py`** (carregando pinagens e tempos de *debounce* de **`config.py`**) e aciona a tela inicial em **`telas.py`**.
2. **`menus.py`** gerencia a leitura dos botões para definir a operação e o nível desejados.
3. **`partida.py`** assume o controle durante os 60 segundos: solicita novas questões ao **`gerador.py`**, atualiza a interface em **`telas.py`** (que consome sprites de **`menu_imagens.py`**) e dispara feedbacks sonoros/visuais via **`musica.py`** e **`hardware.py`**.
4. Ao encerrar o tempo, **`pontuacao.py`** consolida a nota qualitativa e **`telas.py`** exibe o relatório final.

---

## 🚀 Como Executar na Placa

1. Certifique-se de que o firmware **MicroPython** (ou **CircuitPython**, conforme a versão dos drivers utilizada) esteja instalado na sua **Franzininho WiFi LAB01**.
2. Conecte a placa ao computador via cabo USB.
3. Transfira todos os arquivos `.py` da pasta `franzimath/` para o diretório raiz da placa (utilizando ferramentas como **Thonny IDE**, `ampy` ou `mpremote`).
4. Reinicie a placa (ou execute `main.py` diretamente pela IDE) para iniciar o jogo.

---

## 📄 Licença e Autoria

* **Instituição:** Instituto Federal de Educação, Ciência e Tecnologia do Ceará (IFCE) – Campus Tianguá.
* **Autores**: Vinícius Damascena, Emmanuel Bezerra e Igor Ferreira.
* **Natureza:** Projeto técnico-acadêmico de código aberto voltado à replicabilidade em escolas públicas e ambientes educacionais.
