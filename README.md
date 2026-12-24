# TEDxYouth@Ocean Lakes HS website

A static site: plain HTML, one stylesheet, one small script. Nothing to install.

## See it

```powershell
py -m http.server 8137
```

Run that in this folder, then open http://localhost:8137.

## Change it

Facts live in one place, `source/settings.json`. Edit it, then rebuild:

```powershell
py source/build.py
```

The build prints anything that is still showing as "to be announced".

| Setting | What it does |
|---|---|
| `eventName` | The name used in all text. Must match the license (see below). |
| `exactDate`, `time`, `venueName`, `venueAddress`, `ticketPrice` | Shown as blanks until filled in. |
| `startISO` | Start time for search engines, for example `2027-03-20T13:00-04:00`. |
| `rsvpUrl` | Paste the Eventbrite (or other) link. The Attend page changes from "opens soon" to a live RSVP button. |
| `speakerFormUrl` | The Google Form. Empty it when applications close and the buttons become "Applications open soon". |
| `speakerDeadline` | For example `January 22`. |
| `contactEmail` | Public on the site. Sponsor, press and contact messages go here. |
| `instagramUrl` | Appears in the footer once set. |
| `siteUrl` | The published address, with a trailing slash. Used for link previews and search. |
| `sponsors` | List of `{"name": "", "url": "", "logo": ""}`. Shown on the Sponsors page only. Logo is optional. |

Words live in `source/pages/`. **Do not edit the `.html` files in the main folder:** the build overwrites them.

## Publish it

GitHub Pages: push to `main`, then Settings > Pages > Deploy from a branch > `main`, root folder. If you buy a domain, change `siteUrl` and rebuild.

## Before publishing

1. **Event name.** The text says TEDxYouth@Ocean Lakes HS. The logo reads "TEDx Ocean Lakes HS **Youth**", which is what TED's generator produces. TED requires the exact licensed name, so check the approval email and change `eventName` if it differs.
2. **Contact email.** `contactEmail` is public on the site and in this repository.
3. **Promises on the site.** Every application is read and answered, anyone in the community may register, and access requests are planned for. Change the wording if any of these is not true.
4. **Link preview image.** `assets/img/share.png` says March 2027. Replace it when the date is set.

## TED's website rules, already handled

From the [TEDx Rules](https://www.ted.com/tedx/before-you-apply/tedx-rules) and [organizer guide](https://www.ted.com/tedx/organizer-guide/design-and-promote-event), read December 24, 2026. Keep these when editing:

- The homepage has the "What is TEDx?" text and a link to the TEDx program.
- Every footer says "This independent TEDx event is operated under license from TED."
- The About page has the "About TEDx" and "About TED" text.
- **No sponsor names or logos on the homepage.** They go on the Sponsors page, smaller than the event logo.
- The logo sits on solid white or black only.
- Still needed from you: speakers, once chosen, a venue description, and the core team's names and backgrounds (TED's guide asks for them; get permission first, especially for students).

## Folders

```
index.html ...       finished pages (built, do not edit)
assets/              css, js, fonts, images the site uses
source/              settings, words, layout, build and artwork scripts
brand/               logo files, artwork for flyers and slides, brand guidelines
```

`source/artwork.py` redraws the construction-line art and logo. You only need it to change those; it requires `py -m pip install fonttools brotli`.
