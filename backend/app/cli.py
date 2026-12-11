"""`contextly` command-line tool."""

import asyncio
from pathlib import Path
from typing import Annotated

import typer

from app.content.checker import CheckResult, check_bank, format_report
from app.content.importer import ImportBlockedError, ImportReport, import_bank
from app.core.paths import CONTENT_DIR

cli = typer.Typer(help="Contextly command-line tools.", no_args_is_help=True)
content = typer.Typer(help="Check and import question content.", no_args_is_help=True)
cli.add_typer(content, name="content")

DirOption = Annotated[
    Path, typer.Option("--dir", help="Content root (holds one folder per language).")
]


@cli.command()
def version() -> None:
    """Print the backend version."""
    typer.echo("contextly 0.1.0")


@content.command("check")
def content_check(
    directory: DirOption = CONTENT_DIR,
    strict: Annotated[bool, typer.Option(help="Treat warnings as errors.")] = False,
) -> None:
    """Check every content file against the option and plain-English rules."""
    result = check_bank(directory)
    typer.echo(format_report(result))
    if result.errors or (strict and result.warnings):
        raise typer.Exit(code=1)


@content.command("import")
def content_import(
    directory: DirOption = CONTENT_DIR,
    database_url: Annotated[
        str | None, typer.Option(help="Defaults to DATABASE_URL from .env.")
    ] = None,
) -> None:
    """Check, then load the content into the database (safe to run again)."""
    result = check_bank(directory)
    if result.errors:
        typer.echo(format_report(result))
        raise typer.Exit(code=1)
    try:
        report = asyncio.run(_import(result, database_url))
    except ImportBlockedError as exc:
        typer.secho(f"Import stopped: {exc}", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1) from exc
    typer.echo(str(report))


async def _import(result: CheckResult, database_url: str | None) -> ImportReport:
    from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

    from app.core.config import async_database_url, get_settings

    url = async_database_url(database_url) if database_url else get_settings().database_url
    engine = create_async_engine(url)
    try:
        session_factory = async_sessionmaker(engine, expire_on_commit=False)
        async with session_factory() as session, session.begin():
            return await import_bank(session, result)
    finally:
        await engine.dispose()


def main() -> None:
    cli()


if __name__ == "__main__":
    main()
