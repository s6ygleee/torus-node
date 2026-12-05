"""Static, version-addressable release histories shared by the registry and updates."""
import datetime as dt
import html
import re
import unicodedata


def esc(value):
    return html.escape(str(value), quote=True)


def title_stem(title, version):
    if version:
        title = re.sub(r"\s+\(v" + re.escape(str(version)) + r"\)$", "", title, flags=re.I)
    return " ".join(title.split())


def byline(authors):
    return tuple("Youngik (Tom) Lee" if name == "Lee, Youngik (Tom)" else name.strip()
                 for name in authors)


def timestamp(value):
    if "T" in value:
        instant = dt.datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(dt.timezone.utc)
        label = instant.strftime("%d %b %Y, %H:%M UTC")
    else:
        label = dt.date.fromisoformat(value).strftime("%d %b %Y")
    return f'<time datetime="{esc(value)}">{label.lstrip("0")}</time>'


def render_row(record, *, shared_review):
    number = "v" + str(record["version"]) if record.get("version") else "First deposit"
    label = esc(record.get("doi") or "Open record")
    source = f'<a href="{esc(record["url"])}">{label}</a>'
    alias = record.get("legacy_id")
    anchor = f'<span id="{esc(alias)}"></span>' if alias else ""
    current = ' <small>Current</small>' if record.get("current") else ""
    details = []
    if record.get("submitted_date"):
        details.append("Submitted " + timestamp(record["submitted_date"]))
    if record.get("release_url"):
        details.append(f'<a href="{esc(record["release_url"])}">GitHub release {esc(number)}</a>')
    if record.get("note"):
        details.append(esc(record["note"]))
    if shared_review is None and "peer_reviewed" in record:
        details.append("Peer reviewed" if record["peer_reviewed"] else "Not peer reviewed")
    extras = '<small class="release-extra">' + " · ".join(details) + "</small>" if details else ""
    return (f'<tr id="{esc(record["id"])}"><th scope="row">{anchor}{esc(number)}{current}</th>'
            f'<td>{timestamp(record["published_at"])}</td><td>{source}{extras}</td></tr>')


def work_cards(records, *, fallback_title, label, primary=False, family_url=None):
    # Callers pass a single curated series or DOI family.
    groups = {}
    for record in sorted(records, key=lambda r: r["published_at"], reverse=True):
        title = title_stem(record.get("title") or fallback_title, record.get("version"))
        key = (unicodedata.normalize("NFKC", title).casefold(), byline(record["authors"]), record["venue"])
        groups.setdefault(key, (title, []))[1].append(record)
    cards = []
    for (_, authors, venue), (title, versions) in groups.items():
        archive = f' · <a href="{esc(family_url)}">All versions on Zenodo</a>' if family_url else ""
        review_states = {v.get("peer_reviewed") for v in versions}
        shared_review = review_states.pop() if len(review_states) == 1 else None
        review = "" if shared_review is None else (" · Peer reviewed" if shared_review else " · Not peer reviewed")
        rows = "\n".join(render_row(record, shared_review=shared_review) for record in versions)
        cards.append(f'''<article class="record-series history-card{" primary-series" if primary else ""}">
          <header class="series-header"><span class="record-type">{esc(label)}</span>
          <h3>{esc(title)}</h3><p>{esc(", ".join(authors))} · {esc(venue)}{review}{archive}</p></header>
          <table class="release-history" aria-label="{esc(title)} version history">
          <thead><tr><th scope="col">Version</th><th scope="col">Published</th><th scope="col">Record</th></tr></thead>
          <tbody>{rows}</tbody></table></article>''')
    return "\n".join(cards)
