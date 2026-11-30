# AGENTS.md

**Status:** file organization and notebook path/layout pass executed on 2026-11-30. Deeper notebook logic/optimization review is still pending.
This file is the source of truth for the repository layout and build order.

Executed:
- Created `notebooks/{01_ingestao,02_construcao_base,03_analise,04_visualizacao}`, `python_dashboard/`, `arquivo/`, `src/`, `tools/`.
- Moved and renamed all 20 notebooks; archived the duplicate and legacy `GTFS-1` in `arquivo/`.
- Split `dados/` into `bruto/`, `intermediario/`, `processado/`, `saida/`.
- Renamed `Tese em latex/` → `tese/` and `Apresentação e relatórios/` → `apresentacao/`.
- Rewrote notebook/app path literals mechanically to the new layout.
- Untracked `dados/` and `chromedriver.exe`; completed `requirements.txt`; added `src/tcc_transporte/paths.py`.
- Reviewed the 18 active notebooks: added header/section markdown and comments; fixed the chromedriver path, year-directory creation, output-directory creation, Vila Sônia asset paths, and one broken map call. Notebook outputs were preserved.

Still pending:
- Review remaining notebook logic/optimization (see §6.11) and replace remaining path literals with `paths.py`.
- Merge `python_dashboard/dashboard_local.py` and `python_dashboard/dashboard_hosted.py` into one app.
- Strip notebook outputs and clean git history.

## 1. What this repository is

Thesis: *Modelagem Matemática da Rede de Transporte Público de São Paulo*.
It contains three products that are currently mixed at the repo root:

1. **Database build** — GTFS + passenger counts + census/geodata → parquet.
2. **Analyses and figures** — notebooks that read the built parquet.
3. **Delivery** — Dash dashboard, per-route interactive maps, LaTeX thesis, presentation.

Principles for the reorganization:

- Separate **build** (reproducible, ordered) from **analysis** (read-only consumers).
- Keep one source of truth for paths (`src/tcc_transporte/paths.py`), no `dados\...` literals in notebooks.
- Never commit generated data, maps, graphs, or build artifacts.
- One notebook = one responsibility; numbered names show execution order.

## 2. Verified inventory (2026-11-30)

- 20 notebooks: 15 at repo root, 5 under `Analises/`.
- `dados/` ≈ 32 GB.
  - 123 GTFS zips, `google_transit_201501.zip` … `google_transit_202503.zip`.
  - 123 graph pickles (`dados/analises_grafo/grafos/`) and 123 metric parquets (`.../metricas_paradas/`).
  - `dados/plots_rotas_historico/` ≈ 13 GB and `dados/plots_rotas_mais_recente/` ≈ 12 GB.
- 130 files under `dados/` are **still tracked by git**, despite `dados` being in `.gitignore`.
  `chromedriver.exe` (19 MB) is also tracked.
- Raw inputs **missing** (cannot rebuild from scratch as-is):
  - `dados/passageiros/<year>/` exists but is empty — 0 `.xls` files.
  - `dados/passageiros_parquet/` is empty.
  - `dados/linhas/` does not exist (input of `GTFS-1`).
  - `dados/POPULAÇÃO-CENSO-2022-IBGE/BR_bairros_CD2022.zip` does not exist
    (read by `DESCRICAO-FINAL-BASES`); only `BR_setores_CD2022.zip` is present.
- Raw inputs **present**: 123 GTFS zips, `BR_setores_CD2022.zip`, `tabela_regioes_sp.xlsx`,
  the 5 GeoSampa GeoJSONs, and the already-built processed parquet.
- `dados/` is read-only (`dr-xr-xr-x`); clear the attribute before moving it.
- `Tese em latex/` is an untracked rename of the tracked
  `Trabalho_de_Conclusão_de_Curso___Francielly_Meira/` (133 deletions pending).

## 3. Notebook classification

### 3.1 Build steps (required to build the database / dashboard inputs)

| Step | Current notebook | Target notebook | Inputs | Outputs |
|---|---|---|---|---|
| B0.1 | `GEOSAMPA-INGESTÃO.ipynb` | `01_ingestao/01_geosampa.ipynb` | `dados/bruto/geosampa/metadados-GEOSAMPA.txt`, GeoSampa WFS | `dados/bruto/geosampa/estacao_*.geojson`, `terminal_onibus.geojson` |
| B0.2 | `PASSAGEIROS-1-baixa_dados_passageiros.ipynb` | `01_ingestao/02_passageiros_download.ipynb` | SPTrans/capital.sp.gov.br pages, `tools/chromedriver.exe` | `dados/bruto/passageiros/<year>/*.xls` |
| B0.3 | *(manual)* | — | SPTrans GTFS portal | `dados/bruto/gtfs/google_transit_YYYYMM.zip` |
| B0.4 | *(manual)* | — | IBGE census, GeoSampa zone table | `dados/bruto/censo/BR_setores_CD2022.zip`, `dados/bruto/tabela_regioes_sp.xlsx` |
| B1 | `GTFS-2-Concatena dados linhas - histórico SPTrans.ipynb` | `02_construcao_base/03_gtfs_historico.ipynb` | `dados/bruto/gtfs/*.zip` | `dados/intermediario/{agency,calendar,fare_attributes,fare_rules,frequencies,routes,shapes,stop_times,stops,trips}_historico.parquet`; then cleaned `routes_historico`, `trips_historico` |
| B2 | `PASSAGEIROS-2-Concatena dados.ipynb` | `02_construcao_base/04_passageiros_consolidar.ipynb` | `dados/bruto/passageiros/<year>/*.xls` | `dados/intermediario/passageiros/*.parquet`; `dados/intermediario/passageiros_unificado.parquet` |
| B3 | `CATEGORIZAÇÃO-PARADAS.ipynb` | `02_construcao_base/05_paradas_categorizar.ipynb` | B1 `dados/intermediario/stops_historico.parquet`; `dados/bruto/censo/BR_setores_CD2022.zip`; `dados/bruto/tabela_regioes_sp.xlsx`; 4 station GeoJSONs | `dados/intermediario/setores_censitarios_2022.parquet`, `dados/intermediario/estacoes_metro_e_trem.parquet`, `dados/processado/stops_historico_categorizado.parquet` |
| B4 | `CATEGORIZA_ROTAS.ipynb` | `02_construcao_base/06_rotas_categorizar.ipynb` | B1 routes/trips/stop_times/frequencies; B3 `dados/processado/stops_historico_categorizado.parquet` | `dados/processado/rotas_historico_categorizado.parquet`, `dados/processado/frequencies_historico_categorizado.parquet`, `dados/processado/frequencies_horario_operacao_historico.parquet`, `dados/processado/trips_more_recent.parquet` |
| B5 | `METRICAS.ipynb` | `02_construcao_base/07_metricas.ipynb` | B1 trips/routes; B2 `dados/intermediario/passageiros_unificado.parquet`; B4 `rotas_historico_categorizado`, `frequencies_horario_operacao_historico` | `dados/processado/routes_dist_km_historico.parquet`, `dados/processado/routes_dist_km_percorridos_historico.parquet`, `dados/processado/passageiros_historico_pivot.parquet`, `dados/processado/passageiros_historico_frequencia_ideal.parquet` |
| B6 | `cria_grafo.ipynb` | `02_construcao_base/08_grafo_metricas.ipynb` | `dados/bruto/gtfs/*.zip` | `dados/saida/grafo/metricas_paradas/metricas_YYYYMM.parquet`, `dados/saida/grafo/grafos/grafo_YYYYMM.pkl` |
| B7 | `CRIACAO_GRAFO_html.IPYNB` | `04_visualizacao/18_mapas_rotas.ipynb` | B1–B5 parquet + census + fare tables | `dados/saida/plots_rotas_mais_recente/rota_{id}_com_gdf.html`, `dados/saida/plots_rotas_historico/rota_{id}_historico.html` (+ optional `.png`) |

Notes:

- **B6 is an optional branch.** It costs the most (123 feeds × centrality) and is only needed for the graph chapter/analysis. It does not feed the dashboard.
- **B7 is labeled "visualization" but is part of the dashboard build**, because the app embeds its HTML maps in iframes.
- `CATEGORIZA_ROTAS` cell 1 reads `passageiros_unificado` without assigning it; that read is dead. B4 does not truly depend on B2.
- `GTFS-1-Concatena dados linhas.ipynb` is **legacy**: it reads the missing `dados/linhas/*.txt` and writes `rotas.parquet` / `viagens.parquet`. Only two old analyses read those. Do not include it in the current build; point those analyses at the historical files or archive them.

### 3.2 Build dependency graph

```mermaid
flowchart TD
  subgraph raw["B0 raw inputs"]
    R1["GeoSampa WFS"] --> R1o["station + terminal GeoJSON"]
    R2["SPTrans pages"] --> R2o["XLS 2015-2025"]
    R3["GTFS zips<br/>201501-202503"]
    R4["Census + zone table"]
  end

  subgraph build["B1-B6 database build"]
    R3 --> B1["B1 gtfs_historico"]
    B1 --> B3["B3 paradas_categorizar"]
    R1o --> B3
    R4 --> B3
    B1 --> B4["B4 rotas_categorizar"]
    B3 --> B4
    R2o --> B2["B2 passageiros_consolidar"]
    B2 --> B5["B5 metricas"]
    B1 --> B5
    B4 --> B5
    R3 --> B6["B6 grafo_metricas"]
  end

  subgraph delivery["B7 + dashboard"]
    B1 --> B7["B7 mapas_rotas"]
    B2 --> B7
    B3 --> B7
    B4 --> B7
    B5 --> B7
    B4 --> D["7 dashboard parquet"]
    B5 --> D
    B7 --> APP["Dash app"]
    D --> APP
    B6 --> AN["graph analysis"]
  end
```

### 3.3 Analysis and documentation notebooks (not required to build)

| Notebook | Target | Reads | Writes |
|---|---|---|---|
| `ANALISE-DESCRITIVA.ipynb` | `03_analise/09_descritiva.ipynb` | `rotaaas_historico` *(typo)*, `viagens_historico`, `paradas.parquet` *(missing)*, `estacoes_metro_e_trem` | — |
| `ANALISE-EXPLORATÓRIA-Exploração inicial dados - incosistências.ipynb` | `03_analise/10_exploratoria.ipynb` | `passageiros_unificado`, `rotaaas_historico` *(typo)*, `viagens_historico` | Venn PNG |
| `ANALISE-EXPLORATÓRIA 2 - Histórico - Exploração inicial dados - incosistências - Copia.ipynb` | `arquivo/` | same legacy files | duplicate Venn PNG |
| `ANALISE-ESTATISTICA-analise_inicial.ipynb` | `03_analise/11_estatistica.ipynb` | `passageiros_unificado`, legacy `rotas.parquet`, `viagens.parquet` | — |
| `DESCRICAO-FINAL-BASES.ipynb` | `03_analise/12_descricao_bases.ipynb` | processed parquet + raw GeoJSON/census | — |
| `Analises/Analises dados/métricas gerais das rotas e paradas ao longo do tempo.ipynb` | `03_analise/13_rotas_paradas_tempo.ipynb` | `trips_historico`, `stops_historico_categorizado`, `passageiros_unificado` | figures |
| `Analises/Analises dados/métricas do grafo.ipynb` | `03_analise/14_metricas_grafo.ipynb` | `analises_grafo/metricas_paradas/*.parquet`, `trips/stops/passageiros` | figures |
| `Analises/Analises dados/métricas rotas.ipynb` | `03_analise/15_metricas_rotas.ipynb` | `rotas_historico_categorizado`, `frequencies_historico_categorizado`, `routes_dist_km_percorridos_historico`, `passageiros_unificado` | figures |
| `Analises/Analises dados/analises pontuais.ipynb` | `03_analise/16_analises_pontuais.ipynb` | `estacoes_metro_e_trem`, `passageiros_unificado`, `rotas_historico_categorizado`, `routes_dist_km_percorridos_historico`, `stops_historico_categorizado`, `trips_historico` | distance PNG |
| `Analises/Impacto Vila Sônia/Impacto Est Vila Sonia.ipynb` | `03_analise/17_impacto_vila_sonia.ipynb` | `estacoes_metro_e_trem`, `frequencies_historico`, `passageiros_unificado`, `rotas_historico_categorizado`, `routes_dist_km_historico`, `routes_dist_km_percorridos_historico`, `stop_times_historico`, `stops_historico_categorizado`, `tabela_regioes_sp.xlsx`, `trips_historico` | 3 PNGs |

`ANALISE-EXPLORATÓRIA 2 - Histórico - Exploração inicial dados - incosistências - Copia.ipynb` is a duplicate of the non-copy notebook with legacy inputs. Archive it.

## 4. Dashboard contract

Both app variants are the same program; the hosted variant only replaces local paths with Hugging Face URLs.
`python_dashboard/dashboard_local.py` loads exactly:

| File loaded | Produced by | Used for |
|---|---|---|
| `passageiros_historico_pivot.parquet` | B5 | passenger time series / heatmap |
| `rotas_historico_categorizado.parquet` | B4 | route metadata table |
| `routes_dist_km_historico.parquet` | B5 | distance chart |
| `routes_dist_km_percorridos_historico.parquet` | B5 | distance chart |
| `frequencies_historico_categorizado.parquet` | B4 | frequency table |
| `passageiros_historico_frequencia_ideal.parquet` | B5 | ideal-frequency chart |
| `trips_more_recent.parquet` | B4 | stop list of the selected route |
| `plots_rotas_mais_recente/rota_{id}_com_gdf.html` | B7 | recent-route iframe |
| `plots_rotas_historico/rota_{id}_historico.html` | B7 | route-history iframe |

Minimum build for the dashboard: **B1 → B2 → B3 → B4 → B5 → B7**, for one route set (B7 may be filtered to a subset while developing).
`B6` is not needed by the dashboard.

Consolidate the two app files into one `python_dashboard/dashboard.py`:
`DATA_SOURCE=local` (default) or `remote` (Hugging Face base URL); `debug` from env.

## 5. Target layout

```
.
├── README.md
├── requirements.txt
├── .gitignore
├── src/
│   └── tcc_transporte/
│       ├── paths.py           # all data roots; no hardcoded "dados\..."
│       ├── ingest.py          # WFS + XLS downloaders
│       ├── gtfs.py            # historical feed concat + service map
│       ├── passageiros.py     # XLS parsing + column renaming
│       ├── geo.py             # census/spatial joins, nearest station
│       ├── categorize.py      # route/stop categories
│       ├── metrics.py         # distances, pivot, ideal frequency
│       └── graph.py           # peartree metrics + attacks
├── notebooks/
│   ├── 01_ingestao/           # B0.1, B0.2 (+ notes for manual B0.3/B0.4)
│   ├── 02_construcao_base/    # B1 .. B6
│   ├── 03_analise/            # read-only analyses
│   └── 04_visualizacao/       # B7 + thesis figures
├── python_dashboard/
│   ├── dashboard_local.py
│   └── dashboard_hosted.py
├── dados/                     # gitignored
│   ├── bruto/                 # GTFS zips, XLS, GeoJSON, census, zone table
│   ├── intermediario/         # per-source parquet
│   ├── processado/            # unified/categorized/metrics
│   └── saida/                 # HTML maps, figures, graph pickles/metrics
├── tese/                      # current "Tese em latex", without build files
├── apresentacao/              # slides, video, "Animação diagrama" app
└── arquivo/                   # duplicates and legacy notebooks
```

### 5.1 Data mapping

| Current | Target |
|---|---|
| `dados/GTFS/` | `dados/bruto/gtfs/` |
| `dados/GTFS_202503/` | `dados/bruto/gtfs_recente/` |
| `dados/passageiros/<year>/` | `dados/bruto/passageiros/<year>/` |
| `dados/GEOSAMPA-MAPA-TREM-E-METRO-SP/` | `dados/bruto/geosampa/` |
| `dados/POPULAÇÃO-CENSO-2022-IBGE/` | `dados/bruto/censo/` |
| `dados/tabela_regioes_sp.xlsx` | `dados/bruto/tabela_regioes_sp.xlsx` |
| `dados/passageiros_parquet/` | `dados/intermediario/passageiros/` |
| `*_historico.parquet`, `passageiros_unificado.parquet`, `estacoes_metro_e_trem.parquet`, `setores_censitarios_2022.parquet` | `dados/intermediario/` |
| `*_categorizado.parquet`, `frequencies_horario_operacao_historico.parquet`, `routes_dist_km*`, `passageiros_historico_pivot.parquet`, `passageiros_historico_frequencia_ideal.parquet`, `trips_more_recent.parquet` | `dados/processado/` |
| `dados/analises_grafo/` | `dados/saida/grafo/` |
| `dados/plots_rotas_historico/`, `dados/plots_rotas_mais_recente/`, `dados/plots_grafos/`, `dados/media/` | `dados/saida/` |

## 6. Known issues to fix during the move

1. **Stale filenames**
   - `rotaaas_historico.parquet` (typo) in `ANALISE-DESCRITIVA`, `ANALISE-EXPLORATÓRIA`, `DESCRICAO-FINAL-BASES` → `routes_historico.parquet`.
   - `paradas.parquet` in `ANALISE-DESCRITIVA` does not exist → `stops_historico_categorizado.parquet`.
   - `BR_bairros_CD2022.zip` in `DESCRICAO-FINAL-BASES` does not exist → either fetch it or use `BR_setores_CD2022.zip`.
2. **Legacy single-feed path**
   - `GTFS-1` needs `dados/linhas/`, which is absent; its `rotas.parquet`/`viagens.parquet` are read only by two old analyses. Archive or repoint to `stops/routes/trips_historico`.
3. **Duplicates**
   - `ANALISE-EXPLORATÓRIA 2 ... - Copia.ipynb` → `arquivo/`.
   - `app_rotas.py` and `app_rotas arquivos_hospedados.py` differ only in data source and `debug` → one app.
4. **Data in git**
   - `git rm --cached` the 130 `dados/*` files and `chromedriver.exe`.
   - Optionally shrink history with `git filter-repo`/BFG (destructive; confirm first).
5. **Read-only data dir**
   - `dados/` must be made writable before renames.
6. **Incomplete dependencies**
   - `requirements.txt` lists 4 packages; actual imports include
     `geopandas, shapely, scipy, geopy, selenium, beautifulsoup4, requests, openpyxl, xlrd,
     matplotlib, seaborn, networkx, peartree, wordcloud, plotly, dash, pandas, pyarrow, numpy`.
7. **Large notebook**
   - `CRIACAO_GRAFO_html.IPYNB` is 17 MB with embedded outputs; strip outputs before committing.
8. **Hardcoded paths**
   - Replace `r"dados\..."` and `../../dados` with `paths.*` constants.
9. **Secrets**
   - `apresentacao/.../Animação diagrama/.env.local` holds a Gemini key; keep it untracked.
10. **Thesis rename**
    - Commit `Tese em latex/` as the renamed tracked directory, and ignore LaTeX build artifacts.
11. **Notebook logic follow-ups** (left unchanged to preserve current outputs)
    - `11_estatistica.ipynb`: year filter includes `2027`, likely a typo for `2017`.
    - `15_metricas_rotas.ipynb`: `DataFrame.pivot(values=..., columns='year')` without `index` may fail on current pandas; consider `pivot_table`.
    - `08_grafo_metricas.ipynb`: writes the literal string `'nome'` into the `data` column; likely should be the feed name.
    - `12_descricao_bases.ipynb`: needs `dados/bruto/censo/BR_bairros_CD2022.zip` (not versioned).

## 7. Migration plan

### Phase 0 — hygiene (no moves)
- Add `.gitignore` entries for `dados/`, `*.aux`, `*.log`, `*.pdf` (except final), `*.fls`,
  `*.fdb_latexmk`, `*.synctex.gz`, `*.toc`, `*.bcf`, `*.run.xml`, `__pycache__/`, `.ipynb_checkpoints/`.
- `git rm --cached chromedriver.exe` and the tracked `dados/` files.
- Complete `requirements.txt`.
- Strip notebook outputs.
- Add `src/tcc_transporte/paths.py`.

### Phase 1 — notebooks
- Create `notebooks/{01_ingestao,02_construcao_base,03_analise,04_visualizacao}`.
- `git mv` the 20 notebooks into the target names from §3.
- Replace hardcoded paths with `paths.*`.
- Fix the stale filenames from §6.1.
- Archive the duplicate notebook and legacy `GTFS-1`.

### Phase 2 — data
- Clear the read-only attribute on `dados/`.
- Create `dados/{bruto,intermediario,processado,saida}`.
- Move per §5.1 (same volume → rename).
- Update only `paths.py`.

### Phase 3 — delivery
- Merge the two Dash apps into `python_dashboard/dashboard.py`.
- `git mv "Tese em latex" tese`; move presentation assets to `apresentacao/`.
- Keep the animation app as `apresentacao/animacao/`.

### Phase 4 — documentation
- README with the pipeline order and the B0–B7 table.
- Optional `Makefile`: `make bib`, `make base`, `make grafo`, `make mapas`, `make dashboard`.
- Record expected outputs and date ranges for each build step.

## 8. Verification

For each build step, assert:

- output files exist and are non-empty;
- parquet row counts > 0;
- `data_referencia` range matches the input zips / XLS range;
- `route_id` join coverage between `passageiros_unificado` and `routes_historico`;
- the dashboard starts and renders one route (`477P10`) with both iframes present.

Do not run the full 123-feed graph build during ordinary development; use `GTFS_202503` for one-feed smoke tests.
