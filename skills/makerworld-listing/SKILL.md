---
name: makerworld-listing
description: Prepare a concise MakerWorld title, description, tags, and a compact local copy-and-download page for an existing 3MF, including models produced by printable-design. Use for listing preparation rather than model creation or publishing.
---

# MakerWorld Listing

Turn an existing printable model into a small, useful listing handoff: title,
description, tags, and the unchanged 3MF. Use the final project from
`printable-design` when available; another existing 3MF works too.

## Write the listing

Read the model's confirmed purpose, dimensions, and essential print instructions.
Use existing validation evidence to ground facts, not as marketing copy. If the
3MF is missing, identify the missing file; do not rename an STL or invent a
replacement project. Return to the modeling workflow if model changes are needed.

- Title: name the object and its useful distinguishing feature in plain language.
- Description: a short paragraph and a few practical details. Around 50–100 words
  is a useful starting point for a simple object, not a required length. Include
  dimensions when fit matters and print instructions when the reader needs them.
- Tags: a small set of relevant object, use, and category terms. Avoid repeating
  near-identical keywords or promising SEO or conversion results.

Keep validation reports, workflow notes, and automatic printed/unprinted status
sentences out of the listing copy. Do not invent claims that the object was
printed, tested, or fits a particular product. Respect explicitly supplied copy.
Generating a listing does not establish readiness to publish it.

## Build the handoff

Write a UTF-8 JSON input with four fields:

```json
{
  "title": "Desk tray with two compartments",
  "description": "A compact tray for keeping small desk items separated.",
  "tags": ["desk organizer", "storage tray"],
  "model": "part.3mf"
}
```

Resolve `model` relative to the JSON file, or supply an absolute path locally.
Run the bundled helper with Python 3.12 or newer (standard library only):

```sh
python <skill-directory>/scripts/build_listing.py listing.json output/listing-v1
```

The helper creates a new directory containing `review.html`, `listing.json`,
and the selected 3MF, checking that the model copy is byte-for-byte identical.
It refuses to overwrite an earlier handoff. It does not validate slicer settings
or geometry; retain upstream evidence separately.

The offline page uses four compact rows, readable 16 px text, and copy buttons
for title, description, and comma-separated tags. Avoid large headers, repeated
summaries, status badges, or expanded previews. Let content wrap on small screens;
do not clip text to force a fixed-height page.

Open the page and check the copy buttons and model download when browser tools
are available. Otherwise state that browser behavior was not checked. Give the
user links to the page and 3MF. Keep private source paths, reference photos,
validation files, and account information out of the distributable skill.

Uploading and publishing are separate tasks. This skill has no upload automation.
