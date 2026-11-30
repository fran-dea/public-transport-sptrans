"""Central path resolution for the thesis project.

All data lives under ``dados/`` and is split into four stages:

- ``bruto``: downloaded inputs (GTFS zips, XLS, GeoJSON, census, zone table)
- ``intermediario``: per-source parquet
- ``processado``: unified/categorized/metric tables
- ``saida``: generated maps, graph pickles/metrics, figures

Use these constants instead of hardcoding ``dados/...`` in notebooks.
"""

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]

DADOS = REPO_ROOT / "dados"
BRUTO = DADOS / "bruto"
INTERMEDIARIO = DADOS / "intermediario"
PROCESSADO = DADOS / "processado"
SAIDA = DADOS / "saida"

# Raw inputs
GTFS = BRUTO / "gtfs"
GTFS_RECENTE = BRUTO / "gtfs_recente"
PASSAGEIROS_BRUTO = BRUTO / "passageiros"
GEOSAMPA = BRUTO / "geosampa"
CENSO = BRUTO / "censo"

# Intermediate outputs
PASSAGEIROS_PARQUET = INTERMEDIARIO / "passageiros"

# Generated outputs
GRAFO = SAIDA / "grafo"
MAPAS_HISTORICO = SAIDA / "plots_rotas_historico"
MAPAS_RECENTE = SAIDA / "plots_rotas_mais_recente"


def ensure(*paths: Path) -> None:
    """Create directories if they do not exist."""
    for path in paths:
        path.mkdir(parents=True, exist_ok=True)


def require(path: Path) -> Path:
    """Return ``path`` or raise a clear error when an input is missing."""
    if not path.exists():
        raise FileNotFoundError(f"missing input: {path}")
    return path
