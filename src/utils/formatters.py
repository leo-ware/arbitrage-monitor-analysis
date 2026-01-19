import polars as pl


def df_to_agent_string(df: pl.DataFrame, format: str = "markdown") -> str:
    """
    Convert Polars DataFrame to string for LLM agent consumption.

    Args:
        df: Polars DataFrame
        format: "markdown", "csv", "json", or "plain"

    Returns:
        String representation of the DataFrame
    """
    if format == "markdown":
        cols = df.columns
        header = "| " + " | ".join(cols) + " |"
        separator = "|" + "|".join(["---" for _ in cols]) + "|"
        rows = []
        for row in df.iter_rows():
            rows.append("| " + " | ".join(str(val) for val in row) + " |")
        return "\n".join([header, separator] + rows)
    elif format == "csv":
        return df.write_csv()
    elif format == "json":
        return df.write_json()
    elif format == "plain":
        return str(df)
    else:
        raise ValueError(f"Unknown format: {format}")
