# Pacote de simulação A2 — Dinâmica & HIL (EKF-HIL Sat + Digital Twin)

## Histórico de revisões (Agosto/2026)

- **v2**: massas reais medidas em balança + tensor de inércia do CAD **sem**
  o chassi externo (config. *"Mate connector for reference frame"*, 263,5 g).
- **v3 (esta revisão)**: CAD do satélite **completo**, com o chassi externo
  montado na posição correta (325,0 g). Esta passa a ser a **fonte primária**
  de massa/inércia para `euler_dynamics.py` e `perturbations.py`.

Todos os valores-fonte estão centralizados em `params.py`.

## Checagem de auto-consistência do CAD (novidade da v3)

```
Massa CAD completo (325,0 g) − Massa CAD sem chassi (263,5 g) = 61,5 g
Massa do chassi externo medida em balança                      = 61,5 g
                                                    → CONCORDÂNCIA PERFEITA
```

Essa concordância exata dá confiança alta de que as duas exportações do CAD
usam a mesma atribuição de densidade/material, e que o CAD completo é a
melhor fonte disponível para I3 — muito melhor do que o workaround de "caixa
uniforme com massa total" usado na v2.

## O que mudou em cada módulo (v2 → v3)

| Módulo | Afetado pela v3? | O que mudou |
|---|---|---|
| `params.py` | Sim | Novo bloco `CAD_FULL_*` (massa, volume, área, CM, tensor completo). O bloco anterior foi renomeado para `CAD_NO_CHASSIS_*` (aliases antigos mantidos por compatibilidade). |
| `inertia.py` | Sim | Novas comparações: massa medida total vs. CAD completo; workaround antigo (caixa uniforme) vs. CAD completo; checagem de auto-consistência do CAD. |
| `euler_dynamics.py` | Sim | Fonte padrão de `I3` passa de `"analytical_total"` (workaround) para `"cad_full"` (CAD completo). |
| `perturbations.py` | Sim | Fonte padrão do tensor de inércia passa para `"cad_full"`. |
| `propagator.py` | **Não** | Continua estruturalmente imune (ver seção abaixo). |
| `igrf_model.py` | **Não** | Continua estruturalmente imune (ver seção abaixo). |

## Veredito de desprezibilidade (resumo para o artigo)

Rode `python3 inertia.py` para o relatório completo. Resumo:

- **Massa, configuração completa** (CAD 325,0 g vs. medida 328,0 g):
  diferença de **−0,91 %** — **desprezível** (< limiar de 2 %). Consistente
  com a diferença já observada na config. sem chassi (−1,13 %), sugerindo um
  offset sistemático de ~3 g não modelado no CAD (fios/adesivo/conectores),
  não um erro específico do chassi.
- **Workaround antigo (caixa uniforme, 328 g) vs. CAD completo**: diferença
  de **+5,1 % a +17,1 %** por eixo (Frobenius 11,2 %) — **NÃO desprezível**
  no eixo Z (o que mais importa, pois é o eixo de controle). Migrar para o
  tensor do CAD completo é uma correção real, não cosmética.
- **Eixo Z como eixo principal** (tensor CAD completo): produtos de inércia
  são **0,21 %** (Lxz/Lzz) e **0,03 %** (Lyz/Lzz) da diagonal —
  **desprezível**, sustenta a simplificação de Euler 1-eixo mesmo para o
  corpo completo.
- **Contribuição do chassi** (magnitude, CAD sem-chassi vs. CAD completo): o
  chassi é ~18,8 % da massa, mas responde por **+33,5 % a +45,5 %** de
  acréscimo nos momentos de inércia — confirma o padrão já visto na v2
  (massa periférica pesa por r²).

## Código que **não** depende do CAD do chassi (nem de nenhum CAD de massa/inércia)

- **`propagator.py`** — propagação orbital de 2 corpos + J2 usa só
  posição/velocidade; a massa do satélite se cancela na equação de
  movimento (`m_satélite << M_terra`). Não importa se o chassi está incluído
  ou não no CAD — o módulo nunca lê `params.CAD_*` nem `params.MEASURED_*`.
- **`igrf_model.py`** — campo geomagnético depende só de posição/tempo
  (coeficientes de Gauss do IGRF). Idem, nunca lê dados de massa/CAD.
- **Dentro de `perturbations.py`**: a função `residual_dipole_torque()`
  (torque `τ = m × B`) não depende de massa/inércia/CAD — é a única conta
  desse módulo que seria idêntica mesmo que o chassi nunca tivesse sido
  modelado. Só `gravity_gradient_torque()` e `get_inertia_tensor_kg_m2()`
  dependem do CAD do chassi.

## Pendência em aberto (reduzida de escopo nesta revisão)

O tensor do CAD ainda está no referencial *"Mate connector for reference
frame"*, não no referencial geométrico da caixa externa (canto,
98×98×104 mm). Isso **deixou de bloquear I3** (agora usamos o CAD completo
diretamente, sem precisar somar chassi + pilha interna manualmente), mas
continua sendo necessário para:
- Posicionar corretamente o braço de alavanca dos acelerômetros (Cap. 3).
- Comparar `CAD_FULL_CENTER_OF_MASS_MM` com a geometria da caixa.

## Como reproduzir

```bash
pip install numpy scipy pyIGRF --break-system-packages
python3 params.py            # resumo dos dados de entrada
python3 inertia.py           # relatório de desprezibilidade completo
python3 euler_dynamics.py    # auto-teste do integrador 1-eixo (fonte: cad_full)
python3 perturbations.py     # auto-teste dos torques de perturbação (fonte: cad_full)
python3 propagator.py        # auto-teste do propagador orbital (independente de CAD)
python3 igrf_model.py        # auto-teste do modelo IGRF (requer igrf14coeffs.txt oficial)
python3 validar_igrf14.py    # valida igrf14coeffs.txt contra o ppigrf (requer pip install ppigrf)
```

## Arquivos de apoio

- `relatorios/relatorio_desprezibilidade_massa_inercia.txt`: saída de `python3 inertia.py`
  (conferida em 05/12/2026: idêntica à saída atual do código).
- `relatorios/CHECKLIST_DADOS_PENDENTES.txt`: dados ainda pendentes do pacote, por prioridade
  e destinatário. O item 1 (validação do `igrf14coeffs.txt`) foi fechado por `validar_igrf14.py`:
  diferença máxima de coeficiente de 2,8e-14 nT e erro de B de 0,0006 % em 50 posições LEO
  frente ao `ppigrf` (critério < 1 % [Proposta v2, §6]).

## Constantes que ainda divergem do Gêmeo Digital

`src/twin/config.py` (S2) ainda usa `I3_NOMINAL_KG_M2 = 5,25e-4` (valor antigo da caixa
uniforme, −17,1 % vs. CAD completo) e um campo do laboratório `[14,5; −2,5; −19,5] µT` que
difere do IGRF-14 em 23,6° de direção. Nenhum dos dois foi alterado nesta revisão: pela regra
do projeto, erros acima de 5 % não são aplicados sem acordo entre A2 e S2.
