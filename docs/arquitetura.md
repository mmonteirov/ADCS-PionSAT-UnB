# Arquitetura e Estrutura do Repositório

> Organização do código e responsabilidade de cada módulo (atualizado em 05/12/2026).
> O repositório separa a **plataforma comum** (`src/`, `sim/`, `hardware/`, `tests/`) das
> **duas frentes de artigo** (`artigos/`).

```text
ADCS-PionSAT-UnB/
│
├── artigos/                         # Uma pasta por artigo (o que é próprio de cada manuscrito)
│   ├── artigo1-dipolo-sem-roda/     # Dipolo residual + EKF embarcado vs. espelho, sem roda
│   │   ├── analise/  dados/  figuras/  manuscrito/
│   └── artigo2-roda-reacao/         # Roda fabricada pela equipe + controle em malha fechada
│       ├── roda/  controle/  dados/  figuras/  manuscrito/
│
├── sim/
│   └── propagator/                  # Pacote de dinâmica A2 (Camada 0 e base da Camada 1)
│       ├── params.py                # Fonte única de massas, CAD, laboratório e constantes
│       ├── inertia.py               # Massa/inércia medida vs. CAD (relatório de desprezibilidade)
│       ├── propagator.py            # Propagador orbital RK4 + J2
│       ├── igrf_model.py            # Campo geomagnético IGRF-14 (modo laboratório e orbital)
│       ├── igrf14coeffs.txt         # Coeficientes de Gauss oficiais do IGRF-14
│       ├── validar_igrf14.py        # Validação do arquivo de coeficientes
│       ├── euler_dynamics.py        # Equações de Euler 1 eixo (RK4)
│       ├── perturbations.py         # Torques de perturbação (m × B, gradiente de gravidade)
│       └── relatorios/              # Relatório de inércia e checklist de dados pendentes
│
├── src/
│   ├── firmware/pion_sat_s1/        # Firmware ESP-IDF (C): IMU, EKF, atuador, telemetria
│   ├── twin/                        # Gêmeo Digital DTiL, Camadas 0–3
│   └── ground_station/              # Estação de solo PyQt6: telemetria, UI e visualizador 3D
│
├── hardware/cad/                    # Modelos STEP do satélite com e sem chassi
├── docs/                            # Documentação (MkDocs)
├── tests/                           # Testes automatizados (pytest)
└── scripts/                         # Simuladores de transmissor ESP32 (serial e UDP)
```

## Módulos principais

| Módulo | Descrição | Responsável | Artigo |
|---|---|---|---|
| `sim/propagator` | Propagador RK4 + J2, IGRF-14, inércia, Euler 1 eixo e perturbações | A2 | 1 e 2 |
| `src/twin` | Gêmeo Digital em 4 camadas e métrica de divergência | S2 | 1 (descrito); 2 (modelo da roda) |
| `src/ground_station` | Telemetria serial/UDP, logging CSV, UI e visualização 3D | S2 | 1 e 2 |
| `src/firmware/pion_sat_s1` | Firmware ESP32: tasks FreeRTOS, EKF de 7 estados, telemetria binária, atuador | S1 | 1 (EKF); 2 (atuador) |
| `hardware/cad` | CAD do satélite | A2 | 1 e 2 |
| `artigos/artigo1-dipolo-sem-roda` | Análises, dados e manuscrito do Artigo 1 | A2 (bancada), A1 (manuscrito) | 1 |
| `artigos/artigo2-roda-reacao` | Roda, controle, dados e manuscrito do Artigo 2 | A1 (controle), equipe | 2 |
| `tests` | Testes de telemetria, camadas do gêmeo e integração ponta a ponta | S2 | 1 e 2 |

## Itens removidos nesta reorganização

- `sim/helmholtz/`: a Gaiola de Helmholtz saiu do escopo; o IGRF-14 fornece o campo B [Proposta v2, §1].
- `hardware/magnetorquer_x|y|z/`: o atuador do projeto é a roda de reação de 1 eixo, sem PCBs customizadas [Proposta v2, §4].
- `src/firmware/ekf|control|drivers/`: pastas vazias; o firmware real está em `src/firmware/pion_sat_s1/`.
