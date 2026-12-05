# EKF-HIL Sat + Digital Twin

## ADCS de CubeSat 1U com EKF embarcado e Gêmeo Digital, sem Gaiola de Helmholtz

O projeto investiga a determinação e o controle de atitude do **PionSat**, um CubeSat 1U
com ESP32 e IMU de 9 eixos, ensaiado em um **mancal a ar de 1 grau de liberdade**. Um
Filtro de Kalman Estendido (EKF) roda no ESP32 e um **Gêmeo Digital em 4 camadas** roda em
paralelo no PC. O campo geomagnético B vem do **IGRF-14**, o que elimina a Gaiola de
Helmholtz e permite estimar o dipolo magnético residual do satélite.

## Navegue pela documentação

- [Arquitetura](arquitetura.md): estrutura do repositório e responsabilidades dos módulos.
- [Configuração do ambiente](setup.md): ferramentas e passos para iniciar o desenvolvimento.
- [Roadmap](roadmap.md): fases, mudanças de escopo e estado atual.
- [Equipe](equipe.md): papéis e divisão entre os artigos.
- [Ground Station](ground_station_guide.md) e [ICD de telemetria](telemetry_icd.md).
- [Referências](referencias.md): bibliografia e fontes técnicas.

## Frentes do projeto (uma por artigo)

| Frente | Objetivo | Depende da roda? |
|---|---|:---:|
| Artigo 1 — Dipolo residual e EKF sem roda | Estimar o dipolo residual com IGRF-14 e validar o EKF embarcado e o gêmeo no mancal | Não |
| Artigo 2 — Roda de reação e controle | Caracterizar a roda fabricada pela equipe e validar o controle PD/PID em malha fechada | Sim |

!!! info "Projeto em desenvolvimento"
    A documentação evolui junto com a implementação e as campanhas de bancada.
