const fs = require('node:fs');
const path = require('node:path');
const root = path.resolve(__dirname, '..');
const output = path.join(root, 'dist');
fs.mkdirSync(path.join(output, 'assets'), { recursive: true });
for (const name of fs.readdirSync(root)) {
  if (name.endsWith('.html') || ['styles.css', 'artist.css', 'script.js', 'featured-performances.json', 'staticwebapp.config.json'].includes(name)) {
    fs.copyFileSync(path.join(root, name), path.join(output, name));
  }
}
for (const name of fs.readdirSync(path.join(root, 'assets'))) {
  if (name.endsWith('.webp') || name === 'album-cover.jpg') {
    fs.copyFileSync(path.join(root, 'assets', name), path.join(output, 'assets', name));
  }
}
console.log('Static website built in dist; API code, tests, and source manifests are excluded.');
