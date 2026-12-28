// node extract.cjs <official Windows executable> <private output directory>
const fs = require('node:fs');
const path = require('node:path');
const zlib = require('node:zlib');
const [exe, output] = process.argv.slice(2);
const binary = fs.readFileSync(exe);
const offsets = new Map();
const pattern = /\/assets\/resources\/(?:config|import\/[a-f0-9]{2}\/[a-f0-9-]+)\.json/g;
const chunkSize = 8 * 1024 * 1024;
for (let start = 0; start < binary.length; start += chunkSize) {
  const block = binary.toString('latin1', start, Math.min(start + chunkSize + 128, binary.length));
  for (const match of block.matchAll(pattern)) {
    offsets.set(match[0], start + match.index + match[0].length);
  }
}
function resource(name) {
  const start = offsets.get('/assets/resources/' + name + '.json');
  if (!start) throw Error('Missing resource: ' + name);
  return JSON.parse(zlib.brotliDecompressSync(binary.subarray(start)));
}
const config = resource('config');
const packed = new Map();
for (const [pack, ids] of Object.entries(config.packs)) {
  ids.forEach((id, index) => packed.set(id, {pack, index}));
}
const cache = new Map();
let count = 0;
for (const [id, [asset, type]] of Object.entries(config.paths)) {
  if (config.types[type] !== 'cc.JsonAsset') continue;
  if (!/^(levels\/|json\/(Features\/|Objects\/|multilanguages\/))/.test(asset)) continue;
  if (!/^[\w/-]+$/.test(asset)) throw Error(asset);
  const location = packed.get(Number(id));
  let record;
  if (location) {
    const {pack, index} = location;
    if (!cache.has(pack)) cache.set(pack, resource('import/' + pack.slice(0, 2) + '/' + pack)[5]);
    record = cache.get(pack)[index][0][0];
  } else {
    const short = config.uuids[id];
    const hex = short.slice(0, 2) + Buffer.from(short.slice(2), 'base64').toString('hex');
    const uuid = hex.replace(/^(........)(....)(....)(....)(............)$/, '$1-$2-$3-$4-$5');
    record = resource('import/' + uuid.slice(0, 2) + '/' + uuid)[5][0];
  }
  const name = path.posix.basename(asset);
  if (record[1] !== name || typeof record[2] !== 'object') throw Error('Unexpected layout: ' + asset);
  const dest = path.join(output, asset.replace(/^json\//, '') + '.json');
  fs.mkdirSync(path.dirname(dest), {recursive:true});
  fs.writeFileSync(dest, JSON.stringify(record[2]));
  count++;
}
if (!count) throw Error('No JSON assets found');
console.log(count + ' JSON assets');
