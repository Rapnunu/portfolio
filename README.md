# Raphael Edrian Tan — Portfolio

My personal portfolio website, with a chess theme.

**Live site:** https://raphael-tan.vercel.app

I'm a fourth-year Computer Science student (Data Science specialization) at FEU Institute of Technology. The site introduces me, the projects I've worked on, my skills, certifications and organizations, and how to get in touch.

## What's on it

- **3D loading screen:** modern chess pieces hop onto the board, then White plays 1. e4.
- **Floating 3D knight** in the hero that you can drag to turn, with a short "Why a knight?" explanation.
- **Projects** written as short case studies: the problem, the solution, my contribution and the tools used.
- **Light and dark mode** with a circular reveal animation.
- A downloadable resume.

## How it's built

- One `index.html` file with plain HTML, CSS and JavaScript, so there's no build step.
- [Three.js](https://threejs.org) for the 3D loader and the knight, loaded from a CDN.
- Hosted on [Vercel](https://vercel.com) as a static site.

```
index.html          the whole site
models/knight.fbx   the 3D knight model
images/             photo, project screenshots, certificates and logos
files/              resume (PDF)
brand/              the RT knight logo
```

## Adding a project

Projects live in one file, [`content/projects.json`](content/projects.json), and feed both the website and the resume.

1. Add an entry to `content/projects.json` (copy an existing one). The `resume` part holds the heading, role and bullet points used on the resume. Put the project's cover image in `images/`.
2. Commit and push to `main`.
3. A GitHub Action ([build.yml](.github/workflows/build.yml)) rebuilds the Projects section in `index.html` and `files/Raphael_Edrian_Tan_Resume.pdf`, then commits them.

The resume stays on one page by tightening its spacing. If it still doesn't fit, the build log shows a warning and the resume runs to two pages until some bullets are shortened. The resume's other sections (objective, skills, certifications, organizations) are in [`content/resume.json`](content/resume.json).

To build on your own computer instead: `pip install playwright`, `python -m playwright install chromium`, then `python scripts/build.py`.

## Running it locally

The browser blocks loading the 3D model when you open `index.html` by double-clicking it, so use a small local server:

```bash
npx serve .
```

Then open the address it prints.

---

© 2026 Raphael Edrian Tan. All rights reserved.
