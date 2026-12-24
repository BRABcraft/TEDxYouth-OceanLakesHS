# Brand guidelines

## The idea

**Show Your Work.** For decades, designers and draftsmen sketched in *non-photo blue*, a pencil colour chosen because print cameras could not see it. The construction lines vanished and only the finished drawing was left.

We leave the blue in. Our artwork shows finished letters next to the lines that built them. The blue rings are earlier, lighter versions of the same letter. The small squares and circles are the real points that shape it. None of it is decoration.

## Logo

Use the files in `brand/logo/`. The TEDx mark is TED's own outline, laid out to the proportions of [TED's logo generator](https://landing-pages.ted.com/tedx-logo-generator/index.html). For print, make final files from TED's official template package.

- Solid white or solid black behind it. Never blue, red, a photo or the artwork.
- Do not redraw, recolour, rearrange or add construction lines to it.
- Keep other logos and text well clear of it. Sponsor logos are always smaller.
- Never use the TED logo, or "TEDx" without the event name.

## Colour

| Name | Hex | Use |
|---|---|---|
| Black | `#000000` | The main background, header and footer |
| White | `#FFFFFF` | Text, finished letters, rules |
| Blueprint | `#0C3848` | Strong full-width sections |
| Raised black | `#14181A` | Quiet sections, form fields |
| Non-photo blue | `#A4DDED` | Small blue text, blanks to fill in, the closing headline |
| Line blue | `#6FC3DE` | Construction lines |
| Faint blue | `#34748A` | Earlier drafts of a letter. Never for text |
| TED red | `#EB0028` | The logo, the main button, the cut line. Nothing else |

The site is dark. For print on white paper, use black letters (`#0A0A0A`) with the same blues; the artwork files without `-dark` in the name are made for that.

Flat colour only: no gradients, no shadows, no rounded corners.

## Type

**Inter** is the only typeface, in the logo and everywhere else. It is free under the SIL Open Font License.

- Headlines: weight 700 to 750, tight spacing.
- Reading text: weight 400.
- Labels and buttons: weight 600 to 650.
- Anything still to be announced: light blue, regular weight, on a blue line.

## Artwork

`brand/artwork/` has the headline as draft, split and final, for white paper and (`-dark`) for black backgrounds.

- The red line is the cut between draft and final. One per drawing.
- Draft is on the left, final on the right.
- Each page gets one character: `?` About, `100` Attend, `…` Speak (the part people leave out), `+` Sponsors, `@` Contact. Make new ones with `source/artwork.py`.
- Until real event photographs exist, use the artwork. Never use stock or generated pictures as if they were the event.

## Voice

Plain, exact and confident. Say what happened, and let the reader be impressed on their own.

| Write | Instead of |
|---|---|
| Bring us the part you usually leave out. | Share your inspiring story! |
| The ticket price has not been set. | Stay tuned for exciting updates! |
| Up to 100 seats. | An unforgettable, exclusive experience. |

Never claim a speaker, sponsor, number or past event that is not confirmed.
