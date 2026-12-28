# Website changes - 27 December 2026

Scope: changes requested between approximately 4:05 PM and 6:05 PM Pacific.
This compares the local website at the start of that period with its final state, not necessarily the live website or the last Git commit. Earlier staged changes remain intact.

**Status:** all changes are staged locally. Nothing was committed, pushed, or deployed to Azure during this period.

## Lesson enquiry form

| Item | Previous version | New version |
| --- | --- | --- |
| Lesson interest | Help me choose, Hindustani classical, Bollywood, Bengali light music | Hindustani classical, Bengali light music, Other |
| Initial lesson interest | Help me choose selected by default | Blank "Choose a lesson interest" prompt; a selection is required |
| Student age group | No visible age-group field | Required selector: 6-12, 12-18, 18+ |
| Class format | No visible class-format field | Optional selector: In-person (Redmond, WA), Online |
| Lesson email | Course interest and message | Also includes student age group and selected class format |
| Other enquiry types | Four main inputs | Unchanged; lesson-only fields are hidden, disabled, and excluded from submission |

"Other" was added, then "Help me choose" was removed. Bollywood is no longer an accepted lesson-interest value. Old Bollywood enquiry URLs leave lesson interest unselected; the visitor must choose an available option.

Server validation requires an allowed lesson interest and age group, and validates class format when supplied. These rules also apply to submissions without JavaScript. Recipient routing and visitor Reply-To remain unchanged.

Files: `contact.html`, `script.js`, `api/src/contact.js`, API/browser tests.

## Teaching page

| Item | Previous version | New version |
| --- | --- | --- |
| Course cards | Hindustani classical, Bollywood vocal training, Bengali light music | Hindustani classical and Bengali light music; Bollywood card removed |
| Desktop layout | Three course columns | Two course columns; narrow screens retain a single-column layout |
| Group size | "Students aged 6+; groups of up to four" | "Students aged 6+"; "Individual or small group" remains |
| Page metadata | Advertised Bollywood and groups of up to four | Describes the two remaining courses without a numerical group limit |
| Outline labels | "Learning outline (proposed)" | "Learning outline" |
| Curriculum pages | Introductions and metadata used "proposed" | Removed that word from all three curriculum pages |

The existing Bollywood curriculum URL remains accessible, but its return link goes to Teaching rather than the removed Bollywood card. Its enquiry link is general rather than preselecting Bollywood.

### Hindustani classical vocal

Previous description:
> Swara, raga, taal and regular vocal practice.

New description:
> Hindustani classical music with a focus on Khayal, building a foundation for further study and practice.

The original outline covered singing foundations, practice, introductory ragas, alap and taan. It was first rewritten around palta/laya, thaats, taal and theory, then made more general with taal names presented as examples. The final Teaching outline is:

**Beginner**
- Develop pitch and rhythm through palta and laya exercises.
- Explore the ten thaats through aaroh-avaroh, paltas and bandishes.
- Learn different taals and their bols, such as teentaal, ektaal and addha.
- Understand concepts such as shruti, swar, vadi, samvadi, pakad and chalan.

**Intermediate**
- Explore different raags and develop improvisation skills.
- Refine vocal expression and performance techniques.

The standalone classical curriculum page was also refreshed during the earlier outline revisions; the final Beginner/Intermediate grouping was applied specifically to the Teaching card.

### Bengali light music vocal

Previous description:
> Bengali songs chosen for your interests and experience.

It was expanded to explain Hindustani foundations, Bengali genres, and expressive, confident singing, then shortened to:
> Hindustani classical foundations, Tagore songs, Nazrul Geeti and folk, with vocal training for expression and confidence.

| Previous outline point | New outline point |
| --- | --- |
| Apply sur and taal to Bengali melodies, with attention to phrasing and diction. | Hindustani classical foundations. |
| Choose Tagore, Nazrul, folk, old favourites or semi-classical songs to suit your interests and level. | Tagore, Nazrul, folk, semi-classical and other Bengali genres, suited to your level. |
| Explore lyric meaning, expression and ornamentation; prepare a complete song. | Vocal training, diction and lyric meaning to sing with expression and confidence. |

Files: `teaching.html`, curriculum pages, `artist.css`, browser tests.

## Home page

| Item | Previous version | New version |
| --- | --- | --- |
| Hero introduction | "Bengali and Hindi music, with a foundation in Hindustani classical singing." | "Versatile singer blending the richness of Hindustani classical with the melodies of Bengali music, Bollywood, and beyond." |
| Hero enquiry links | Separate "Performance enquiry" and "Vocal lessons" links | One "Start a conversation" link to `contact.html` |
| Teaching preview | Hindustani classical, Bollywood and Bengali light music | Hindustani classical and Bengali light music |

The hero's listening button, selected performance videos, About introduction, and album preview remain.

File: `index.html`.

## About page

The short three-paragraph biography was replaced with the supplied five paragraphs covering:
- Anindita Das Talukdar's professional identity and Greater Seattle base.
- Bangladesh upbringing, childhood television/competition experience, and khayal talim with Smt. Srivani Jade since 2008.
- Her full classical, Bengali, Bollywood and ghazal repertoire.
- The 2004 cover album and 2008 GaanChil original-song album.
- Seattle organisations, including Pratidhwani, Ragamala and IPAP, and Hindustani vocal teaching.

The earlier brief Recognition section was replaced with **Awards & recognition**, containing all six supplied entries and descriptions:

| Previous version | New version |
| --- | --- |
| Brief Channel i award and childhood competition references | Channel i Music Award - Best Debut Singer, 2009; Bangladesh National Television and Radio; national childhood singing competition; national inter-college music competition; childhood television appearances; further honours |

The page retains its photographic banner, portrait, navigation, and enquiry links. Metadata now refers to training and repertoire.

File: `biography.html`.

## Music page

| Previous version | New version |
| --- | --- |
| Compact album-first page, without its original banner and supporting sections | Restored expanded main content from the live `https://www.aninditamusic.com/music.html` |

Restored the photographic "Recordings" banner and listening button, introductory performance link, full album description and award details, original streaming-profile note, and photographic "Hear the versatility" performance link.

The navigation/page title remains **Music**. Current full-name branding, footer, and persistent player were preserved; the old footer slogan was not restored. Open Graph title is also **Music**.

File: `music.html`.

## Gallery and navigation

| Item | Previous version | New version |
| --- | --- | --- |
| Main menu | Home, About, Music, Performances, Teaching, Contact | Home, About, Music, Performances, Gallery, Teaching, Contact |
| Gallery active state | Gallery highlighted Performances | Gallery highlights its own tab |
| Performances photos | "In pictures" / Photos section with three gallery previews | Removed the duplicate section; photographs remain on Gallery |

The Gallery tab was added to all ten HTML pages. Footer Gallery links remain. Script cache versions were updated so browsers load the revised behaviour.

Files: all HTML pages, `script.js`, browser tests.

## Documentation and verification

`README.md` and `HANDOFF.md` current-setup notes were updated for the form fields, two-course offering, and top-level Gallery navigation.

API tests increased from seven to nine, covering age-group validation, removal of unsupported interests, "Other" lesson enquiries, and class-format validation/email content. Browser checks cover ten pages at 320, 390, 768, and 1440 pixels, conditional fields, required selections, preserved entries after send failures, course navigation, learning outlines, Gallery active state, restored Music sections, and persistent playback.

API tests, browser checks, static builds, and Git whitespace checks passed during the work. Email tests use mocked delivery; no new live inbox-delivery test was performed.
