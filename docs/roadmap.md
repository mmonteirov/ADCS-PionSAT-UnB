# Roadmap e Cronograma

> Planejamento oficial: 28 semanas (03/08/2026 – 12/02/2027), em cinco fases [Proposta v2, §6].
> O plano foi alterado por duas mudanças de escopo registradas abaixo.

| Fase | Semanas | Etapa | Marco crítico [Proposta v2, §6] |
|:----:|:-------:|-------|-------|
| **1** | 1 – 5 | Fundações | Modelo 1 eixo validado em simulação; Camada 0 com erro de B < 1 % vs. referência |
| **2** | 6 – 11 | Desenvolvimento paralelo | EKF converge em simulação (< 120 s); gêmeo replica trajetória simulada com divergência < 5 % |
| **3** | 12 – 17 | Integração HIL | Latência UDP < 15 ms; EKF estável com dados reais; gêmeo em paralelo sem perda de pacotes |
| **4** | 18 – 22 | Validação e coleta | ≥ 5 runs de detumbling; RMSE gêmeo ↔ físico; projeções orbitais para 3 cenários LEO |
| **5** | 23 – 28 | Análise e artigo | Manuscrito submetido |

Princípio do projeto: a Fase 3 é só de integração e refino; nenhuma tarefa básica de construção pode ficar pendente para ela.

## Mudanças de escopo

| ID | Data | Mudança | Impacto |
|---|---|---|---|
| MS-001 | 31/10/2026 | A roda de reação deixa de ser COTS/do laboratório e passa a ser fabricada pela equipe | Ensaios em malha fechada dependem da fabricação; a Fase 3 com roda foi adiada |
| MS-002 | 09/11/2026 | Projeto dividido em dois artigos: Artigo 1 (sem roda) e Artigo 2 (com roda) | O Artigo 1 segue sem depender da roda; o Artigo 2 vira submissão posterior |

## Estado em 05/12/2026 (Semana 18)

| Item | Estado |
|---|---|
| Camada 0: propagador RK4 + J2 e IGRF-14 | ✅ Implementado; arquivo de coeficientes validado (`sim/propagator/validar_igrf14.py`) |
| Inércia e massa: CAD completo vs. balança | ✅ Massa −0,91 %; tensor do CAD completo é a fonte oficial (Izz = 6,329e-4 kg·m²) |
| Gêmeo Digital (Camadas 0–3) e Ground Station | ✅ Funcionando; 29 testes passaram em 05/12/2026 (o teste do visualizador 3D exige OpenGL e não foi executado nessa verificação) |
| Firmware S1: IMU, EKF de 7 estados e telemetria | ✅ Compilado e testado no ESP32; atuador bloqueado por padrão |
| Coordenadas do laboratório e órbita-alvo | ⬜ Pendentes (valores atuais são placeholder) |
| Constantes do gêmeo alinhadas ao pacote A2 (Izz e B do laboratório) | ⬜ Divergem acima de 5 % (ver [Artigo 1](https://github.com/mmonteirov/ADCS-PionSAT-UnB/tree/main/artigos/artigo1-dipolo-sem-roda)) |
| Campanhas no mancal (balanceamento, torques, dipolo) | ⬜ Não iniciadas |
| Roda de reação | ⬜ Fabricação sem data confirmada nas fontes |

## Próximos marcos

- **10/12/2026:** reunião com o orientador para refinar as propostas dos dois artigos.
- **Dez/2026 – mar/2027:** execução e redação, com a maior parte do trabalho remoto e idas ao laboratório concentradas em campanhas curtas. Esse plano ultrapassa a submissão de 12/02/2027 da proposta e precisa ser registrado como mudança de cronograma.
