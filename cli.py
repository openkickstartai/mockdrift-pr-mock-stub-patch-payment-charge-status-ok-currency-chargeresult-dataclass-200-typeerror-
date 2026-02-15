#!/usr/bin/env python3
"""MockDrift CLI \u2014 detect mock/stub signature drift in Python tests."""
import sys
import os
import click
from mockdrift import scan, to_json, drift_score

ICONS = {"error": "\u2717", "warning": "\u26a0", "info": "\u2139"}
COLORS = {"error": "red", "warning": "yellow", "info": "blue"}


@click.command()
@click.argument("path", default=".")
@click.option("--format", "fmt", type=click.Choice(["text", "json"]), default="text",
              help="Output format")
@click.option("--fail-on", type=click.Choice(["error", "warning", "info"]), default="error",
              help="Minimum severity to cause non-zero exit")
@click.option("--max-score", type=int, default=None,
              help="Fail if drift score exceeds this threshold")
def main(path: str, fmt: str, fail_on: str, max_score: int):
    """Scan Python test files for mock/stub signature drift."""
    project_root = os.path.abspath(path if os.path.isdir(path) else os.path.dirname(path) or ".")
    if project_root not in sys.path:
        sys.path.insert(0, project_root)
    drifts = scan(path)
    if fmt == "json":
        click.echo(to_json(drifts))
    else:
        if not drifts:
            click.secho("\u2713 No mock drift detected!", fg="green", bold=True)
            sys.exit(0)
        click.secho(f"\n\U0001f50d MockDrift \u2014 {len(drifts)} issue(s)\n", bold=True)
        for d in drifts:
            click.secho(f"  {ICONS.get(d.severity, '?')} [{d.severity.upper()}] {d.file}:{d.line}",
                        fg=COLORS.get(d.severity, "white"), bold=True)
            click.echo(f"    Target: {d.target}")
            click.echo(f"    {d.message}\n")
        score = drift_score(drifts)
        errs = sum(1 for d in drifts if d.severity == "error")
        warns = sum(1 for d in drifts if d.severity == "warning")
        click.secho(f"  Drift Score: {score} | {errs} error(s), {warns} warning(s)\n",
                    fg="red" if errs else "yellow", bold=True)
    rank = {"info": 0, "warning": 1, "error": 2}
    fail = any(rank.get(d.severity, 0) >= rank[fail_on] for d in drifts)
    if max_score is not None and drift_score(drifts) > max_score:
        fail = True
    sys.exit(1 if fail else 0)


if __name__ == "__main__":
    main()
