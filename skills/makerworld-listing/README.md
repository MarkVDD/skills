# MakerWorld Listing

Prepare a title, short description, relevant tags, and a compact offline page
with copy buttons and a 3MF download. Works with an existing 3MF from
`printable-design` or another modeling workflow. It does not create models or
upload listings.

## Install

```sh
npx skills add MarkVDD/skills --skill makerworld-listing
```

Ask your agent to prepare a MakerWorld listing for your model. Supply its 3MF,
purpose, dimensions, and essential printing instructions. See [SKILL.md](SKILL.md)
for the agent workflow and input format.

## Run the packaging helper directly

Python 3.12 or newer; no third-party dependencies. From the repository root:

```sh
python skills/makerworld-listing/scripts/build_listing.py listing.json output/listing-v1
```

The JSON contains `title`, `description`, `tags`, and `model`. Model paths resolve
relative to the JSON file. The output contains `review.html`, `listing.json`, and
the unchanged 3MF. Earlier output directories are never overwritten.

The helper checks copy integrity, not model validity or slicer compatibility.
Review the supplied text and model before sharing. Other input fields and source
directories are omitted from the output JSON; text and metadata already embedded
inside the 3MF are preserved, so inspect them before publishing.

## Checks

```sh
python -m unittest discover -s tests -p test_listing.py -v
node --test tests/test_listing_copy.js
```

Node is only needed for clipboard unit tests, which simulate browser APIs.
Actual clipboard permissions and layout should also be checked in a browser.
