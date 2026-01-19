# %%
import whoosh.index as index
from pydantic import BaseModel
from whoosh.qparser import OrGroup, QueryParser


class SearchHitDocument(BaseModel):
    title: str
    description: str
    rules_text: str


class SearchHit(BaseModel):
    score: float
    document: dict


def query(query_text):
    ix = index.open_dir("indexdir")

    title_parser = QueryParser("title", schema=ix.schema, group=OrGroup)  # type: ignore[arg-type]
    description_parser = QueryParser("description", schema=ix.schema, group=OrGroup)  # type: ignore[arg-type]
    rt_parser = QueryParser("rules_text", schema=ix.schema, group=OrGroup)  # type: ignore[arg-type]

    title_query = title_parser.parse(query_text)
    description_query = description_parser.parse(query_text)
    rt_query = rt_parser.parse(query_text)

    with ix.searcher() as searcher:
        title_results = searcher.search(title_query)
        description_results = searcher.search(description_query)
        rt_results = searcher.search(rt_query)

        hits = [
            {"score": hit.score, "document": hit.fields()}
            for results_obj in [title_results, description_results, rt_results]
            for hit in results_obj
        ]

    sorted_hits = list(sorted(hits, key=lambda x: x["score"], reverse=True))
    return sorted_hits
