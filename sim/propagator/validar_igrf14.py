"""
validar_igrf14.py — Validação do arquivo ``igrf14coeffs.txt`` (pendência 1 do checklist A2).

Este script fecha a pendência "validação do arquivo igrf14coeffs.txt" de duas
formas independentes:

1. **Coeficiente a coeficiente**: compara todos os coeficientes de Gauss
   (g, h; n = 1..13; épocas 1900–2025) e a variação secular 2025–2030 do
   arquivo do repositório com o arquivo ``IGRF14.shc`` distribuído pelo pacote
   ``ppigrf`` (implementação independente do ``pyIGRF``, mantida por outro
   grupo e baseada na publicação oficial do IGRF-14, doi:10.5281/zenodo.14012302).
2. **Campo resultante**: compara ``B(r)`` calculado pelo ``pyIGRF`` (que é o
   motor usado por ``igrf_model.py``) com o ``ppigrf`` em 50 posições LEO
   aleatórias (altitude 400–600 km) e nas coordenadas do laboratório.
   Critério de aceitação: erro relativo < 1 % [Proposta v2, §6, marco da Fase 2].

Uso
---
    pip install pyIGRF ppigrf numpy
    python sim/propagator/validar_igrf14.py

Notas e limitações
------------------
- Trade-off: a referência (``ppigrf``) usa os mesmos coeficientes oficiais do
  IAGA. Portanto, o teste valida o **arquivo** e a **implementação** usada no
  projeto, não o modelo IGRF-14 em si (cuja exatidão frente ao campo real do
  laboratório é a hipótese H1 do Artigo 1 e precisa de medição).
- O ``.shc`` do ``ppigrf`` traz a época 2030 já extrapolada
  (2030 = 2025 + 5·SV); por isso a SV do nosso arquivo é comparada como
  ``5·SV``.
- As coordenadas do laboratório usadas aqui são as de ``params.py``, que
  ainda são placeholder (pendência 4 do checklist).
"""

from __future__ import annotations

import datetime as _dt
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
ARQUIVO_REPO = os.path.join(AQUI, "igrf14coeffs.txt")
TOL_COEF_NT = 1e-6          # tolerância absoluta por coeficiente [nT]
TOL_CAMPO_REL = 0.01        # 1 % [Proposta v2, §6]


def ler_igrf_txt(caminho: str) -> tuple[np.ndarray, dict]:
    """
    Lê o arquivo oficial ``igrfNNcoeffs.txt`` (formato IAGA/NOAA).

    Parameters
    ----------
    caminho : str
        Caminho do arquivo de coeficientes.

    Returns
    -------
    epocas : numpy.ndarray
        Épocas das colunas de coeficientes (1900.0 ... 2025.0).
    coefs : dict
        Mapa ``(tipo, n, m) -> numpy.ndarray`` com os coeficientes em nT para
        cada época, seguido da variação secular (nT/ano) como último elemento.
        ``tipo`` é ``"g"`` ou ``"h"``.
    """
    epocas = None
    coefs: dict = {}
    with open(caminho, encoding="utf-8") as f:
        for linha in f:
            partes = linha.split()
            if not partes or partes[0].startswith("#"):
                continue
            if partes[0] == "g/h":
                epocas = np.array([float(x) for x in partes[3:-1]])
                continue
            if partes[0] in ("g", "h"):
                tipo, n, m = partes[0], int(partes[1]), int(partes[2])
                coefs[(tipo, n, m)] = np.array([float(x) for x in partes[3:]])
    if epocas is None:
        raise ValueError("Cabeçalho 'g/h n m ...' não encontrado no arquivo.")
    return epocas, coefs


def ler_shc(caminho: str) -> tuple[np.ndarray, dict]:
    """
    Lê um arquivo ``.shc`` (formato usado pelo ``ppigrf``).

    Parameters
    ----------
    caminho : str
        Caminho do ``IGRF14.shc``.

    Returns
    -------
    epocas : numpy.ndarray
        Épocas das colunas (1900.0 ... 2030.0).
    coefs : dict
        Mapa ``(tipo, n, m) -> numpy.ndarray``. No ``.shc``, ordem negativa
        indica coeficiente ``h``; aqui ela é convertida para ``("h", n, |m|)``.
    """
    linhas = [l for l in open(caminho, encoding="utf-8") if not l.startswith("#")]
    epocas = np.array([float(x) for x in linhas[1].split()])
    coefs = {}
    for l in linhas[2:]:
        p = l.split()
        if len(p) < 3:
            continue
        n, m = int(p[0]), int(p[1])
        tipo = "h" if m < 0 else "g"
        coefs[(tipo, n, abs(m))] = np.array([float(x) for x in p[2:]])
    return epocas, coefs


def comparar_coeficientes(arquivo_repo: str, arquivo_ref: str) -> float:
    """
    Compara coeficientes e variação secular do arquivo do repositório com a referência.

    Parameters
    ----------
    arquivo_repo : str
        ``igrf14coeffs.txt`` do repositório.
    arquivo_ref : str
        ``IGRF14.shc`` do ``ppigrf``.

    Returns
    -------
    float
        Maior diferença absoluta encontrada [nT], considerando as épocas
        1900–2025 e ``5·SV`` contra (2030 − 2025) da referência.
    """
    ep_r, c_r = ler_igrf_txt(arquivo_repo)
    ep_s, c_s = ler_shc(arquivo_ref)
    if set(c_r) != set(c_s):
        faltam = set(c_s) ^ set(c_r)
        raise AssertionError(f"Conjunto de coeficientes difere: {sorted(faltam)[:5]} ...")
    idx = [int(np.argmin(abs(ep_s - e))) for e in ep_r]
    pior = 0.0
    for k, v in c_r.items():
        ref = c_s[k]
        pior = max(pior, float(np.max(np.abs(v[:-1] - ref[idx]))))
        sv_ref = (ref[-1] - ref[-2])          # 2030 - 2025 = 5*SV
        pior = max(pior, abs(5.0 * v[-1] - sv_ref))
    return pior


def comparar_campo(n_pontos: int = 50, semente: int = 0) -> tuple[float, np.ndarray, np.ndarray]:
    """
    Compara o campo B do ``pyIGRF`` com o ``ppigrf`` em posições LEO aleatórias.

    Parameters
    ----------
    n_pontos : int, optional
        Número de posições LEO (padrão 50, como no marco da Proposta v2 §6).
    semente : int, optional
        Semente do gerador aleatório (reprodutibilidade).

    Returns
    -------
    erro_max : float
        Maior erro relativo vetorial ``|B_py - B_pp| / |B_pp|``.
    b_lab_pyigrf, b_lab_ppigrf : numpy.ndarray
        Campo NED [nT] nas coordenadas do laboratório de ``params.py``.
    """
    import ppigrf
    import pyIGRF

    sys.path.insert(0, AQUI)
    import params  # noqa: E402  (coordenadas do laboratório, placeholder)

    data = _dt.datetime(2026, 12, 5)
    ano_dec = 2026.0 + (data.timetuple().tm_yday - 1) / 365.0

    def _pp(lat, lon, h_km):
        be, bn, bu = ppigrf.igrf(lon, lat, h_km, data)
        return np.array([np.ravel(bn)[0], np.ravel(be)[0], -np.ravel(bu)[0]])

    def _py(lat, lon, h_km):
        _, _, _, x, y, z, _ = pyIGRF.igrf_value(lat, lon, h_km, ano_dec)
        return np.array([x, y, z])

    rng = np.random.default_rng(semente)
    erros = []
    for _ in range(n_pontos):
        lat, lon, h = rng.uniform(-80, 80), rng.uniform(-180, 180), rng.uniform(400, 600)
        a, b = _pp(lat, lon, h), _py(lat, lon, h)
        erros.append(np.linalg.norm(b - a) / np.linalg.norm(a))
    h_lab = params.LAB_ALTITUDE_M / 1000.0
    return (float(np.max(erros)),
            _py(params.LAB_LATITUDE_DEG, params.LAB_LONGITUDE_DEG, h_lab),
            _pp(params.LAB_LATITUDE_DEG, params.LAB_LONGITUDE_DEG, h_lab))


def main() -> int:
    """Executa as duas verificações e retorna 0 se ambas passarem."""
    import ppigrf
    shc = os.path.join(os.path.dirname(ppigrf.__file__), "IGRF14.shc")

    print("== validar_igrf14.py ==")
    dif = comparar_coeficientes(ARQUIVO_REPO, shc)
    ok1 = dif <= TOL_COEF_NT
    print(f"[1] Maior diferença de coeficiente vs. ppigrf/IGRF14.shc: {dif:.3e} nT -> "
          f"{'OK' if ok1 else 'FALHOU'}")

    try:
        erro, b_py, b_pp = comparar_campo()
    except FileNotFoundError as exc:
        print("[2] pyIGRF sem arquivo de coeficientes instalado "
              "(copie igrf14coeffs.txt para <site-packages>/pyIGRF/src/):", exc)
        return 1
    ok2 = erro < TOL_CAMPO_REL
    print(f"[2] Erro relativo máximo de B em 50 posições LEO (pyIGRF vs. ppigrf): "
          f"{100 * erro:.4f} % -> {'OK' if ok2 else 'FALHOU'} (critério < 1 %)")
    print(f"    Laboratório (coordenadas placeholder de params.py), B_NED [uT]: "
          f"pyIGRF={np.round(b_py / 1e3, 3)} | ppigrf={np.round(b_pp / 1e3, 3)} | "
          f"|B|={np.linalg.norm(b_pp) / 1e3:.2f} uT")
    return 0 if (ok1 and ok2) else 1


if __name__ == "__main__":
    sys.exit(main())
