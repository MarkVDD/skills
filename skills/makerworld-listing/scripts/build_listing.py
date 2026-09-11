"""Build an offline listing page and copy an existing 3MF without modifying it."""
import argparse
import hashlib
import html
import json
from pathlib import Path
import re
import shutil
from urllib.parse import quote


def build(source, output):
    source, output = Path(source).resolve(), Path(output).resolve()
    if output.exists():
        raise FileExistsError('Choose a new output directory')
    spec = json.loads(source.read_text(encoding='utf-8'))
    for key in ('title', 'description', 'model'):
        if not isinstance(spec.get(key), str) or not spec[key].strip():
            raise ValueError(f'{key} must be nonempty text')
    tags = spec.get('tags')
    if not isinstance(tags, list) or not all(isinstance(t, str) and t.strip() for t in tags):
        raise ValueError('tags must be a list of nonempty strings')
    model = (source.parent / spec['model']).resolve()
    if model.suffix.lower() != '.3mf' or not model.is_file():
        raise ValueError('model must point to an existing .3mf file')
    checksum = hashlib.sha256(model.read_bytes()).digest()
    replacements = {key: html.escape(value) for key, value in {
        'TITLE': spec['title'], 'COPY': spec['description'],
        'TAGS_COPY': ', '.join(tags), 'MODEL_NAME': model.name,
    }.items()}
    replacements['MODEL_URL'] = quote(model.name)
    template = (Path(__file__).resolve().parent.parent / 'assets/review.html').read_text(encoding='utf-8')
    page = re.sub(r'\{\{([A-Z_]+)\}\}', lambda m: replacements[m.group(1)], template)
    output.mkdir(parents=True)
    target = output / model.name
    shutil.copyfile(model, target)
    if hashlib.sha256(target.read_bytes()).digest() != checksum:
        raise ValueError('Model changed while copying; discard this incomplete handoff')
    (output / 'review.html').write_text(page, encoding='utf-8')
    public = {key: spec[key] for key in ('title', 'description', 'tags')}
    public['model'] = model.name
    (output / 'listing.json').write_text(json.dumps(public, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return output / 'review.html'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    try:
        print(build(args.source, args.output))
    except (ValueError, KeyError, OSError) as exc:
        parser.exit(1, f'{exc}\n')


if __name__ == '__main__':
    main()
