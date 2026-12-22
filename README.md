# KLEIS website

This site is made with [Hugo](https://gohugo.io). Hugo is a program that takes simple text files (your content), pours them into templates (the design), and produces a finished website. You edit the text files. You rarely need to touch the templates.

Everything in `[square brackets]` on the site is a placeholder waiting for real content, and every publication is an example.

## See the site on your computer

Open the Terminal and go to the site folder:

```bash
cd /Users/navis/dev/kleis-website
```

Start the preview:

```bash
hugo server
```

Open <http://localhost:1313> in your browser. Leave the Terminal window open: each time you save a file, the page updates by itself. Press `Ctrl + C` in the Terminal to stop.

On another computer, install Hugo first (`brew install hugo` on a Mac, or see <https://gohugo.io/installation/>).

## Where to change what

| I want to change... | Open this file |
| --- | --- |
| Lab name, intro sentence, university, address, email | `hugo.toml` |
| The menu at the top | `hugo.toml` |
| "About the lab" on the home page | `content/_index.md` |
| Research areas on the home page | `data/research.yaml` |
| Group photo on the home page | `assets/group.jpg` |
| Projects | `data/projects.yaml` |
| Project logos | the folder `assets/projects/` |
| Publications | updated from DBLP, see [Publications](#publications) |
| Software | `data/software.yaml` |
| People | `data/people.yaml` |
| People's photos | the folder `assets/people/` |
| News | the files in `content/news/` |
| Contact page text | `content/contact.md` |
| The sentence under a page title | `lead` in that page's file in `content/` |
| The three colors | the top of `assets/css/main.css` |

The other folders: `layouts/` holds the templates, `static/` holds files copied as they are (the browser tab icon), and `archetypes/` holds the starting text for new pages.

## Publications

The papers of Claudia d'Amato, Nicola Fanizzi, Roberto Barile and Ivan Diliso are downloaded from [DBLP](https://dblp.org), a public database of computer science papers. Google Scholar has no service for programs and blocks automatic downloads.

To get new papers, run this in the site folder:

```bash
python3 update_publications.py
```

It lists the new papers and saves everything in `assets/dblp.bib`. Don't edit that file, because it is rewritten every time. A paper that several of you wrote together appears once, and a preprint is joined with its published version when the titles are nearly the same.

The settings are at the top of `update_publications.py`:

- **Add a person:** add a line to `AUTHORS` with their DBLP code. Find the person on [dblp.org](https://dblp.org) and copy the end of the address: for `https://dblp.org/pid/56/6773.html` the code is `56/6773`.
- **Hide a paper:** find it in `assets/dblp.bib`, copy the name after the `{` on its first line, and add it to `HIDE`.
- **List edited proceedings too:** change `INCLUDE_EDITED_VOLUMES` to `True`.

Run the command again after changing a setting.

### Papers that DBLP doesn't have

Add them by hand. This file is never overwritten:

1. Export the paper's BibTeX from Google Scholar ("Cite", then "BibTeX"), Zotero, arXiv or the publisher.
2. Paste it anywhere in `assets/publications.bib`.
3. Save. The paper appears under its year.

You can correct a DBLP paper in the same way: an entry in `publications.bib` replaces the DBLP one with the same title.

### The colored squares

The square on the left follows the type of the entry:

| Square | Type | BibTeX entries |
| --- | --- | --- |
| Filled blue | Journal | `@article` |
| Filled purple | Conference | `@inproceedings`, `@conference` |
| Filled mint | Preprint | anything in arXiv or CoRR, `@unpublished`, `@online` |
| Outlined blue | Book | `@book`, `@incollection`, `@inbook`, `@proceedings` |
| Outlined purple | Workshop | DBLP papers from workshop proceedings, or `pubtype = {workshop}` |
| Outlined mint | Other | everything else, for example a thesis |

BibTeX has no workshop type, so a workshop paper added by hand looks like a conference paper until you add a line to its entry. The same line overrides any type:

```bibtex
  pubtype = {workshop},
```

The accepted values are `journal`, `conference`, `preprint`, `book`, `workshop` and `other`.

Links appear when an entry has `doi`, `url`, `eprint` (the arXiv number), `pdf` or `code`. Add `month` to control the order inside a year.

**A paper is missing?** Look at the Terminal. Hugo prints a warning with the name of any entry it could not read. The usual cause is a missing `}` or comma.

## Research areas, projects and software

Each of these is a list in the `data/` folder: `research.yaml`, `projects.yaml` and `software.yaml`. To add an item, copy a whole block, paste it below, and change the text between the quotes. Delete any line you don't need. To remove an item, delete its block. For example, a project:

```yaml
- name: "ACRONYM"
  title: "Full title of the project"
  status: "active"
  period: "2025–2028"
  funding: "Horizon Europe"
  grant: "Grant agreement number"
  role: "Partner"
  description: "What the project is about."
  website: "https://example.org"
  logo: "acronym.png"
```

Projects are shown in the order of the file. Set `status` to `active` or `completed` to group them under "Current projects" or "Completed projects". Without a `status`, a project appears under "Research projects". The first three projects that are not completed also appear on the home page.

Keep the spaces at the start of each line exactly as in the other blocks. The `.yaml` files use them to understand the structure.

## The KLEIS logo

The `logos/` folder keeps every version of the logo. The site itself uses copies of a few of them:

| Where it shows | File the site uses | Copied or made from |
|---|---|---|
| Top left and footer of every page | `assets/logo.svg` | `logos/02-horizontal/svg/kleis-horizontal-colour-light-bg.svg` |
| Browser tab | `static/favicon.svg` and `static/favicon.ico` | `logos/07-icons/` |
| Phone home screen | `static/apple-touch-icon.png` | `logos/07-icons/kleis-app-icon-light.svg` |
| Preview when someone shares a link | `static/share.png` | `logos/05-vertical-tagline/svg/kleis-vertical-tagline-colour-light-bg.svg` |

To use another version, copy it over the file in the second column and keep that file's name. Link previews only work once the site is online and `baseURL` in `hugo.toml` is its real address.

## Group photo

Save the photo in the `assets/` folder with the name `group.jpg`. Then stop the preview with `Ctrl + C` and start it again with `hugo server`, because Hugo only notices a new photo when it starts. The photo replaces the placeholder on the home page, and the frame around it adapts to its shape. A horizontal photo, at least 1200 pixels wide, works best.

The name can also end in `.jpeg`, `.png` or `.webp`. Photos in the iPhone format (`.heic`) must be converted first: open the photo in Preview, then choose File > Export and pick JPEG. Keep only one `group` file in the folder.

## People

Open `data/people.yaml`, copy a block, and change it:

```yaml
    - name: "Name Surname"
      role: "PhD student"
      photo: "name.jpg"
      email: "name@example.org"
      website: "https://example.org"
```

Only `name` is required. Put the photo in `assets/people/`. Any size works, because Hugo crops it. If a new photo doesn't show up, stop the preview and start it again. Without a photo, the person's initials are shown.

## Text pages and news

Pages are Markdown files (`.md`). The part between the `---` lines holds settings such as the title. The text goes below it:

```markdown
---
title: "A new paper"
date: 2026-12-22
summary: "The sentence shown in the list."
---

A paragraph. **Bold**, *italic*, and [a link](https://example.org).

## A heading

- A list item
```

To add a **news item**, run this with your own file name, then edit the file it creates:

```bash
hugo new content news/my-news-title.md
```

The file name becomes the address: `content/news/my-news-title.md` is shown at `/news/my-news-title/`. Hugo hides pages whose `date` is in the future.

## Put the site online

1. In `hugo.toml`, set `baseURL` to the real address of the site.
2. Build the site:

```bash
hugo --cleanDestinationDir
```

3. Upload the contents of the new `public/` folder to the web server. That folder is the whole website: plain files, with no database.

Never edit files in `public/`, because Hugo rewrites them at every build.
