import csv
from datetime import datetime
from pathlib import Path

import pandas as pd
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.etl_run import EtlRun
from app.models.stock import Stock


DATA_DIR = Path("data")
UPLOAD_DIR = DATA_DIR / "uploads"
SAMPLE_DIR = DATA_DIR / "sample" / "data_upload.csv"


def extract_csv(path: Path):
    with path.open(encoding='utf-8') as f:

        return list(csv.DictReader(f)) # превращает csv в список словарей


def parse_int_data(v):
    s = str(v).strip() if v is not None else ''
    if not s.isdigit():

        return None

    if int(s) >= 0:

        return int(s)

    return None


def transform_dataframe(row: pd.DataFrame):
    df = row.copy()
    df['ticker'] = df['ticker'].astype(str).str.strip().str.upper()

    df['name'] = df['name'].astype(str).str.strip().str.upper()

    df['price'] = pd.to_numeric(df['price'], errors='coerce')

    df['volume'] = pd.Series([parse_int_data(v) for v in df['volume']])

    valid = (
            df['ticker'].ne("") & df['ticker'].ne("NAN") &
            df['name'].ne("") &
            df['price'].notna() & (df['price'] >= 0) &
            df['volume'].notna()
    )
    rejected = df[~valid]
    ok = df[valid]

    clean = ok.groupby('ticker', as_index=False).agg({
        'name': 'first',
        'price': 'max',
        'volume': 'max'
    })

    return clean, rejected


def load_stocks(db: Session, stocks: pd.DataFrame, user_id: int):
    existing = {n.strip().upper for n in db.scalars(select(Stock.name))} # имена акций, которые есть в бд
    new = stocks[~stocks['name'].isin(existing)] # берём те, которых нет в базе

    db.add_all(
        [
            Stock(
                ticker=row.ticker,
                name=row.name,
                price=float(row.price),
                volume=int(row.volume),
                updated_by_id=user_id,
            )
            for row in new.itertuples(index=False)
        ]
    )
    db.commit()

    return len(new)


# создает запись в таблице etl_run со статусом running (по умолчанию), чтобы зафиксировать начало работы
def create_run(db: Session, mode: str, path: Path, user_id: int):
    run = EtlRun(mode=mode, started_by_id=user_id, source_name=path)
    db.add(run)
    db.commit()

    return run


def fail_run(db: Session, run: EtlRun, error: Exception):
    db.rollback() # откатывает все изменения, которые не успели сохраниться
    run.error = str(error)
    run.status = "failed"
    run.finished_at = datetime.now()
    db.commit()


def finish_run(
    db: Session,
    run: EtlRun,
    extracted: pd.DataFrame,
    rejected: pd.DataFrame,
):
    run.finished_at = datetime.now()
    run.status = "finished"
    run.rows_extracted = extracted
    run.rows_rejected = rejected
    db.commit()


# соединяет всё воедино
def run_etl(db: Session, path: Path, user_id: int):
    run = create_run(db, "etl", path.name, user_id)
    try:
        rows = extract_csv(path)
        clean, rejected = transform_dataframe(
            pd.DataFrame(
                rows,
                columns=['ticker', 'name', 'price', 'volume']
            )
        )
        load_stocks(db, clean, user_id)
        finish_run(db, run, len(rows), len(rejected))
    except Exception as e:
        fail_run(db, run, e)

    return run


# список доступных для etl файлов
def list_source():
    sources = ["sample"]
    if UPLOAD_DIR.exists():
        sources += sorted(p.name for p in UPLOAD_DIR.iterdir() if p.is_file())

    return sources


# поиск файла
def resolve_source(name: str):
    if name:
        candidate = UPLOAD_DIR / Path(name).name
        if candidate.exists():

            return candidate

    return SAMPLE_DIR