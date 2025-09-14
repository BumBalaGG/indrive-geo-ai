# inDrive Geo AI — Hot Zones from Anonymized Geotracks

**Что это:** из обезличенных `lat,lng,spd` выделяем остановки (spd≈0),
строим тепловую карту и считаем горячие зоны на сетке (~500 м).

## Как запустить
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

python src/hotzones.py --input data/geotracks.csv --cell_km 0.5 --stop_spd 1.0 --outdir outputs
