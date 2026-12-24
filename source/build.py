"""Builds the website. No installs needed:  py source/build.py

Reads   source/settings.json   every fact that will change (date, links, sponsors)
        source/layout.html     header, footer and metadata shared by all pages
        source/pages/*.html    the words on each page
        source/art/*.json      artwork (made by artwork.py)
Writes  the finished .html files, sitemap.xml and robots.txt in the main folder.
"""
import html
import json
import re
from pathlib import Path
from urllib.parse import quote

SRC = Path(__file__).resolve().parent
ROOT = SRC.parent
S = json.loads((SRC / "settings.json").read_text("utf8"))
esc = lambda v: html.escape(str(v), quote=True)


def art(name, split=42, slider=False):
    """Two stacked drawings: construction lines below, finished letters above, cut at --x."""
    a = json.loads((SRC / f"art/{name}.json").read_text("utf8"))
    svg = lambda cls, body: f'<svg class="{cls}" viewBox="{a["box"]}" aria-hidden="true" focusable="false">{body}</svg>'
    ctl = ('<div class="scrub"><input id="scrub" type="range" min="0" max="100" '
           f'value="{split}" aria-label="How much of the headline is shown as a draft"><p aria-hidden="true"><span>Draft</span><span>Final</span></p></div>') if slider else ""
    return f'<div class="art art-{name}" style="--rest:{split}%"><div class="sheet">{svg("draw", a["draw"])}{svg("done", a["solid"])}<i class="cut"></i></div>{ctl}</div>'


def fact(label, value, note=""):
    v = f"<span>{esc(value)}</span>" if value else '<span class="blank">To be announced</span>'
    return f"<div><dt>{label}</dt><dd>{v}{f'<small>{note}</small>' if note else ''}</dd></div>"


def facts():
    venue = ", ".join(filter(None, (S["venueName"], S["venueAddress"])))
    reg = f'<a href="{esc(S["rsvpUrl"])}">RSVP is open</a>' if S["rsvpUrl"] else '<span class="blank">Opens soon</span>'
    return ('<dl class="facts">'
            + fact("Date", S["exactDate"] or S["monthLabel"], "" if S["exactDate"] else "The exact day is still to be announced.")
            + fact("Time", S["time"])
            + fact("Venue", venue, S["city"])
            + fact("Seats", "Up to 100", "The most our TEDx license allows in the room.")
            + fact("Format", "Live talks and TED Talks on video", "One day or less. No panels and no audience Q&amp;A.")
            + fact("Ticket price", S["ticketPrice"])
            + f"<div><dt>Registration</dt><dd>{reg}</dd></div></dl>")


def mail(subject, body=""):
    return f'mailto:{S["contactEmail"]}?subject={quote(subject)}' + (f"&body={quote(body)}" if body else "")


def rsvp():
    if S["rsvpUrl"]:
        return ('<h2>Save your seat.</h2><p>Registration is open now and closes when the room is full.</p>'
                f'<p><a class="btn red" href="{esc(S["rsvpUrl"])}">RSVP now</a></p>')
    tell = mail(f"Tell me when RSVP opens for {S['eventName']}", "Please let me know when registration opens.\n\nName:\nNumber of seats:\n")
    return ('<p class="status">Registration has not opened yet</p><h2>RSVP opens once the date and venue are set.</h2>'
            '<p>The registration link will appear right here. Until then, send us a note and we will write back when it opens.</p>'
            f'<p><a class="btn" href="{esc(tell)}">Email me when it opens</a></p>')


def sponsors():
    if not S["sponsors"]:
        return '<p class="empty">Our 2027 sponsors will be listed here as they are confirmed. The first line is open.</p>'
    rows = "".join(f'<li><a href="{esc(s["url"])}">' + (f'<img src="{esc(s["logo"])}" alt="{esc(s["name"])}">' if s.get("logo") else esc(s["name"])) + "</a></li>"
                   for s in S["sponsors"])
    return f'<ul class="sponsors">{rows}</ul>'


def form(topic):
    """Writes a finished email for the visitor to send. Nothing is faked or stored."""
    to = esc(S["contactEmail"])
    if topic == "sponsor":
        extra = ('<label for="f-org">Organization<input id="f-org" name="Organization" autocomplete="organization" required></label>'
                 '<label for="f-kind">What you have in mind<select id="f-kind" name="Interest"><option>Financial support</option>'
                 '<option>Goods or services (printing, food, filming, space)</option><option>Not sure yet, tell me more</option></select></label>')
        subject, hint = f"Sponsorship inquiry for {S['eventName']}", "What your organization does, and what you would like to know"
    else:
        extra = ('<label for="f-kind">What this is about<select id="f-kind" name="Topic"><option>Attending</option><option>Speaking</option>'
                 '<option>Sponsoring</option><option>Press or institutional</option><option>Something else</option></select></label>')
        subject, hint = f"Question about {S['eventName']}", "Your message"
    return (f'<form class="mail" data-to="{to}" data-subject="{esc(subject)}">'
            '<label for="f-name">Your name<input id="f-name" name="Name" autocomplete="name" required></label>' + extra +
            f'<label class="wide" for="f-msg">{hint}<textarea id="f-msg" name="Message" rows="6" required></textarea></label>'
            '<div class="wide acts"><button class="btn red" type="submit">Open as an email</button>'
            '<button class="btn" type="button" data-copy>Copy the message</button></div>'
            '<p class="wide fine">This writes the email for you and opens it in your mail app. Nothing is sent until you press send there. '
            f'You can also write to <a href="mailto:{to}">{to}</a> directly.</p><p class="wide said" role="status"></p></form>'
            f'<noscript><p>Write to <a href="{esc(mail(subject))}">{to}</a>.</p></noscript>')


def event_data():
    """Search engines need a real start date, so this appears only once there is one."""
    if not S["startISO"]:
        return ""
    d = {"@context": "https://schema.org", "@type": "Event", "name": S["eventName"], "startDate": S["startISO"],
         "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode", "url": S["siteUrl"],
         "image": S["siteUrl"] + "assets/img/share.png",
         "location": {"@type": "Place", "name": S["venueName"] or S["city"], "address": S["venueAddress"] or S["city"]}}
    return f'<script type="application/ld+json">{json.dumps(d).replace("<", chr(92) + "u003c")}</script>'


def fill(text, ctx):
    """{{name}} inserts a value; {{call:arg}} runs a helper; {{#if name}}..{{else}}..{{/if}} chooses."""
    text = re.sub(r"\{\{#if (\w+)\}\}(.*?)(?:\{\{else\}\}(.*?))?\{\{/if\}\}",
                  lambda m: m[2] if ctx.get(m[1]) else (m[3] or ""), text, flags=re.S)

    def one(m):
        key, arg = m[1], m[2]
        if key == "art":
            return art(arg, slider=arg == "hero")
        if key == "form":
            return form(arg)
        if key == "mail":
            return esc(mail(arg))
        if key in RAW:
            return RAW[key]()
        if key in ctx:
            return ctx[key] if key in ("content", "nav") else esc(ctx[key])
        raise SystemExit(f"Unknown placeholder {{{{{key}}}}}")
    return re.sub(r"\{\{(\w+)(?::([^}]*))?\}\}", one, text)


RAW = {"facts": facts, "rsvp": rsvp, "sponsorList": sponsors, "eventData": event_data}
NAV = [("about", "About"), ("attend", "Attend"), ("speak", "Speak"), ("sponsors", "Sponsors"), ("contact", "Contact")]


def main():
    layout = (SRC / "layout.html").read_text("utf8")
    urls = []
    for page in sorted((SRC / "pages").glob("*.html")):
        raw = page.read_text("utf8")
        head, body = raw.split("---\n", 1)
        meta = dict(line.split(": ", 1) for line in head.strip().splitlines())
        name = page.stem
        ctx = {**S, **meta, "page": name, "when": S["exactDate"] or S["monthLabel"]}
        ctx["path"] = "" if name == "index" else f"{name}.html"
        ctx["nav"] = "".join(f'<a href="{k}.html"{" aria-current=page" if k == name else ""}>{v}</a>' for k, v in NAV)
        ctx["title"], ctx["desc"] = fill(meta["title"], ctx), fill(meta["desc"], ctx)
        for k in ("title", "desc"):
            ctx[k] = html.unescape(ctx[k])
        ctx["content"] = fill(body, ctx)
        (ROOT / page.name).write_text(fill(layout, ctx), "utf8", newline="\n")
        if name != "404":
            urls.append(f"<url><loc>{S['siteUrl']}{ctx['path']}</loc></url>")
        print("built", page.name)
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                                      + "".join(urls) + "</urlset>\n", "utf8")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {S['siteUrl']}sitemap.xml\n", "utf8")
    todo = [k for k in ("exactDate", "startISO", "time", "venueName", "ticketPrice", "rsvpUrl", "instagramUrl") if not S[k]]
    print("Still showing as to be announced, or hidden:", ", ".join(todo) or "nothing")


if __name__ == "__main__":
    main()
