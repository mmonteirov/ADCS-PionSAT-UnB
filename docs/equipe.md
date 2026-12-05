# Equipe e Responsabilidades

Matriz de responsabilidades conforme a Proposta v2 (§5), com a divisão entre os dois artigos.

| Papel | Formação | Responsabilidades | Artigo 1 (sem roda) | Artigo 2 (com roda) |
|---|---|---|---|---|
| **A1 — GNC & Controle** | Eng. Aeroespacial | Sintonia do EKF (Q/R), lei PD/PID, caracterização do motor; lidera o manuscrito | Q/R e redação | Requisitos da roda, controle e redação |
| **A2 — Dinâmica & HIL** (Mateus Verly) | Eng. Aeroespacial | Camada 0 (propagador RK4 + J2, IGRF-14), inércia e CAD, mancal a ar, balanceamento, campanhas de bancada, estimação de m; gerência do projeto | Estimação de m, bancada, campo local | Integração da roda, rebalanceamento, dipolo com roda |
| **S1 — Firmware / EKF** | Eng. Software | Firmware ESP32 (FreeRTOS), IMU via I2C, EKF em C, watchdog, driver da roda | EKF embarcado e logs | Interface e firmware do atuador |
| **S2 — Gêmeo Digital & Systems Eng.** | Eng. Software | Gêmeo Digital (Camadas 1–3), telemetria UDP/serial, Ground Station, CI, critérios de aceitação | Gêmeo e divergência | Modelo da roda na Camada 1 |

A associação dos demais integrantes listados no README aos papéis A1, S1 e S2 ainda não está registrada nas fontes do projeto.
