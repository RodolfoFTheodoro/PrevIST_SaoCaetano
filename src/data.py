from pathlib import Path
from urllib.parse import urlparse

import pandas as pd
import requests


def load_csv_source(url_or_path: str) -> pd.DataFrame:
    parsed = urlparse(url_or_path)
    if parsed.scheme in ("http", "https"):
        response = requests.get(url_or_path, timeout=30)
        response.raise_for_status()
        return pd.read_csv(pd.io.common.BytesIO(response.content), sep=None, engine="python")
    path = Path(url_or_path)
    if not path.exists():
        raise FileNotFoundError(path)
    return pd.read_csv(path, sep=None, engine="python")
