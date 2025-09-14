import argparse
import pandas as pd
import numpy as np
from folium import Map
from folium.plugins import HeatMap
import matplotlib.pyplot as plt
from pathlib import Path

def run(input_csv, cell_km=0.5, stop_spd=1.0, outdir="outputs"):
    out = Path(outdir); out.mkdir(exist_ok=True, parents=True)

    # 1) читаем CSV и приводим типы
    df = pd.read_csv(input_csv).dropna(subset=["lat","lng","spd"]).copy()
    df["spd"] = pd.to_numeric(df["spd"], errors="coerce").clip(lower=0)

    # 2) выделяем остановки (скорость почти 0)
    stops = df[df["spd"] <= float(stop_spd)].copy()
    if stops.empty:
        raise SystemExit("Не найдено остановок: проверь столбец spd или порог --stop_spd")

    # 3) Тепловая карта
    center = [stops["lat"].mean(), stops["lng"].mean()]
    m = Map(location=center, zoom_start=12, control_scale=True)
    HeatMap(list(zip(stops["lat"], stops["lng"])),
            radius=9, blur=14, min_opacity=0.3, max_zoom=18).add_to(m)
    # сохраняем HTML
    (out / "heatmap.html").write_text(m.get_root().render(), encoding="utf-8")

    # 4) Горячие зоны через сетку (~500 м по умолч.)
    deg = float(cell_km) / 111.0                 # 1° ≈ 111 км
    stops["lat_bin"] = (stops["lat"] // deg) * deg
    stops["lng_bin"] = (stops["lng"] // deg) * deg
    grid = (stops.groupby(["lat_bin","lng_bin"])
                 .size().reset_index(name="count")
                 .sort_values("count", ascending=False))
    grid.to_csv(out / "hotgrid.csv", index=False)

    # 5) Картинка: топ-ячейки поверх всех точек
    top = grid.head(200)
    plt.figure(figsize=(6,6))
    plt.scatter(stops["lng"], stops["lat"], s=1, alpha=0.05)
    plt.scatter(top["lng_bin"], top["lat_bin"], s=top["count"]/5, alpha=0.8)
    plt.title(f"Hot cells (~{cell_km} km grid)")
    plt.xlabel("Longitude"); plt.ylabel("Latitude")
    plt.savefig(out / "hotgrid_scatter.png", dpi=180, bbox_inches="tight")
    plt.close()

    print(f"Готово. Файлы в {out.resolve()}")

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--input", required=True, help="Путь к CSV со столбцами: lat,lng,spd")
    p.add_argument("--cell_km", default=0.5, type=float, help="Размер клетки в км (по умолчанию 0.5)")
    p.add_argument("--stop_spd", default=1.0, type=float, help="Порог скорости для остановки")
    p.add_argument("--outdir", default="outputs", help="Куда класть результаты")
    args = p.parse_args()
    run(args.input, args.cell_km, args.stop_spd, args.outdir)
