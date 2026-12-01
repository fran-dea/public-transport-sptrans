# Modelagem Matemática da Rede de Transporte Público de São Paulo

Source code for the thesis *Modelagem Matemática da Rede de Transporte Público de São Paulo*.

The repository has three parts:

- `notebooks/` — ordered data build and analyses.
- `python_dashboard/` — Dash dashboard and per-route map viewer.
- `tese/` and `apresentacao/` — thesis and presentation.

The full plan, notebook classification, and build order are in [`AGENTS.md`](AGENTS.md).

## Layout

```
notebooks/
  01_ingestao/          # download GTFS, passenger XLS, GeoSampa layers
  02_construcao_base/   # 03_gtfs_historico ... 08_grafo_metricas
  03_analise/           # read-only analyses and figures
  04_visualizacao/      # 18_mapas_rotas (dashboard HTML maps)
python_dashboard/       # dashboard_local.py / dashboard_hosted.py
src/tcc_transporte/     # shared path helpers
dados/
  bruto/                # GTFS zips, XLS, GeoJSON, census, zone table
  intermediario/        # per-source parquet
  processado/           # unified/categorized/metric tables
  saida/                # maps, graph outputs, figures
tese/                   # LaTeX thesis
apresentacao/           # slides, video, animation
arquivo/                # legacy / duplicate notebooks
```

## Build order

1. `01_ingestao` — download raw inputs. GTFS zips come from the `dados-gtfs-v1` release (see below); census and GeoSampa layers are manual (see `AGENTS.md`).
2. `02_construcao_base/03_gtfs_historico` → `07_metricas` — build the database.
3. `02_construcao_base/08_grafo_metricas` — optional graph metrics branch.
4. `04_visualizacao/18_mapas_rotas` — generate dashboard HTML maps.
5. `03_analise` — read the built parquet and produce figures.

Notebook paths are relative to the repository root (for example `../../dados/processado/...`).
Run notebooks from their own directory, or use `src/tcc_transporte/paths.py` when refactoring.

## Raw GTFS data

`dados/bruto/gtfs/` holds 123 monthly SPTrans feeds (`google_transit_201501.zip` → `google_transit_202503.zip`,
1.5 GB). They are **not** in git; the canonical copy is the
[`dados-gtfs-v1`](https://github.com/fran-dea/public-transport-sptrans/releases/tag/dados-gtfs-v1) release.

```bash
python tools/fetch_gtfs.py            # restore into dados/bruto/gtfs, verify sha256
python tools/fetch_gtfs.py --dry-run  # list what is missing
python tools/fetch_gtfs.py --out /tmp/gtfs   # restore elsewhere
```

The script skips zips already present and intact, and checks every file against
`tools/gtfs_manifest_sha256.txt`. Release assets are stored outside the repository, so history stays small,
`git clone` stays fast, and `git push` never carries the feeds.

New monthly feeds: upload the zip as an asset of the same release (or a new one) and regenerate the manifest with
`cd dados/bruto/gtfs && sha256sum *.zip > ../../../tools/gtfs_manifest_sha256.txt`.

## Dashboard

Run from the repository root:

```bash
python python_dashboard/dashboard_local.py
```

`python_dashboard/dashboard_hosted.py` reads the same files from Hugging Face instead of `dados/`.
