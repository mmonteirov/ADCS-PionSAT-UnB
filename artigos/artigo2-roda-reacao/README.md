# Artigo 2 — Roda de reação fabricada pela equipe e controle em malha fechada

> **Título de trabalho:** *Design, Characterization and Closed-Loop Attitude Control of a Team-Fabricated Reaction Wheel for a Low-Cost 1U CubeSat on an Air Bearing.*

Esta frente valida o **controle em malha fechada** com a roda de reação que a equipe passou a ter de fabricar (antes prevista como COTS ou do laboratório [Proposta v2, §4]). Ela cita o Artigo 1 para o gêmeo digital e para o dipolo sem roda, e acrescenta o modelo da roda na Camada 1.

**Condição de existência:** o artigo só se sustenta se a roda estiver funcional a tempo da caracterização e dos ensaios. O prazo de fabricação não consta nas fontes do projeto.

## Pergunta de pesquisa

A roda fabricada pela equipe, comandada pelo ESP32 com EKF embarcado, executa detumbling e pointing de 1 eixo no mancal, e o estado filtrado melhora o desempenho em relação aos dados brutos da IMU?

## Objetivos específicos

1. Definir os requisitos da roda (momento angular, torque e velocidade máximos) a partir da inércia do satélite e da manobra de referência, e fabricá-la.
2. Caracterizar a roda: inércia, atrito viscoso e de Coulomb, zona morta e relação PWM–torque.
3. Integrar a roda e rebalancear o satélite no mancal.
4. Reestimar o dipolo residual com a roda instalada e comparar com o Artigo 1.
5. Projetar e sintonizar o controlador PD/PID e executá-lo em detumbling e pointing.
6. Comparar o controle com estado filtrado pelo EKF contra o controle com dados brutos da IMU.
7. Medir a divergência gêmeo ↔ físico em malha fechada, com o modelo da roda na Camada 1.

## Hipóteses (tolerâncias a fixar antes dos ensaios)

- **H1:** o modelo identificado da roda reproduz a resposta medida dentro de uma tolerância fixada antes.
- **H2:** o controlador converge em todos os ensaios de detumbling, com no mínimo 5 execuções [Proposta v2, §6].
- **H3:** o controle com estado filtrado tem erro de apontamento menor do que com dados brutos, por um teste estatístico escolhido antes da coleta.
- **H4:** o motor da roda altera o dipolo residual além da incerteza do Artigo 1 (se não alterar, também é resultado).
- **H5:** a divergência gêmeo ↔ físico em malha fechada é reportada e comparada à de movimento livre.

## Dimensionamento (ordem de grandeza, não é requisito)

```text
h_roda = I_roda · Ω_max ≥ I_sat · ω_0
```

Com a manobra de exemplo do Roteiro (detumbling de 20°/s para < 1°/s em 60 s) e Izz = 6,329e-4 kg·m² (CAD completo, `sim/propagator/params.py`), h ≈ 2,2e-4 N·m·s, sem atrito. A manobra de referência oficial ainda precisa ser definida pela equipe.

## Metodologia e critérios de aceitação

| Etapa | O que fazer | Critério de aceitação | Estado |
|---|---|---|---|
| 1. Requisitos | Fixar a manobra de referência; derivar h, τ e Ω máximos | Requisitos assinados pela equipe | ⬜ |
| 2. Projeto e fabricação | Motor, driver, rotor, rolamentos, sensor de rotação; BOM; balanceamento do rotor; CAD integrado ao do satélite | BOM aprovada e roda fabricada | ⬜ Prazo, custo e método não constam nas fontes |
| 3. Caracterização | Roda fora do satélite: desaceleração livre (atrito, inércia); varredura de PWM (zona morta, PWM–torque) | H1 | ⬜ |
| 4. Integração | Instalar, pesar, rebalancear e atualizar I e CM | Massa e inércia fecham com o CAD com erro < 5 % [regra do projeto] | ⬜ |
| 5. Dipolo com roda | Repetir as etapas 4–6 do Artigo 1 com motor desligado e em várias velocidades | Comparação com a incerteza do Artigo 1 (H4) | ⬜ |
| 6. Projeto do controle | PD/PID com zona morta, atrito e saturação; simulação no gêmeo; plano de sintonia | Estabilidade em simulação; iterações registradas | ⬜ |
| 7. Malha fechada | Detumbling e pointing no mancal | ≥ 5 execuções de detumbling com convergência [Proposta v2, §6] | ⬜ |
| 8. Filtrado vs. bruto | Mesmos ensaios nos dois braços, ordem alternada, referência de ângulo independente | RMSE de apontamento, tempo de convergência, variância (H3) | ⬜ |
| 9. Divergência do gêmeo | Camada 1 com modelo da roda | RMSE de θ, ω e Ω da roda (H5) | ⬜ |

Fonte da tabela: documento "Artigos 1 e 2: objetivos e metodologia" (09/11/2026).

## Organização da pasta

| Pasta | Conteúdo |
|---|---|
| `roda/` | Requisitos, CAD (STEP), BOM e relatório de fabricação da roda |
| `controle/` | Projeto e sintonia do PD/PID, simulações de controle no gêmeo |
| `dados/` | Logs de caracterização da roda e de ensaios em malha fechada |
| `figuras/` | Figuras geradas por scripts |
| `manuscrito/` | Texto do artigo |

## Estado atual (05/12/2026)

- O firmware já tem a interface do atuador (`src/firmware/pion_sat_s1/main/actuator.c`), mas **bloqueada por padrão** até a interface elétrica do driver ser confirmada.
- A Camada 1 do gêmeo (`src/twin/config.py`) tem parâmetros de atuador **provisórios** (`MAX_TORQUE_NM = 5,0e-5`, `DEADBAND_PWM = 20`), sem origem em medição; devem ser substituídos pelos valores da etapa 3.

## Pendências que bloqueiam esta frente

| Pendência | Bloqueia | Responsável |
|---|---|---|
| Manobra de referência e requisitos da roda | Etapas 1, 2 | A1 |
| Responsável pelo projeto mecânico da roda | Etapa 2 | Equipe |
| Prazo de fabricação, custo e sensor de rotação | Etapas 2, 3 | A1 e responsável da roda |
| Motor, driver e interface elétrica (PWM/UART/SPI) | Firmware do atuador | A1 e S1 |
| Plano de testes e testes estatísticos fixados antes da coleta | Etapas 7, 8 | A1 e S2 |
