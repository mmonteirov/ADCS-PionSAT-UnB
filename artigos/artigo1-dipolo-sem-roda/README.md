# Artigo 1 — Dipolo residual e EKF embarcado, sem roda de reação

> **Título de trabalho:** *Digital Twin-in-the-Loop Estimation of the Residual Magnetic Dipole and Embedded EKF Validation on an Air Bearing for a Low-Cost 1U CubeSat.*

Esta frente valida a **estimação** e o **modelo de ambiente**, sem atuador. Tudo o que ela exige pode ser coletado sem esperar a roda de reação. Ela descreve e valida o Gêmeo Digital completo (Camadas 0 a 3), que o Artigo 2 apenas cita.

## Pergunta de pesquisa

É possível estimar o dipolo residual de um CubeSat 1U COTS e validar o EKF embarcado em mancal a ar, usando só o magnetômetro e a IMU do próprio satélite e o IGRF-14 como referência de ambiente, sem gaiola de Helmholtz?

## Objetivos específicos

1. Caracterizar o campo magnético do laboratório com o magnetômetro do PionSat calibrado e quantificar o desvio em relação ao IGRF-14.
2. Estimar a projeção horizontal do dipolo residual (m_x, m_y) por oscilação livre no mancal, com incerteza propagada.
3. Verificar o método de estimação com um dipolo conhecido (ímã ou bobina) anexado ao satélite.
4. Comparar o EKF embarcado (C, ponto flutuante simples, ESP32) com o EKF espelho (Python, precisão dupla) sobre os mesmos dados reais, e reportar CPU, memória e latência.
5. Medir a divergência entre o gêmeo digital e o movimento livre real, e documentar o balanceamento (CM medido vs. CAD).
6. Projetar o comportamento magnético do satélite em órbitas LEO com os parâmetros calibrados.

## Hipóteses (tolerâncias a fixar antes das campanhas)

- **H1:** o campo medido no laboratório, após calibração, concorda com o IGRF-14 dentro de uma tolerância fixada antes da campanha.
- **H2:** o método recupera o dipolo conhecido dentro de uma tolerância fixada antes da campanha.
- **H3:** a diferença entre o EKF embarcado e o espelho é pequena frente à incerteza da própria estimação.
- **H4:** o gêmeo replica o movimento livre com divergência < 5 % [Proposta v2, §6, marco da Fase 2].

## Modelo de estimação

Dinâmica de 1 eixo em torno da vertical, com B medido pelo magnetômetro no referencial do corpo:

```text
I_z · θ'' = m_x·B_y − m_y·B_x − c_v·θ' − c_c·sgn(θ') + τ_d
```

Para pequenas amplitudes, se o termo magnético dominar, o satélite oscila como uma bússola com ω₀² = m_h·B_h / I_z. **m_z não é observável** com rotação em torno da vertical; só entra se o mancal aceitar montar o satélite com outro eixo na vertical.

## Metodologia e critérios de aceitação

| Etapa | O que fazer | Critério de aceitação | Estado |
|---|---|---|---|
| 1. Validar a Camada 0 | IGRF-14 vs. implementação independente em 50 posições LEO | Erro de B < 1 % [Proposta v2, §6] | ✅ Arquivo de coeficientes validado (`sim/propagator/validar_igrf14.py`: diferença máxima 2,8e-14 nT; erro de B 0,0006 %). Falta fixar as coordenadas reais do laboratório |
| 2. Preparar o satélite | Pesar chassi, parafusos e eletrônica; fechar com o CAD; balancear; fixar o referencial do CAD | Massa fecha com a balança; critério numérico de balanceamento definido antes | 🟡 Massa CAD 325,0 g vs. balança 328,0 g (−0,91 %); balanceamento e referencial pendentes |
| 3. Calibrar sensores | Bias e ruído do giroscópio; hard-iron/soft-iron do magnetômetro fora do mancal | Offset e matriz de calibração com incerteza | ⬜ |
| 4. Orçamento de torques | Decaimento de rotação: atrito viscoso e de Coulomb, mangueira, desnível | Termos bem abaixo do torque magnético esperado | ⬜ Bloqueante: decide se o método é viável na bancada |
| 5. Campo local | Varrer a proa e comparar B calibrado com o IGRF-14 | Desvio em nT e em % (H1) | ⬜ |
| 6. Estimar m_h | Oscilações livres; mínimos quadrados não lineares de (m_x, m_y, c_v, c_c); bootstrap | Recuperação do dipolo conhecido (H2); verificação prévia com dados sintéticos | ⬜ |
| 7. EKF embarcado vs. espelho | IMU bruta com carimbo de tempo; espelho nos mesmos dados; NEES/NIS; CPU, RAM, latência | Convergência < 120 s e latência UDP < 15 ms [Proposta v2, §6]; H3 | 🟡 EKF de 7 estados e Ground Station funcionando; comparação com dados reais pendente |
| 8. Validar o gêmeo | Simular movimento livre com I, m_h e atrito calibrados | RMSE de θ e ω; H4 | ⬜ |
| 9. Projeção orbital | Camada 0 em cenários LEO com τ = m × B; varrer m_z | ≥ 50 órbitas por cenário [Proposta v2, §6] | ⬜ Órbita-alvo não definida |
| 10. Reprodutibilidade | Código, dados brutos, scripts e tags | Terceiro reproduz as figuras a partir deste README | ⬜ |

Fonte da tabela: documento "Artigos 1 e 2: objetivos e metodologia" (09/11/2026); estados atualizados em 05/12/2026 a partir do repositório.

## Organização da pasta

| Pasta | Conteúdo |
|---|---|
| `analise/` | Scripts de estimação de m, calibração de sensores, orçamento de torques e comparação EKF embarcado vs. espelho |
| `dados/` | Logs brutos das campanhas no mancal (CSV da Ground Station), com data, configuração e condição inicial de cada ensaio |
| `figuras/` | Figuras geradas pelos scripts de `analise/` (nunca editadas à mão) |
| `manuscrito/` | Texto do artigo (LaTeX do periódico escolhido) |

Código compartilhado com o Artigo 2 fica em `sim/` e `src/`; aqui entra só o que é específico deste manuscrito.

## Pendências que bloqueiam esta frente

| Pendência | Bloqueia | Responsável |
|---|---|---|
| Coordenadas reais do laboratório (`params.py` e `src/twin/config.py` usam valores diferentes; ambos placeholder) | Etapas 1, 5 | A2 |
| Campo de referência do gêmeo: `LAB_B_FIELD_NED_UT = [14,5; −2,5; −19,5] µT` em `src/twin/config.py` difere do IGRF-14 nas mesmas coordenadas (≈ [18,58; −7,56; −12,09] µT): 23,6° de direção e 42 % de erro vetorial | Etapas 5, 7, 8 | S2 com A2 |
| Inércia do gêmeo: `I3_NOMINAL_KG_M2 = 5,25e-4` em `src/twin/config.py` é o valor antigo da caixa uniforme; a fonte oficial é o CAD completo, Izz = 6,329e-4 kg·m² (−17,1 %, acima do limiar de 5 %) | Etapa 8 | S2 com A2 |
| Orçamento de torques da bancada | Etapas 4, 6 | A2 |
| Dipolo conhecido disponível para verificação | Etapa 6 | A2 |
| Referência independente de ângulo no mancal | Etapa 7 | A2 e S2 |
| `dipole_estimation.py` e `simulator.py` (citados no registro do projeto) não estão no repositório nem nos arquivos do projeto | Etapa 6 | A2 |
| Tolerâncias de H1–H4 e testes estatísticos fixados antes da coleta | Todas | A1 e S2 |
| Periódico, prazo e autoria | Manuscrito | Equipe |
