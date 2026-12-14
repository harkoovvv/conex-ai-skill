// Version list for the review page. Called by review_page.sh.
//   node review_meta.mjs id  <outdir> <project> <version>            -> prints the page-unique version id
//   node review_meta.mjs add <outdir> <project> <version> <id> <fps> <label> <template.html>
import fs from 'node:fs';
import path from 'node:path';

const [cmd, out, project, ver, ...rest] = process.argv.slice(2);
const file = path.join(out, 'meta.json');
const meta = fs.existsSync(file) ? JSON.parse(fs.readFileSync(file, 'utf8')) : {};
let versions = Array.isArray(meta.versions) ? meta.versions : [];
// Older pages held one video and no list: keep that video as their first entry.
if (!versions.length && meta.project && meta.version) {
  versions = [{ c: meta.project, v: meta.version, video: meta.video || 'review.mp4', fps: meta.fps, label: '' }];
}

if (cmd === 'id') {
  // Notes are stored under this id, so it has to be unique on the page and never change.
  const same = versions.filter((x) => x.c === project);
  let prefix = '';
  if (same.length) prefix = /^(.+-)?[A-Za-z]+\d+$/.exec(same[0].v)?.[1] ?? '';
  else if (versions.length) {
    const slug = project.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') || 'project';
    const used = (p) => versions.some((x) => x.v.startsWith(p));
    prefix = `${slug}-`;
    for (let i = 2; used(prefix); i++) prefix = `${slug}-${i}-`;
  }
  console.log(prefix + ver);
} else if (cmd === 'add') {
  const [id, fps, label, template] = rest;
  const old = versions.find((x) => x.v === id);
  const entry = { ...old, c: project, v: id, video: `${id}.mp4`, fps: Number(fps), label: label || old?.label || '' };
  // Newest project first, newest version first. Rebuilding a version keeps its place.
  const mine = versions.filter((x) => x.c === project);
  const list = old ? mine.map((x) => (x === old ? entry : x)) : [entry, ...mine];
  versions = [...list, ...versions.filter((x) => x.c !== project)];
  // The page-level file paths belong to one project: move them onto its versions before the page changes project.
  if (meta.files && meta.project !== project) {
    versions = versions.map((x) => (x.c === meta.project && !x.files ? { ...x, files: meta.files } : x));
    delete meta.files;
  }
  Object.assign(meta, { project, version: id, fps: Number(fps), video: entry.video, versions });
  fs.writeFileSync(file, JSON.stringify(meta, null, 1) + '\n');
  const many = new Set(versions.map((x) => x.c)).size > 1;
  const esc = (t) => t.replace(/&/g, '&amp;').replace(/</g, '&lt;');
  const html = fs.readFileSync(template, 'utf8');
  fs.writeFileSync(path.join(out, 'index.html'), many ? html : html.replace('<title>Reel Review</title>', () => `<title>${esc(project)} Review</title>`));
} else {
  console.error('use: id | add');
  process.exit(1);
}
