# Anindita Das website — handoff

## Latest revision — December 2026

The reusable deployment and email runbook is [DEPLOYMENT.md](DEPLOYMENT.md), including Azure subscription changes and the required two-step save for environment settings.

Public copy is concise and slogans have been removed. Contact has four inputs (type, name, email, message), plus lesson interest (without Bollywood), required student age group (6-12, 12-18, 18+), and optional class format (in-person in Redmond, WA, or online) for teaching. Lessons last 30 minutes to one hour.

Read the **Current setup** section of README.md first; it supersedes earlier draft-form and two-course instructions below.

The contact form posts to an Azure managed Function at `/api/contact`, using Resend for outgoing email. Recipients: Performance → `performance@aninditamusic.com`, Lessons → `lesson@aninditamusic.com`, Other → `info@aninditamusic.com`. ImprovMX forwards these addresses. Configure `RESEND_API_KEY` and `CONTACT_SENDER_ADDRESS` in Azure and verify a sending subdomain in Resend; see README.md. Azure Communication Services is no longer used. A static Python preview does not run the API.

Confirmed offerings: Bengali and Hindi light music performances, solo or with musicians, at least 45 minutes; travel across USA and Canada. Two lesson options: Hindustani classical (beginner/intermediate) and Bengali light music with classical foundations, Tagore songs, Nazrul Geeti and folk; vocal training emphasizes expression and confidence. Ages 6+, 30 minutes–1 hour, online/in person in Redmond, WA, individual/groups up to four. Curricula are proposed outlines, not fixed promises. Expandable outlines now sit within the two Teaching course cards; the original curriculum pages remain accessible for existing links.

Navigation: Home, About, Music, Performances, Gallery, Teaching, Contact. Music uses `music.html`; the full biography is on About, with only a one-sentence introduction/link on Home. Gallery is a top-level tab and remains linked from the footer; Performances no longer repeats the photo preview. The former hybrid curriculum URL is retained for Bengali light music; old `course=hybrid` links map to Bengali. A Bollywood outline is added. The original artist cover and player behavior are retained.

## Previous handoff (historical)

## Run on another laptop

This is a static website: HTML, CSS, JavaScript, and image assets. No npm packages or build step are required. Extract the ZIP into a folder. From that folder, run:

```sh
python3 -m http.server 4173 --bind 127.0.0.1
```

On Windows with the Python launcher, use `py -m http.server 4173 --bind 127.0.0.1` instead. Open http://127.0.0.1:4173/. Python must be installed. Use the local server rather than opening HTML files directly so internal navigation and persistent player behavior work.

## Main files

- index.html — homepage
- music.html — repertoire and album
- biography.html — biography, awards and recognition
- performances.html — eight selected YouTube performances and gallery preview
- gallery.html — eight photographs without captions
- teaching.html — course options
- curriculum-classical.html and curriculum-hybrid.html — proposed curricula
- contact.html — performance and teaching enquiry forms
- styles.css — original styles and approved homepage appearance
- artist.css — current interior layouts and responsive adjustments
- script.js — enquiry drafts, navigation, Spotify and YouTube source selection
- featured-performances.json — approved video titles, genres, and IDs; HTML embeds are currently maintained separately
- assets/ — website-ready photographs and album cover
- assets/photo-sources.json — original filenames for selected photographs

## Current content and design decisions

Public artist name: Anindita Das. Biography introduces Anindita Das Talukdar, known in music circles as Anindita Das. Formal enquiry drafts use the full name. Keep the large homepage name and blue-sari cover. Tagline: One voice. Many musical worlds. The repertoire line includes light classical and uses an open-ended list. Singer and performer identity is the primary focus.

Menu: Home, Music, About, Performances, Gallery, Teaching, Contact. Interior pages use dark plum, coral accents, large photographs and video posters. Music banner: wide pink stage photograph. Gallery banner: red-sari stage photograph supplied from FB_IMG_1681268525996.jpg. Gallery images have no captions and retain original proportions. The yellow/purple outfit gallery photo is the full-length DSC06612.jpg.

Biography consolidates genres into prose; awards remain separate. Do not restore the removed timeline, competition names, or Na Mono Lage Na video. Childhood awards and TV appearances are described generically, including an award presented by the Prime Minister of Bangladesh. Keep GaanChil album release wording and 2009 Channel i Best Debut Singer award.

## Functionality and remaining work

Enquiry forms create downloadable local text drafts only: no submission, email, or storage service is connected. Curriculum outlines are proposed content.

The music dock offers the Spotify album or a visible YouTube player containing the eight approved performances. Switching sources unloads the other source. Closing YouTube stops its playback; hiding Spotify can retain playback. Internal navigation preserves player elements. No autoplay is requested. Local source switching and layout checks passed; actual YouTube playback has not been confirmed in this preview environment. Streaming access and video embedding depend on platform settings. Keep the visible note about the album being grouped under another Anindita on Spotify/Amazon.

The website is not publicly deployed. localhost addresses work only on the laptop running the server. Google Fonts, streaming players, and YouTube thumbnails use internet resources. All photographs needed by the site are included as optimized WebP files; original high-resolution photo collections are not included in the ZIP. Source photo paths in the manifest are references only.

## Suggested instruction for resuming with an assistant

“Open this website project and read HANDOFF.md. Run the local preview on port 4173. Preserve the existing design and approved content, and continue with these changes: ...”
