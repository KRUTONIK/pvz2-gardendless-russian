import argparse
import hashlib
import json
import re
import zipfile
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
LANG_FILE = "multilanguages/InGameLyrics.json"
UUID = "e93f300f-4d46-59d2-bc9a-2fc5fcc653d3"
TOKENS = re.compile(r"<[^<>\n]+>|\{[^{}\n]+\}|%(?:\d+\$)?[sdif]|\$\{\w+\}")


def fingerprint(text):
    """FNV-1a over UTF-16 code units, shared with the JS lookup."""
    value = 2166136261
    data = text.encode("utf-16-le")
    for pos in range(0, len(data), 2):
        value ^= data[pos] | data[pos + 1] << 8
        value = (value * 16777619) & 0xffffffff
    return f"{len(data) // 2}-{value:08x}"


def nodes(value, path=()):
    if isinstance(value, dict):
        if isinstance(value.get("en"), str) and ("zh" in value or "zh-CN" in value):
            yield path, value["en"]
        for key, child in value.items():
            yield from nodes(child, path + (key,))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from nodes(child, path + (index,))


def load_sources(root):
    if not (root / LANG_FILE).is_file():
        raise ValueError(f"Missing {root / LANG_FILE}")
    result = {}
    for file in sorted(root.rglob("*.json")):
        name = file.relative_to(root).as_posix()
        for path, en in nodes(json.loads(file.read_bytes())):
            result[name, path] = en
    return result


def dump(value):
    return json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("version")
    parser.add_argument("output", type=Path)
    parser.add_argument("--previous", type=Path, help="previous extracted original JSON tree")
    parser.add_argument("--catalog", type=Path, default=HERE / "ru.json")
    parser.add_argument("--review", type=Path, required=True, help="private review report")
    args = parser.parse_args()
    records = load_sources(args.source)
    previous = load_sources(args.previous) if args.previous else {}
    translations = json.loads(args.catalog.read_bytes())
    language = {"_languages": [{"code": "ru", "name": "Русский", "isCJK": False}]}
    used, origins, review = {}, {}, []
    totals = Counter()
    for (name, path), en in records.items():
        key = fingerprint(en)
        if origins.setdefault(key, en) != en:
            raise ValueError(f"Key collision at {name} {path}")
        ru = translations.get(key)
        before = previous.get((name, path))
        status = "new" if before is None else "unchanged" if before == en else "changed"
        totals[status] += 1
        if status != "unchanged" or ru is None:
            review.append(dict(file=name, path=path, status=status, previous=before, en=en, key=key, ru=ru))
        if ru is None:
            continue
        if not isinstance(ru, str) or (en.strip() and not ru.strip()):
            raise ValueError(f"Empty translation at {name} {path}")
        if sorted(TOKENS.findall(ru)) != sorted(TOKENS.findall(en)):
            raise ValueError(f"Placeholder mismatch at {name} {path}: {en!r}")
        used[key] = ru
        if name == LANG_FILE and all(isinstance(part, str) for part in path):
            branch = language
            for part in path:
                branch = branch.setdefault(part, {})
            branch["ru"] = ru
    args.review.write_text(dump(review), encoding="utf-8")
    missing = origins.keys() - used.keys()
    if missing:
        raise SystemExit(f"{len(missing)} translations missing. See {args.review}")
    manifest = dict(uuid=UUID, name="Русификатор PvZ2 Gardendless", version="1.1.0",
                    description=f"Предварительный перевод {args.version} для Windows Tauri",
                    author="KRUTONIK", gameVersion=args.version, packFormatVersion=1,
                    apiVersion=2, priority=100, js=dict(entry="scripts/main.js", reloadable=False),
                    requiredGpNextFeatures=["experimental.jsModding"])
    script = (HERE / "runtime.mjs").read_text(encoding="utf-8").replace("/*__CATALOG__*/{}", dump(used).strip())
    files = {"pack.json": dump(manifest), "jsons/lang/lang.json": dump(language), "scripts/main.js": script}
    temp = args.output.with_suffix(".tmp")
    with zipfile.ZipFile(temp, "w") as archive:
        for name, content in sorted(files.items()):
            info = zipfile.ZipInfo(name)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, content.encode(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    with zipfile.ZipFile(temp) as archive:
        if archive.testzip() or any(archive.read(k) != v.encode() for k, v in files.items()):
            raise ValueError("ZIP verification failed")
        for name in ("pack.json", "jsons/lang/lang.json"):
            json.loads(archive.read(name))
    temp.replace(args.output)
    print(len(records), "occurrences,", len(used), "distinct strings,", dict(totals))
    print("SHA256", hashlib.sha256(args.output.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
