"""`contextly` command-line tool. Content commands arrive in M1."""

import typer

cli = typer.Typer(help="Contextly command-line tools.", no_args_is_help=True)
content = typer.Typer(help="Check and import question content.", no_args_is_help=True)
cli.add_typer(content, name="content")


@cli.command()
def version() -> None:
    """Print the backend version."""
    typer.echo("contextly 0.1.0")


def main() -> None:
    cli()


if __name__ == "__main__":
    main()
