"""Command-line interface for infographic-gen."""

import typer
from rich.console import Console

from .models import FactBundle, OutputFormat
from .renderers.composite_renderer import CompositeRenderer
from .themes import ThemeManager

app = typer.Typer(
    name="infographic-gen",
    help="Professional infographic generation from structured facts",
    no_args_is_help=True,
    add_completion=False,
)

console = Console()


@app.command()
def render(
    facts: Path = typer.Argument(
        ..., help="Path to facts file (YAML/JSON)", exists=True, readable=True
    ),
    template: Optional[str] = typer.Option(
        None, "--template", "-t", help="Template name to use"
    ),
    output: Path = typer.Option(
        None, "--output", "-o", help="Output file path (PNG, SVG, PDF)"
    ),
    format: OutputFormat = typer.Option(
        OutputFormat.PNG, "--format", "-f", help="Output format"
    ),
    theme: str = typer.Option(
        "default", "--theme", help="Theme name (default, dark, corporate, minimal)"
    ),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Verbose output"),
) -> None:
    """Render a static infographic from facts."""
    console.print(f"[dim]Loading facts from {facts}[/dim]")
    # TODO: Implement render logic
    console.print("[yellow]Not implemented yet[/yellow]")
    raise typer.Exit(1)


@app.command()
def animate(
    facts: Path = typer.Argument(
        ..., help="Path to facts file (YAML/JSON)", exists=True, readable=True
    ),
    scene: Optional[str] = typer.Option(
        None, "--scene", "-s", help="Scene name to animate"
    ),
    output: Path = typer.Option(
        None, "--output", "-o", help="Output video file (MP4, GIF)"
    ),
    fps: int = typer.Option(30, "--fps", help="Frames per second"),
    duration: float = typer.Option(10.0, "--duration", help="Duration in seconds"),
    quality: str = typer.Option(
        "medium", "--quality", "-q", help="Quality: low, medium, high"
    ),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Verbose output"),
) -> None:
    """Create an animated infographic."""
    console.print(f"[dim]Loading facts from {facts}[/dim]")
    # TODO: Implement animation logic
    console.print("[yellow]Not implemented yet[/yellow]")
    raise typer.Exit(1)


@app.command()
def preview(
    facts: Path = typer.Argument(
        ..., help="Path to facts file (YAML/JSON)", exists=True, readable=True
    ),
    template: Optional[str] = typer.Option(
        None, "--template", "-t", help="Template name to use"
    ),
    theme: str = typer.Option(
        "default", "--theme", help="Theme name (default, dark, corporate, minimal)"
    ),
) -> None:
    """Preview infographic in terminal (Rich + SVG)."""
    console.print(f"[dim]Loading facts from {facts}[/dim]")
    # TODO: Implement preview logic
    console.print("[yellow]Not implemented yet[/yellow]")
    raise typer.Exit(1)


@app.command()
def validate(
    facts: Path = typer.Argument(
        ..., help="Path to facts file (YAML/JSON)", exists=True, readable=True
    ),
) -> None:
    """Validate facts file against schema."""
    console.print(f"[dim]Validating facts from {facts}[/dim]")
    # TODO: Implement validation logic
    console.print("[yellow]Not implemented yet[/yellow]")
    raise typer.Exit(1)


if __name__ == "__main__":
    app()