"""The row that is always there: place, model, context and limits."""
from hud.layout import Part, Tone, size, span
from hud.reading import Context, Limit, Moment, Percent, Reading, Tokens
from notice import clean
from repository import git

CARE, ALARM = Percent(70), Percent(90)


def always(now: Reading, time: Moment) -> list[Part]:
    parts = [Part(place(now), Tone.NAME), Part(clean(f"{now.model} {now.effort}"))]
    if now.context:
        parts.append(Part(context(now.context, now.compacts_at), tone(now.context.share)))
    if now.five_hours:
        parts.append(Part(f"5h {now.five_hours.used:.0f}% resets {span(now.five_hours.resets - time)}", tone(now.five_hours.used)))
    if now.week:
        parts.append(Part(f"week {now.week.used:.0f}%{reset(now.week, time)}", tone(now.week.used)))
    if not now.five_hours and not now.week and now.cost:
        parts.append(Part(f"${now.cost:.2f}"))
    return parts


def place(now: Reading) -> str:
    """The folder of the working tree and its branch. Without git only the current folder."""
    top = git(now.session.cwd, "rev-parse", "--show-toplevel")
    name = (top or str(now.session.cwd)).rstrip("/").rsplit("/", 1)[-1]
    return clean(f"{name} {git(now.session.cwd, 'branch', '--show-current') if top else ''}", 60)


def context(at: Context, compacts_at: Tokens | None) -> str:
    """Claude Code gives the share but not its base, so a base is named only when it explains the share."""
    base = next((w for w in (compacts_at, at.window) if w and abs(at.used * 100 / w - at.share) <= 1), None)
    return f"ctx {size(at.used)}{f'/{size(base)}' if base else ''} {at.share:.0f}%"


def reset(week: Limit, time: Moment) -> str:
    return f" resets {span(week.resets - time)}" if week.used >= CARE else ""


def tone(share: Percent) -> Tone:
    return Tone.ALARM if share >= ALARM else Tone.CARE if share >= CARE else Tone.PLAIN
