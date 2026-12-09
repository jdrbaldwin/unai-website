# Restoring www.unai.com (December 2026)

The original site ran on Squarespace until late 2025; access to the Squarespace account was lost and the
site lapsed (last seen live by the Internet Archive on 3 Oct 2025; 404 by 24 Jan 2026). This repository
rebuilds it as a plain static site on GitHub Pages, restored **largely as it was**, with changes only where
the old text would now mislead (Unai is now one person) or where pages could not be recovered.

## Where the content came from

| Material | Source |
|---|---|
| Home, How we Work, Careers, Contact, Cookies, Press, Blog index | Internet Archive captures of 3 Oct 2025 (`web.archive.org/web/20251003…/https://www.unai.com/…`) |
| 8 blog posts (2020–22) | Internet Archive captures of 2020–22 |
| Blog listing excerpts | The Blog index capture of 3 Oct 2025 |
| Images (original files) | Internet Archive, or Squarespace's image servers, which still served them in Dec 2026 |
| Layout, colours, type scale | The archived pages and their Squarespace stylesheet |

**Not recoverable from any archive** (checked: Internet Archive, Common Crawl, Arquivo.pt; archive.today
needs a human CAPTCHA): Industries (3 pages), What we do (4), Case studies (11), Products / Healthcare
Suite, Company, Privacy policy, and 11 blog posts. Squarespace deletes content 30 days after a site expires.

## Decisions (made by James, 9 Dec 2026)

- Restore largely as it was; avoid implying the company has staff.
- **How we Work**: trimmed. "Our People" (30 domain experts, full-time staff) and "Ways of Working"
  (communities of practice, staff training, "12 years") removed; team photos removed. "Delivery Model"
  kept with two wording changes: "In recent years we have" → "Over the years we have"; "matching the size
  and shape of our team to your needs" → "matching our involvement to your needs".
- **Careers** → **Work with us**: one paragraph inviting independent specialists to get in touch.
  `/careers/` redirects there.
- **Blog**: all 8 surviving posts restored unchanged as dated history. As on the old site, author names
  are not shown. Links to pages that no longer exist were turned into plain text; the PathLAKE post's
  caption pointing at a lost case study was removed.
- **Menus**: Industries, What we do, Case studies and Products dropped. The home page keeps its three
  sector tiles, without links.
- **Email**: james.baldwin@unai.com everywhere (old site used hello@ and press@unai.com).
- **Press page**: removed (named Henry Dunn, linked a Dropbox press kit). `/press-contact/` redirects to Contact.
- **Forms**: no contact form or newsletter sign-up (GitHub Pages cannot receive forms); Contact shows the email address.
- **Crown Commercial Service Supplier badge**: removed from the footer (no longer current).
- **Location**: "Unai Limited, Bristol, UK" → "Unai Limited, UK" in the footer and on Contact (9 Dec 2026, after publication).

## Other changes from the original

- Text that was written new: Contact page line, Work with us, Cookie information, Privacy policy, 404 page.
- The Cookie information page now says the site sets no cookies (true: no analytics, no third-party requests).
- Typos fixed in kept text: "practise" → "practice" (home page values).
- Fonts: the originals (Gilroy, Futura PT via Adobe Fonts) are licensed; **Urbanist** and **Jost** stand in,
  self-hosted under the SIL Open Font License (`assets/fonts/OFL-*.txt`).
- The old Contact and Blog banners were photographs of people at work in an office; they are replaced by
  plain dark banners so the site does not suggest a team.
- Images re-encoded for the web (resized, progressive JPEG); originals are not kept in the repository.

## Building

```
python3 source/build.py
```

No dependencies. It reads `source/pages/*.html` and `source/posts/*.html` (each starts with a
`<!--meta {…} -->` JSON header) and writes the site into the repository root: `index.html`, `404.html`,
one `index.html` per page directory, redirect stubs for old addresses, `sitemap.xml` and `robots.txt`.
Shared styles are in `assets/site.css`; the only script, `assets/site.js`, opens the mobile menu.

GitHub Pages publishes the `main` branch root; `CNAME` keeps the custom domain and `.nojekyll` stops Jekyll processing.

## Open points

- Done 9 Dec 2026: the footer now carries the company disclosure UK company websites need (registered
  name, number, place of registration, registered office), taken from the Companies House register for
  UNAI LTD, 07383400 (formerly Elucidata Ltd). If the registered office moves, update `source/build.py`.
- The photographs are the ones the old site used. None look like Squarespace's built-in Getty images
  (whose licence covers Squarespace sites only), but their licences were not re-checked.
