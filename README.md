# Dopamine studio: proposal, demos and a working assistant bot

A commercial proposal with live demos, made for Dopamine studio, a cosmetology and massage studio in Minsk (2k2 Pritytskogo St). The studio already books through YClients; its Google "Website" link (dofamin.by) does not open. The demos are concepts. They were made without the business's involvement.

Live: https://guzerchuk.site/demo/dopamine/

| Path | What it is |
| --- | --- |
| `public/index.html` | Commercial proposal (КП): what we see, the offer, embedded demos, price, timeline |
| `public/insta/` | Instagram Direct emulator (the centerpiece): instant answers on price and free slots, procedure picker, hand-off to the administrator with the dialog history, course reminder |
| `public/bot/` | Web emulator of the Telegram bot, client and administrator views, same logic as `bot/` |
| `public/site/` | One-page site to replace dofamin.by: hero, price list, how a visit goes, Yandex Maps reviews button, map, contacts, "Demo" badge |
| `public/shared/` | `engine.js` (the bot's rules ported to JS) and `texts.js`, used by both emulators |
| `public/data/data.js` | Generated from `bot/config.json` and `bot/faq.json` (`python -m dopamine_bot.sync_public`) |
| `public/tokens.css` | Shared design tokens (milk background, raspberry accent, Unbounded + Manrope) |
| `public/img/` | Stock photos from Wikimedia Commons; see `img/CREDITS.txt` |
| `bot/` | The real Telegram bot: Python 3.11 + aiogram 3 + SQLite, optional Claude helper, HTTP API on port 8819, pytest suite, Docker. See `bot/README.md` (Russian) |
| `SHOWCASE.md` | 2-minute demo script and questions for the owner (Russian) |

Prices, durations, the procedure list and course intervals are placeholders, marked as such in `bot/config.json` and on every page.

## Run the pages

Static HTML/CSS/JS, no build step:

```bash
cd public && python3 -m http.server 8080
```

Deploy the pages with `cd .. && ./deploy.sh dopamine`. The bot is not deployed: it needs a token from @BotFather (see `bot/README.md`).

## Deploying the site for the studio

`public/site/` is a self-contained page that needs `../tokens.css`, `../img/` and nothing else. For a real launch:

1. Copy `site/index.html` to the web root, put `tokens.css` and `img/` next to it and change the two `../` paths to `./`. Remove the "Демо-версия" ribbon and the `noindex` meta.
2. Set `BOOKING_URL` (their YClients) and `ASK_URL` (`https://t.me/<bot name>`) at the top of the file.
3. Any static host works: nginx on a VPS, GitHub Pages, Cloudflare Pages, Netlify.

### Pointing dofamin.by (or a new domain) at the site

* If they still control dofamin.by: at the .by registrar (hoster.by, domain.by and others) set an `A` record for `dofamin.by` and `www` to the server IP (or a `CNAME` to the static host), then issue a certificate (`certbot --nginx -d dofamin.by -d www.dofamin.by`).
* If the domain has lapsed: renew it at the registrar first; if it is taken, register a new one (for example a `.by` name) and update the "Website" field in Google Business Profile and Yandex Business, so the "Сайт" button opens the new page.
* After launch, check the link from Google Maps on a phone.

Author: Dmitry Guzerchuk, [guzerchuk.site](https://guzerchuk.site), [@guzerchuk](https://t.me/guzerchuk)
