# Anindita Das — artist website

For hosting, DNS, email configuration, troubleshooting, and moving to another Azure subscription, see [DEPLOYMENT.md](DEPLOYMENT.md).

## Current setup — December 2026

The static pages still need no installation or build: on Windows run `py -m http.server 4173 --bind 127.0.0.1` and open http://127.0.0.1:4173/.

Navigation is Home, About, Music, Performances, Gallery, Teaching, and Contact. Music retains the URL `music.html`. Home has only a one-sentence About introduction; the biography stays on About. Gallery is a top-level tab and remains linked from every footer; the duplicate photo preview on Performances is removed. The homepage cover, photographs, approved videos, and persistent player are retained.

Performances: Bengali and Hindi light music, solo or with musicians, minimum 45 minutes, travel across the USA and Canada. Teaching: Hindustani classical for beginner/intermediate students and Bengali light music with classical foundations, Tagore songs, Nazrul Geeti and folk; vocal training emphasizes expression and confidence. Ages 6+, online or in Redmond, WA, individual or groups of up to four, 30 minutes–1 hour per lesson. Learning outlines remain proposals. Expandable outlines now sit within the two Teaching course cards; the original curriculum pages remain accessible for existing links.

Contact uses enquiry type, name, email, and message, plus lesson-interest and required student-age-group selectors for teaching enquiries. Lesson interests are Hindustani classical, Bengali light music, or Other; an optional class-format selector offers in-person (Redmond, WA) or online; age groups are 6-12, 12-18, and 18+. Optional details belong in the message; direct email fallback follows the enquiry type. It posts to `/api/contact`; a Python static preview cannot send email. Success is displayed only after Resend confirms acceptance. Acceptance does not guarantee inbox placement.

### Azure hosting and email

Deploy using Azure Static Web Apps with app location `/`, API location `api`, app build command `npm run build`, and output location `dist`. The build copies only public website files, excluding API code, tests, and source manifests. The managed API uses Node 20 and Azure Functions v4.

1. Connect the project repository to Azure Static Web Apps (or use the SWA CLI with an API deployment). Run `npm ci` in `api` when preparing the API locally.
2. Create a Resend account at https://resend.com. Under **Domains**, add `mail.aninditamusic.com` for sending. Copy the exact DNS records shown by Resend into GoDaddy (names relative to `aninditamusic.com`, without duplicating the domain suffix), then verify the domain. Do not enable Resend Receiving or replace ImprovMX MX records at `@`. Using a sending subdomain keeps its records separate from root-domain forwarding.
3. Create a Resend API key with **Sending access**, restricted to the verified domain if available. In Azure Static Web Apps **Settings → Environment variables → Production**, add `RESEND_API_KEY` and set `CONTACT_SENDER_ADDRESS` to `Anindita Music Website <website@mail.aninditamusic.com>`. Apply/save both. Never place the key in HTML, browser JavaScript, source control, or chat. `AZURE_COMMUNICATION_CONNECTION_STRING` is no longer used. Recipients are fixed server-side: Performance → `performance@aninditamusic.com`, Lessons → `lesson@aninditamusic.com`, Other → `info@aninditamusic.com`. ImprovMX forwards these aliases to their configured inboxes; the visitor remains the Reply-To address.
4. Add `AninditaMusic.com` in Static Web Apps Custom domains and follow Azure's domain validation/DNS instructions at the registrar. Use the apex domain as the primary hostname; redirect any www hostname to it.
5. Validate a real enquiry for each type after deployment, including recipient delivery and Reply-To. Local automated checks use a mocked sender and never send real emails.

Validation: `npm test` and `npm run build` at the website root. Browser validation: install Python Playwright and its Chromium browser, then run `npm run test:browser`. To run the API locally, install Azure Functions Core Tools v4, use an untracked `api/local.settings.json` with `FUNCTIONS_WORKER_RUNTIME` set to `node`, `RESEND_API_KEY`, and `CONTACT_SENDER_ADDRESS`, and run `npm start` in `api`. Serve the static pages through the SWA CLI so `/api/contact` reaches the local API. Email remains unavailable until Resend domain verification and Azure settings are complete. Check the Resend Emails dashboard for delivery or bounce status after a live test.

The sections below describe earlier revisions; draft-only contact and two-course references are superseded by this setup.

## Earlier content and design history

Tagline: **One voice. Many musical worlds.**

A performance-led website with actual portraits and stage photographs, a short homepage bio, a broad Hindustani/Bengali/Hindi repertoire, eight genre-labelled YouTube performances, a photo gallery, teaching and proposed curricula, and local enquiry drafts.

## Preview and hosting

Run `python3 -m http.server 4173 --bind 127.0.0.1` from this directory and visit http://127.0.0.1:4173/.

No installation or build is needed. `anindita-website.zip` contains only the deployable HTML, CSS, JavaScript, and optimized WebP images and album artwork. Extract and upload the folder containing `index.html` to a static host. Preserve the assets subfolder.

## Pages

- `index.html`: concise introduction, three performance previews, condensed bio, album and contact links
- `music.html`: full repertoire, album, platform links
- `performances.html`: eight user-selected YouTube performances
- `biography.html`: complete updated musical biography
- `gallery.html`: real performance photographs
- `teaching.html`: Hindustani vocal and hybrid programme options
- `curriculum-classical.html` and `curriculum-hybrid.html`: proposed learning outlines
- `contact.html`: performance/student enquiry draft generator

## Content corrections

The public artist name is Anindita Das. The first album was a cover collection released in 2004. The second album, Bhalobasha Dilam Chuti, contains original Bengali songs and was released under the banner of GaanChil in 2008. The Channel i Music Award for Best Debut Singer followed in 2009. Khayal training with Smt. Srivani Jade has continued since 2008. All these details come from the user's updated biography.

## Music and video

The floating Spotify album embed loads only when opened. It is outside the page content and remains in place during enhanced internal navigation, so user-started audio can continue while browsing. Full refreshes, direct external navigation, opening a new tab, or navigation fallback create a new player. Spotify controls playback availability; this browser showed a Preview experience. No automatic playback is attempted.

The user selected Spotify rather than local audio files. No MP3s or private practice recordings are included.

Album links are direct. A visible note explains the user-reported artist-profile mix-up. See STREAMING-PROFILE-NOTE.md for official correction guidance. No external listing has been modified.

Featured YouTube links are the eight performances supplied by the user. The homepage previews ghazal, Bengali folk, and the recent Bollywood medley. `featured-performances.json` records the approved titles, genre labels, and video IDs. Mukti Festival is described as a festival performance because a musical genre was not specified.

## Photographs

Selected from the Downloads folder the user authorized us to inspect: DSC_4728.JPG (portrait), DSC06607.jpg (live), Anindita_bio2.jpg (seated performance), DSC02478.jpg (wide stage), and _B140863.jpg (ensemble). Original copies are retained in assets as JPEGs; optimized WebP versions are used on the website and included in the hosting archive. No AI-generated likeness or stock artist portrait is used. Existing credits embedded in photographs are preserved in the gallery's uncropped images.

## Remaining launch work

Enquiry forms currently generate downloadable text drafts and do not send, store, or email submissions. Connect a real delivery service and add the relevant privacy information before using these forms to collect enquiries. Curriculum outlines remain proposals for the teacher to confirm. Google Fonts and Spotify/YouTube assets require network access; font fallbacks and external platform links remain available.

## Copy update

The website uses concise, professional third-person copy. The tagline, cover photograph, visual design, and existing YouTube selection were preserved. The featured performances have been updated to the eight links supplied by the user.

The Nazrul Geeti recording Ami Chirotore Dure and Bengali Melody recording Ashar Srabon Mane Na To Mon are labelled “From home studio.” The remaining featured selection is preserved.

The separate timeline page and its biography link have been removed.

## Readability and navigation update

Most website text now uses Manrope at larger sizes (18px body copy on desktop, 17px on mobile). The approved DM Serif Display artist name retains its original sizes. The repeated homepage genre ribbon and caption were removed; the introductory tagline remains.

The main menu is Home, Music, About, Performances, and Contact. Direct booking buttons were removed. Contact initially shows Performances and Teaching choices, then the appropriate event or student form. Lesson information and the two existing curricula remain available from the teaching enquiry flow. Enquiries still produce local drafts only.

The Music page now presents one consolidated repertoire introduction with a photo layout and album section, instead of separate genre cards. Layouts were checked at 320, 390, 768, and 1440 CSS pixels, together with both contact flows and draft creation.

## Artist layout redesign

The approved homepage cover markup and original styles.css remain unchanged. artist.css provides image-led layouts for the inner pages and the lower homepage: stage photography, large video posters, a portrait-led biography, photographic contact choices, and expandable curriculum details. The Music page uses the actual album cover supplied by Spotify’s public album metadata (assets/album-cover.jpg). Official Laufey, Norah Jones, Sonia Keshwani, and Shreya Ghoshal websites informed the visual research; no layout or artwork was copied.

Verified all nine pages at 1440, 768, 390, and 320 CSS pixels with no horizontal overflow; both contact draft flows, eight performance links, curriculum expansion, and unchanged homepage name size passed browser checks. Forms still generate local drafts only.

## Music options and new photographs

Light classical is included in the Music repertoire, homepage short bio, and full biography, with concert experience noted. The floating music player now offers the Spotify album or the eight approved YouTube performances in one visible embedded queue. Source switching unloads the other source; closing the YouTube player stops its video. Internal navigation retains the player. No autoplay is requested. Source switching, persistence, close behavior, and mobile dimensions passed local browser checks; actual YouTube playback could not be confirmed in this preview environment. YouTube availability depends on each video’s embedding settings.

Eight additional photographs were selected from the user-provided ShowPicture folder, optimized to WebP, and distributed across the pages. assets/photo-sources.json maps website images to the originals. The Music banner uses the wide pink-outfit stage photograph with contain sizing, so the face and wider composition remain visible on desktop and mobile. The approved homepage cover is unchanged. The gallery shows eight varied, uncropped photographs, preserving embedded credits.

## Gallery navigation

Gallery is now a main-menu item on every page. The Performances page includes a three-photo preview linking to the full eight-image gallery. The full gallery uses columns with original photo proportions and a single column on phones.

Gallery captions have been removed. Embedded photographer credits remain in the photos. The gallery banner uses contain sizing for the wide pink stage photograph, keeping the face and full composition in view on desktop and mobile.

Teaching is a separate main-menu item across all pages, linking to teaching.html and its course and curriculum options. Contact retains performance and teaching enquiry choices.
