# 🛡️ Ecuador Phish Detector

Detector de phishing entrenado específicamente para Ecuador: reconoce URLs fraudulentas
que suplantan bancos locales, entidades gubernamentales, operadoras móviles y servicios
populares ecuatorianos.

Phishing detector trained specifically for Ecuador: recognizes fraudulent URLs that
impersonate local banks, government entities, mobile operators, and popular Ecuadorian
services.

## Instalación / Installation

```bash
pip install -e ".[api,dashboard,dev]"
```

## Uso / Usage

### CLI

```bash
ecu-phish classify "https://banco-pichincha.verifysafe.xyz/login"
# → PHISHING  (99.2% confidence)
```

### API

```bash
make run-api
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"url": "https://banco-pichincha.verifysafe.xyz/login"}'
```

### Dashboard

```bash
make run-dashboard
# Opens http://localhost:8501
```

## Entrenamiento / Training

```bash
make train
```

El dataset semilla está en `data/urls.csv`. Para aumentar la cobertura:

```bash
python scripts/collect_data.py
python scripts/train.py
```

## Dataset

| Clase | Cantidad |
|-------|----------|
| ✅ Legítimas | 25+ |
| 🚨 Phishing  | 25+ |

## Stack

- **Modelo:** scikit-learn (TF-IDF + Logistic Regression)
- **API:** FastAPI
- **Dashboard:** Streamlit
- **CI:** GitHub Actions

## Licencia

MIT
