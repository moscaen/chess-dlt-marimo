import marimo

__generated_with = "0.17.7"
app = marimo.App(width="medium")


@app.cell
def _():
    import dlt
    import duckdb
    import marimo as mo
    from dlt.sources.helpers import requests

    # Create a DuckDB connection
    chess_conn = duckdb.connect("./chess_pipeline.duckdb")

    return chess_conn, dlt, mo, requests


@app.cell
def _(dlt, requests):

    # Create a dlt pipeline that will load
    # chess player data to the DuckDB destination
    pipeline = dlt.pipeline(
        pipeline_name="chess_pipeline", destination="duckdb", dataset_name="player_data"
    )

    # Grab some player data from Chess.com API
    data = []
    for player in ["magnuscarlsen", "rpragchess"]:
        response = requests.get(f"https://api.chess.com/pub/player/{player}")
        response.raise_for_status()
        data.append(response.json())

    # Extract, normalize, and load the data
    pipeline.run(data, table_name="player")
    return


@app.cell
def _(chess_conn, mo):
    _df = mo.sql(
        f"""
        SELECT verified FROM player_data.player;
        """,
        engine=chess_conn,
    )
    return


if __name__ == "__main__":
    app.run()
