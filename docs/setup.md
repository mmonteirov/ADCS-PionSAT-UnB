# Guia de Setup do Ambiente

> Configuração para desenvolvimento e execução da plataforma comum: firmware embarcado,
> Gêmeo Digital / Ground Station e pacote de dinâmica A2.

## Pré-requisitos

- **Firmware:** [ESP-IDF 5.2/5.3](https://docs.espressif.com/projects/esp-idf/) (testado com 5.3.5)
- **Gêmeo Digital, Ground Station e simulação:** Python 3.10 ou superior
- **CAD:** visualizador STEP (os modelos foram feitos no Onshape)

## Passos

```bash
git clone https://github.com/mmonteirov/ADCS-PionSAT-UnB.git
cd ADCS-PionSAT-UnB
pip install -r requirements.txt
```

### Firmware (ESP32)

```bash
cd src/firmware/pion_sat_s1
idf.py set-target esp32
idf.py build
idf.py -p COMx flash monitor
```

Detalhes, GPIOs e limitações em [`src/firmware/pion_sat_s1/README.md`](https://github.com/mmonteirov/ADCS-PionSAT-UnB/blob/main/src/firmware/pion_sat_s1/README.md).

### Ground Station e Gêmeo Digital

```bash
python src/ground_station/main.py --mock --mock-freq 20            # emulação, sem hardware
python src/ground_station/main.py --port /dev/ttyUSB0 --baud 115200 # PionSat via USB
python src/ground_station/main.py --udp --udp-port 5005            # PionSat via Wi-Fi/UDP
```

### Pacote de dinâmica A2 (`sim/propagator`)

O `igrf_model.py` usa o `pyIGRF`, que lê os coeficientes de dentro da própria instalação.
Copie o arquivo oficial do repositório para lá antes de rodar:

```bash
python -c "import os, pyIGRF; d=os.path.join(os.path.dirname(pyIGRF.__file__),'src'); os.makedirs(d, exist_ok=True); print(d)"
cp sim/propagator/igrf14coeffs.txt <pasta impressa acima>/

cd sim/propagator
python params.py && python inertia.py && python euler_dynamics.py
python perturbations.py && python propagator.py && python igrf_model.py
python validar_igrf14.py   # requer também: pip install ppigrf
```

### Testes

```bash
pytest
```

O teste `tests/test_cad_loader.py` importa o visualizador PyQt6/OpenGL e precisa de bibliotecas gráficas (por exemplo `libEGL`) instaladas.
