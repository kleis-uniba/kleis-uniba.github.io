# KLEIS website

## Development 

### Run Preview Build

1. Install Hugo first (`brew install hugo` on a Mac, or see <https://gohugo.io/installation/>).
2. Start the preview:

```bash
hugo server
```

3. Open <http://localhost:1313> in your browser.

On another computer, install Hugo first (`brew install hugo` on a Mac, or see <https://gohugo.io/installation/>).

### Publish

See [PUBLISHING.md](PUBLISHING.md) to put the site online and to update it.

### Folder Structure

| Details | Location / File |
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




## Entry Structure

### Project

```yaml
- name: "ACRONYM"
  title: "Full title of the project"
  period: "2025–2028"
  funding: "Horizon Europe"
  grant: "Grant agreement number"
  description: "What the project is about."
  website: "https://example.org"
  logo: "acronym.png"
```



### People

```yaml
    - name: "Name Surname"
      role: "PhD student"
      photo: "name.jpg"
      email: "name@example.org"
      website: "https://example.org"
```

A group that is only a list of names (no photos or details) uses `names` instead of `members`:

```yaml
- group: "Visiting researchers"
  names:
    - "Name Surname"
```


### News


```markdown
---
title: "A new paper"
date: 2026-12-22
summary: "The sentence shown in the list."
---
```


