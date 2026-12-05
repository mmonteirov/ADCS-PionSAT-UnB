<div align="center">

<h1>EKF-HIL Sat + Digital Twin</h1>

<h3>Validação de ADCS de CubeSat 1U com EKF Embarcado e Gêmeo Digital em Mancal a Ar — sem Gaiola de Helmholtz</h3>

[![Status](https://img.shields.io/badge/status-em%20desenvolvimento-blue?style=for-the-badge)](.)
[![Plataforma](https://img.shields.io/badge/plataforma-PION%20Sat%20%7C%20ESP32-blue?style=for-the-badge)](.)

</div>

---

## Contexto

A filosofia do New Space propõe que as limitações do hardware comercial de baixo custo (COTS) podem ser compensadas por software de alta complexidade. Este projeto adota essa premissa como hipótese central de pesquisa: **é possível determinar e controlar a atitude de um CubeSat 1U com precisão aceitável usando apenas o hardware embarcado de baixo custo, desde que os algoritmos e o modelo de ambiente sejam suficientemente robustos?**

A plataforma é o **PionSat** (CubeSat 1U com ESP32 e IMU de 9 eixos), ensaiado em um **mancal a ar de 1 grau de liberdade** do laboratório. Um **Filtro de Kalman Estendido (EKF)** roda no ESP32 e um **Gêmeo Digital em 4 camadas** (*Digital Twin-in-the-Loop*, DTiL) roda em paralelo no PC. A Camada 0 do gêmeo usa o **IGRF-14** para calcular o campo geomagnético B no laboratório e em qualquer órbita LEO, o que **elimina a Gaiola de Helmholtz** do escopo e permite estimar o dipolo magnético residual **m** do satélite pelo torque τ = m × B.

| Camada do Gêmeo Digital | Função | Código |
|---|---|---|
| 0 — Ambiente orbital | Propagador RK4 + J2 e IGRF-14 (modo laboratório e modo orbital) | [`sim/propagator`](sim/propagator), [`src/twin/layers/layer0_env.py`](src/twin/layers/layer0_env.py) |
| 1 — Dinâmica | Equações de Euler em 1 eixo com τ = m × B e perturbações | [`sim/propagator/euler_dynamics.py`](sim/propagator/euler_dynamics.py), [`src/twin/layers/layer1_dynamics.py`](src/twin/layers/layer1_dynamics.py) |
| 2 — EKF espelho | Réplica em Python (precisão dupla) do EKF embarcado | [`src/twin/layers/layer2_ekf_mirror.py`](src/twin/layers/layer2_ekf_mirror.py) |
| 3 — Divergência | RMSE gêmeo ↔ físico e Ground Station | [`src/twin/layers/layer3_divergence.py`](src/twin/layers/layer3_divergence.py), [`src/ground_station`](src/ground_station) |

O projeto foi dividido em **duas frentes, uma para cada artigo** (decisão de 09/11/2026, após a mudança de escopo que passou a exigir a fabricação da roda de reação pela equipe):

| Frente | Pergunta de pesquisa | Depende da roda? | Pasta |
|---|---|:---:|---|
| **Artigo 1 — Dipolo residual e EKF sem roda** | É possível estimar o dipolo residual e validar o EKF embarcado no mancal a ar, usando só o magnetômetro e a IMU do próprio satélite e o IGRF-14, sem gaiola de Helmholtz? | Não | [`artigos/artigo1-dipolo-sem-roda`](artigos/artigo1-dipolo-sem-roda) |
| **Artigo 2 — Roda de reação e controle em malha fechada** | A roda fabricada pela equipe, comandada pelo ESP32 com EKF embarcado, executa detumbling e pointing de 1 eixo no mancal, e o estado filtrado melhora o desempenho frente aos dados brutos da IMU? | Sim | [`artigos/artigo2-roda-reacao`](artigos/artigo2-roda-reacao) |

O código de `src/` e `sim/` é a **plataforma comum** aos dois artigos; cada pasta em `artigos/` guarda só o que é próprio daquele manuscrito (análises, dados de campanha, figuras e texto). O Artigo 1 descreve e valida o gêmeo digital; o Artigo 2 cita o Artigo 1 e acrescenta o modelo da roda na Camada 1.

> Os resultados serão documentados em dois artigos de Prova de Conceito (PoC); periódicos e prazos ainda estão em definição.

---

## Stack Tecnológica

<table>
  <tr>
    <td valign="top" width="50%">

**Embarcado**
- **C (ESP-IDF 5.2/5.3)** — Firmware do EKF, tasks e telemetria
- **FreeRTOS** — Tasks de sensores (100 Hz), EKF e controle (50 Hz) e telemetria (20 Hz)
- **ESP32** — Microcontrolador do PionSat
- **I2C** — IMU MPU-9250 com magnetômetro AK8963
- **PWM / UART / SPI** — Driver da roda de reação (Artigo 2; interface ainda a definir, atuador bloqueado por padrão)

  </td>
    <td valign="top" width="50%">

**Simulação, Gêmeo Digital e Telemetria**
- **Python (NumPy, SciPy)** — Dinâmica de Euler, propagador RK4 + J2, inércia e perturbações
- **IGRF-14 (pyIGRF)** — Campo geomagnético no laboratório e em órbita LEO
- **PyQt6, pyqtgraph, PyOpenGL** — Ground Station com visualização 3D e painel de divergência
- **Serial USB / UDP** — Telemetria binária de 76 bytes com CRC-16 (latência alvo < 15 ms)
- **Onshape (CAD)** — Modelos STEP do satélite com e sem chassi

  </td>
  </tr>
</table>

---

## Como Reproduzir

```bash
# Clonar o repositório
git clone https://github.com/mmonteirov/ADCS-PionSAT-UnB.git
cd ADCS-PionSAT-UnB
pip install -r requirements.txt

# Firmware S1 (requer ESP-IDF 5.2/5.3)
cd src/firmware/pion_sat_s1
idf.py set-target esp32
idf.py build
cd ../../..

# Ground Station + Gêmeo Digital (emulação, sem hardware)
python src/ground_station/main.py --mock --mock-freq 20

# Pacote de dinâmica A2 (auto-testes de cada módulo)
cd sim/propagator
python params.py          # dados de entrada (massas, CAD, laboratório)
python inertia.py         # relatório de massa/inércia medida vs. CAD
python euler_dynamics.py  # integrador de Euler 1 eixo
python validar_igrf14.py  # valida igrf14coeffs.txt contra implementação independente
cd ../..

# Testes automatizados
pytest
```

> Guia completo de configuração do ambiente em [docs/setup.md](docs/setup.md). O `igrf_model.py` exige copiar `sim/propagator/igrf14coeffs.txt` para a pasta `src/` do pacote `pyIGRF` (ver [sim/propagator/README.md](sim/propagator/README.md)).

---

## Documentação

| Documento | Conteúdo |
|---|---|
| [Arquitetura](docs/arquitetura.md) | Estrutura do repositório, plataforma comum e as duas frentes |
| [Setup](docs/setup.md) | Pré-requisitos e configuração completa do ambiente |
| [Artigo 1 — sem roda](artigos/artigo1-dipolo-sem-roda/README.md) | Objetivos, hipóteses, metodologia e estado da frente de dipolo residual e EKF |
| [Artigo 2 — com roda](artigos/artigo2-roda-reacao/README.md) | Objetivos, hipóteses, metodologia e estado da frente de roda de reação e controle |
| [Pacote de dinâmica A2](sim/propagator/README.md) | Parâmetros, inércia (CAD vs. balança), propagador, IGRF-14, Euler e perturbações |
| [Gêmeo Digital](src/twin/README.md) | Arquitetura das 4 camadas do DTiL |
| [Ground Station](docs/ground_station_guide.md) | Guia operacional da estação de solo |
| [ICD de telemetria](docs/telemetry_icd.md) | Formato do pacote binário e protocolo |
| [Firmware S1](src/firmware/pion_sat_s1/README.md) | ESP-IDF, FreeRTOS, MPU-9250/AK8963, EKF e telemetria binária |
| [Testes do firmware](src/firmware/pion_sat_s1/TESTES.md) | Evidências, compatibilidade com a Ground Station e limitações atuais |
| [Roadmap](docs/roadmap.md) | Cronograma, fases e estado atual do projeto |
| [Equipe](docs/equipe.md) | Frentes de trabalho e responsabilidades |
| [Referências](docs/referencias.md) | Bibliografia e fontes técnicas |

---

## Participantes

<div align="center">

<table align="center">
  <tr>
    <td align="center" width="170">
      <a href="https://github.com/mmonteirov">
        <img src="https://wsrv.nl/?url=github.com/mmonteirov.png&w=200&h=200&fit=cover&mask=circle" width="115" alt="Mateus Verly"/><br/>
        <sub><b>Mateus Verly</b></sub>
      </a>
    </td>
    <td align="center" width="170">
      <a href="https://github.com/ThalitaCAguiar">
        <img src="https://wsrv.nl/?url=github.com/ThalitaCAguiar.png&w=200&h=200&fit=cover&mask=circle" width="115" alt="Thalita Aguiar"/><br/>
        <sub><b>Thalita Aguiar</b></sub>
      </a>
    </td>
    <td align="center" width="170">
      <a href="https://github.com/pedrolrm">
        <img src="https://wsrv.nl/?url=github.com/pedrolrm.png&w=200&h=200&fit=cover&mask=circle" width="115" alt="Pedro Manera"/><br/>
        <sub><b>Pedro Manera</b></sub>
      </a>
    </td>
    <td align="center" width="170">
      <a href="https://github.com/diangellis">
        <img src="https://wsrv.nl/?url=github.com/diangellis.png&w=200&h=200&fit=cover&mask=circle" width="115" alt="Gabriel Di Angellis"/><br/>
        <sub><b>Gabriel Di Angellis</b></sub>
      </a>
    </td>
  </tr>
</table>

</div>

---

## Licença

Distribuído sob a licença **MIT**. Consulte [LICENSE](LICENSE) para mais detalhes.
