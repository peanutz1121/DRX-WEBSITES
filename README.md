# DRX – Pilot & PC Rents (single-page Django site)

## Install and run on Windows (Python 3.12 or newer)
Open Command Prompt inside the extracted `drx_website` folder:

    py -m venv venv
    venv\Scripts\activate
    pip install -r requirements.txt
    python manage.py migrate
    python manage.py createsuperuser
    python manage.py runserver

Open http://127.0.0.1:8000 (keep the window open). Opening the .html file directly will not work.
`migrate` creates the database and adds the four contacts.

## Admin dashboard (edit the whole site)
At the very bottom of the page, in the footer's right corner, there is a small faint circle. Click it,
log in with your superuser account and the dashboard opens (also at /dashboard/). Tabs: Site & Icon
(big logo picture, big title text, brand, badge, tagline, icon, section titles, sale banner), Layout, PC Rates, Pilot Rates, How to Inquire,
Why Us, Music, Contacts (photos), Password. Every row can be edited, reordered, hidden (Active) or deleted; the
last blank card adds a new one. Log out with the button at the top.

## Big logo picture and optional text
Dashboard > Site & Icon: upload a **Big logo (picture)** (PNG/JPG/WebP/GIF/SVG, up to 4 MB) and set its width. It replaces the
big text on the first screen and also appears in the top bar and footer. **Big title text**, the name under it, the badge, the
tagline and both hero buttons are all optional: empty them and they disappear (no gaps are left). Spaces you type before or after any text in the dashboard (titles, rates, buttons, pilot details, steps, etc.) are kept and shown exactly as typed, so you can use them to nudge the text.

## PC Rent table design and side icons
Dashboard > PC Rates > **Table style**: pick the background, text, row-line, border-stripe and title colors, upload a small
picture to use as the side icon for every row (replaces the 💜), set its size and put it on the left or right. Each rate row
can also have its own picture. Leave them empty to keep the default look.

## Pilot Rates card design and side icons
Dashboard > Pilot Rates > **Table style**: card background (top and bottom), text, border, line, highlight (red plans) and
title-pill colors, plus a small side icon for every plan (size, left or right of the title). Each plan can have its own picture.

## Corner and edge pictures (all five sections)
Dashboard > PC Rates, Pilot Rates, How to Inquire, Why Us and Contacts each have a **Corner & edge pictures** card. You can
upload a different small picture for each of the 4 corners (top-left, top-right, bottom-left, bottom-right) and for the middle of
each side (top, bottom, left, right). Every picture is optional: leave one empty to show nothing there. Corner pictures have a
size and an overlap (how far they stick out past the corner); middle pictures have their own size and sit centered on the border
line. On small phones the pictures shrink and stick out less so nothing is cut off. PNG pictures with a see-through background look best.
If a bottom picture of one section and a top picture of the next touch each other, make them a little smaller.

## Table size
Each of the five tabs (PC Rates, Pilot Rates, How to Inquire, Why Us, Contacts) has **Table width (px)** (300 to 1400, 0 = normal size)
and **Extra space inside, top and bottom (px)** (0 to 120) in the "Table size, corner & edge pictures" card. Width only limits how
wide the table gets on a computer; on phones it always fits the screen.

## Layout tab
Dashboard > Layout: choose where the title block sits (left / center / right), the first-screen height, and show or hide the
crown, skull mascot, controller & headphones and floating hearts. Below that, move each page section up or down with the
arrows, rename its menu link, or untick "Show on website" to hide it. The top menu follows your order automatically.

## Music
Dashboard > Music: add a song by uploading an audio file (mp3, ogg, wav, m4a; up to 4 MB) or pasting a direct
audio link (use a link for bigger files). Songs play in order and loop. The player has one play/pause button, a time slider to jump anywhere in the song, volume, and a ☰ list with a search box. Visitors tap the round ♪ button at the
bottom-left to start (browsers do not allow autoplay). The ▾ button minimizes the player to a small faint dot. With no active songs the button is hidden.

## Profile pictures, contacts and site text (Django admin, optional)
Go to http://127.0.0.1:8000/admin/ and log in. Under DRX website, open Contacts,
pick an account, choose a Photo and click Save. Names, usernames, links, order and
active/inactive are edited there too. Site settings holds the brand name, badge and tagline.

## Background video
Overwrite `static/videos/background.mp4` (H.264 MP4), then press Ctrl+F5.
`static/images/fallback.jpg` is shown if the video cannot load.

## Animations or video not showing?
The site follows the reduced-motion setting. On Windows turn on
Settings > Accessibility > Visual effects > Animation effects.

This setup is for your own computer. Before hosting it publicly, set DEBUG = False,
a new SECRET_KEY, your domain in ALLOWED_HOSTS, and a server for media files.

## Hosting on Vercel (dara-ryuno-bx.vercel.app)
Set these environment variables in the Vercel project: SECRET_KEY, AUTO_MIGRATE=1,
DJANGO_SUPERUSER_USERNAME, DJANGO_SUPERUSER_PASSWORD, and DATABASE_URL (a Postgres database,
for example Neon from the Vercel Marketplace). Uploaded profile pictures are stored in that database.
Add your own domain later under Project > Settings > Domains, and list it in EXTRA_HOSTS.
