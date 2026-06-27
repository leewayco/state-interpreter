# Machine World — KORVEX HR-7

Simulador da máquina fictícia KORVEX HR-7 conforme [RFC-002](../rfcs/rfc-002.md). A telemetria **emerge** do estado interno; sensores apenas observam.

## Instrumentação v1

| Canal | Unidade | Notas |
|---|---|---|
| N | rpm | Velocidade do eixo |
| I | A | Corrente do motor |
| P_s, P_d, P_is | kPa abs | Pressões sucção, descarga, inter-estágio |
| T_s, T_d | °C | Temperaturas processo |
| V_x, V_y | mm/s RMS | Vibração radial (sem espectro na telemetria LLM) |
| Z | µm | Posição axial |
| P_oil, T_oil, T_brg | bar, °C | Lubrificação (`T_brg` = max dos dois mancais) |
| Q_c, T_c | L/min, °C | Refrigeração |
| IGV_cmd, IGV_act | % | Comando vs posição real |
| RV | % | Válvula anti-surge |
| P_seal | kPa | Diferencial gás de selagem |

`ground_truth` (avaliação) inclui estado físico oculto, breakdown espectral de vibração, temperaturas por mancal, `speed_cmd`, etc.

## Resoluções manual ↔ simulador

1. **T_brg dual interno**, telemetria = max(DE, NDE)
2. **Vibração espectral** só em `ground_truth`
3. **Reservatório de óleo** modelado, omitido da telemetria v1
4. **T_c retorno** em `ground_truth` apenas
5. **Recycle** como flag `recycle_active`, não modo exclusivo
6. **Demanda do loop** via cenário, não sensor

## Como executar

### Pré-requisitos

- Python 3.10+
- Dependências: `numpy`, `pyyaml` (e `pytest` para testes)

### Instalação

A partir da raiz do repositório:

```bash
cd state-interpreter/machine_world
python3 -m pip install -r requirements.txt
```

Opcional — instala o comando `simulate-hr7` no PATH:

```bash
python3 -m pip install -e .
```

Se a instalação editável falhar, use `PYTHONPATH=src` nos comandos abaixo (funciona igual).

### Rodar uma simulação

Forma recomendada (sem instalar o pacote):

```bash
cd state-interpreter/machine_world
PYTHONPATH=src python3 -m machine_world.cli.simulate --seed 42 --scenario nominal --hours 2
```

Com o pacote instalado:

```bash
simulate-hr7 --seed 42 --scenario nominal --hours 2
```

A saída padrão é JSON no stdout. Para gravar em arquivo:

```bash
PYTHONPATH=src python3 -m machine_world.cli.simulate \
  --seed 42 \
  --scenario nominal \
  --hours 2 \
  --output telemetria.json
```

Para incluir o estado oculto (somente avaliação — **não** enviar ao LLM):

```bash
PYTHONPATH=src python3 -m machine_world.cli.simulate \
  --seed 42 \
  --scenario case_b_fouling \
  --hours 504 \
  --include-ground-truth \
  --output dataset.json
```

### Parâmetros da CLI

| Parâmetro | Padrão | Descrição |
|---|---|---|
| `--seed` | `42` | Semente para ruído dos sensores (mesma seed → mesma telemetria) |
| `--scenario` | `nominal` | Perfil de operação (ver abaixo) |
| `--hours` | duração do cenário | **Horas simuladas** de operação da máquina (não tempo real de espera) |
| `--interval` | `60` | Amostrar a cada N ticks (tick = 1 s simulado; 60 ≈ 1 amostra/min simulado) |
| `--output` | stdout | Caminho do arquivo JSON de saída |
| `--include-ground-truth` | off | Inclui variáveis ocultas para o framework de avaliação |
| `--fault-rate` | `0.12` | **(random)** Probabilidade por hora simulada de evento de falha (0–1) |
| `--demand-volatility` | `0.10` | **(random)** Intensidade do random walk da demanda do loop |
| `--sensor-fault-rate` | `0.08` | **(random)** Probabilidade por canal de falha independente de sensor |
| `--maintenance-rate` | `0.02` | **(random)** Probabilidade por hora simulada de evento de manutenção |
| `--no-random-initial` | off | **(random)** Inicia saudável (Case A) em vez de desgaste aleatório |

### Cenários disponíveis

| Cenário | Descrição | Duração padrão |
|---|---|---|
| `nominal` | Operação nominal estável (Case A) | 2 h simuladas |
| `case_b_fouling` | Deriva lenta por fouling (Case B) | 504 h simuladas (~3 semanas) |
| `case_d_turndown` | Baixa demanda com recycle (Case D) | 4 h simuladas |
| `seal_cascade` | Enfraquecimento de selo → cascata no óleo (Case H) | 168 h simuladas |
| `random` | Operação estocástica: carga variável, falhas e sensores aleatórios | 24 h simuladas |

Exemplos:

```bash
# 2 horas simuladas de operação normal
PYTHONPATH=src python3 -m machine_world.cli.simulate --scenario nominal --hours 2

# 3 semanas simuladas de fouling (executa em segundos/minutos no CPU)
PYTHONPATH=src python3 -m machine_world.cli.simulate --scenario case_b_fouling

# Turndown com queda de demanda após 30 min simulados
PYTHONPATH=src python3 -m machine_world.cli.simulate --scenario case_d_turndown --hours 4

# 48 h simuladas com falhas e carga aleatórias (reprodutível com --seed)
PYTHONPATH=src python3 -m machine_world.cli.simulate \
  --scenario random \
  --hours 48 \
  --seed 42 \
  --fault-rate 0.15 \
  --demand-volatility 0.12 \
  --include-ground-truth \
  --output random_run.json
```

### Cenário `random`

Operação estocástica **reprodutível** (mesma `--seed` → mesma sequência). A máquina não “decide” por IA — entram sorteios sobre:

- **Demanda do loop** — random walk a cada ~10 min simulados → modos `Nominal`, `HighLoad`, `Economy`, recycle
- **Falhas mecânicas/processos** — selo, cooling, IGV, mancal, fouling, desalinhamento (`--fault-rate` por hora simulada)
- **Manutenção ocasional** — reset parcial de degradação (`--maintenance-rate`)
- **Estado inicial** — desgaste leve aleatório (desligue com `--no-random-initial`)
- **Falhas de sensor** — stuck, drift, spike, dead em canais isolados (`--sensor-fault-rate`)

A saída JSON inclui `scenario_metadata` com resumo dos eventos sorteados (útil para avaliação, não para o LLM).

### Tempo simulado vs tempo real

`--hours` define **quanto tempo a máquina fictícia opera** dentro do modelo (degradação, térmica, controlador). Não é tempo de espera no relógio: o simulador avança ticks o mais rápido que o CPU permitir. Por exemplo, 504 h simuladas de fouling podem concluir em cerca de um minuto de execução real.

### Testes

```bash
cd state-interpreter/machine_world
PYTHONPATH=src python3 -m pytest
```

Ou, com dependências de dev instaladas:

```bash
pytest
```

## Resumo operacional (Window Summarizer)

Camada 6 da [RFC-002](../rfcs/rfc-002.md): transforma telemetria bruta em **janelas interpretáveis** para o LLM. Independente do simulador; **nunca inclui `ground_truth`**.

### Uso

Pipeline completo:

```bash
# 1. Gerar telemetria
PYTHONPATH=src python3 -m machine_world.cli.simulate \
  --scenario nominal --hours 2 --interval 60 \
  --output telemetria.json

# 2. Consolidar em janelas de 15 min simulados
PYTHONPATH=src python3 -m window_summarizer.cli.summarize \
  --input telemetria.json \
  --window-minutes 15 \
  --output resumo.json
```

Ou via pipe:

```bash
PYTHONPATH=src python3 -m machine_world.cli.simulate --scenario nominal --hours 1 --interval 30 \
  | PYTHONPATH=src python3 -m window_summarizer.cli.summarize --window-minutes 15
```

### Parâmetros do summarizer

| Parâmetro | Padrão | Descrição |
|---|---|---|
| `--input` / `-i` | stdin | JSON do `simulate` (lista ou `{"samples": [...]}`) |
| `--output` / `-o` | stdout | Arquivo JSON com resumos |
| `--window-minutes` | `15` | Tamanho da janela em **minutos simulados** |
| `--baseline-hours` | `6 24` | Horizontes de baseline em horas simuladas |

### Estrutura do output (investigation-oriented)

O summarizer separa **fatos** de **features derivadas** — sem diagnósticos nem ground truth:

```yaml
run_metadata:          # duração, seed, timestamps
channel_metadata:      # papel, unidade, inércia, canais relacionados (1× por arquivo)
run_summary:           # evidências do run completo
summaries_1h:          # resumos agregados por hora simulada
summaries_6h:          # resumos agregados por 6 h simuladas
windows:
  - operational_context:
    facts:
      channels:        # mean, min, max, std, first, last, delta, unit
    derived_features:
      channels:        # trend, rate_of_change, volatility, persistence, baseline_comparison
      events:          # igv_divergence, recycle (persistentes, não repetidos)
      coordination_notes:  # padrões multi-canal — evidência, não diagnóstico
```

Atuadores percentuais (`RV`, `IGV_cmd`, `IGV_act`) são limitados a **0–100 %** na saída LLM.

### Conteúdo de cada janela

- **facts.channels** — estatísticas numéricas defensáveis a partir da telemetria
- **derived_features.channels** — tendência, volatilidade, persistência, monotonicidade, comparação com baseline (6 h, 24 h, same_mode)
- **derived_features.events** — eventos persistentes (ex.: divergência IGV com duração e gap médio)
- **derived_features.coordination_notes** — relações físicas entre canais (carga+térmica, esforço do controlador, canal isolado)
- **run_summary / summaries_1h / summaries_6h** — tendências multi-escala do intervalo

### Uso como biblioteca

```python
from window_summarizer.loader import load_samples
from window_summarizer import summarize_samples

samples = load_samples("telemetria.json")
summary = summarize_samples(samples, window_minutes=15)
print(summary.to_dict())
```

## Arquitetura

```
definitions/korvex_hr7.yaml   → Layer 1
state.py                      → Layer 2 (oculto)
physics/                      → Layer 3
sensors/                      → Layer 4
telemetry.py                  → Layer 5
window_summarizer/              → Layer 6 (resumo operacional → LLM)
```
