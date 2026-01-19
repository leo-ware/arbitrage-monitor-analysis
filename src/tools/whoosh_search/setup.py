from datetime import datetime

import polars as pl
from tqdm import tqdm
from whoosh.analysis import StemmingAnalyzer
from whoosh.fields import DATETIME, ID, TEXT, Schema
from whoosh.index import create_in

sna = StemmingAnalyzer()
schema = Schema(
    id=ID(stored=True),
    title=TEXT(stored=True, analyzer=sna),
    description=TEXT(analyzer=sna),
    rules_text=TEXT(analyzer=sna),
    close_time=DATETIME,
)


def create_whoosh_index():
    ix = create_in("indexdir", schema)

    writer = ix.writer()

    data_path = "/Users/leoware/Documents/projects/arbitrage-finder/data/december_31_markets_sample.json"
    df = pl.read_json(data_path)

    for row in tqdm(df.iter_rows(named=True)):
        close_time_val = row.get("close_time")
        if isinstance(close_time_val, str):
            try:
                close_time_val = datetime.fromisoformat(
                    close_time_val.replace("Z", "+00:00")
                )
            except ValueError:
                close_time_val = None

        writer.add_document(
            id=str(row.get("id", "")),
            title=row.get("title", "") or "",
            description=row.get("description", "") or "",
            rules_text=row.get("rules_text", "") or "",
            close_time=close_time_val,
        )

    writer.commit()
