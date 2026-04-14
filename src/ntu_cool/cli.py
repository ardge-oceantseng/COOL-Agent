import sys

import click

from ntu_cool import __version__
from ntu_cool.errors import (
    NtuCoolError,
    PermissionDeniedError,
    RateLimitError,
    SessionExpiredError,
)
from ntu_cool.session import NoSessionError


class _Group(click.Group):
    def invoke(self, ctx: click.Context):
        try:
            return super().invoke(ctx)
        except (SessionExpiredError, NoSessionError) as exc:
            click.echo(f"Session expired: {exc}. Run: ntu-cool setup", err=True)
            sys.exit(2)
        except PermissionDeniedError as exc:
            click.echo(
                f"Not authorized: {exc}. The instructor likely hides this tab "
                "from students.",
                err=True,
            )
            sys.exit(8)
        except RateLimitError as exc:
            click.echo(f"Rate limited: {exc}", err=True)
            sys.exit(6)
        except NtuCoolError as exc:
            click.echo(f"Error: {exc}", err=True)
            sys.exit(1)


@click.group(cls=_Group)
@click.version_option(__version__)
def cli() -> None:
    """Query NTU COOL from the command line."""


@cli.command()
def setup() -> None:
    """Capture NTU COOL session via headed browser login."""
    from ntu_cool import auth

    auth.setup()


@cli.command()
@click.option("--json", "as_json", is_flag=True)
def starred(as_json: bool) -> None:
    """List starred courses."""
    from ntu_cool.commands import starred as cmd

    cmd.run(as_json)


@cli.command()
@click.option("--days", default=3, type=int)
@click.option("--json", "as_json", is_flag=True)
def todo(days: int, as_json: bool) -> None:
    """List upcoming tasks for the next N days."""
    from ntu_cool.commands import todo as cmd

    cmd.run(days, as_json)


@cli.command()
@click.argument("name")
@click.option("--json", "as_json", is_flag=True)
@click.option("--limit", default=5, type=int, help="Number of recent announcements to fetch.")
def course(name: str, as_json: bool, limit: int) -> None:
    """Show latest announcements and unread inbox for a course."""
    from ntu_cool.commands import course as cmd

    cmd.run(name, as_json, limit=limit)


@cli.command()
@click.argument("name")
@click.option("--json", "as_json", is_flag=True)
def assignments(name: str, as_json: bool) -> None:
    """List all assignments for a course, including drafts and past due."""
    from ntu_cool.commands import assignments as cmd

    cmd.run(name, as_json)


@cli.command()
@click.argument("name")
@click.option("--json", "as_json", is_flag=True)
def files(name: str, as_json: bool) -> None:
    """List all files uploaded to a course, most-recent first."""
    from ntu_cool.commands import files as cmd

    cmd.run(name, as_json)


@cli.command()
@click.argument("name")
@click.option("--week", default=1, type=int)
@click.option("--json", "as_json", is_flag=True)
def prep(name: str, week: int, as_json: bool) -> None:
    """Dump structured data for pre-class prep."""
    from ntu_cool.commands import prep as cmd

    cmd.run(name, week, as_json)


@cli.command()
def reset() -> None:
    """Clear stored session and cache."""
    from ntu_cool.commands import admin

    admin.reset()


@cli.command()
def whoami() -> None:
    """Print current logged-in user."""
    from ntu_cool.commands import admin

    admin.whoami()
