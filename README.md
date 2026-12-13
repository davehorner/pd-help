# pd-help

Pinned Pure Data, ELSE and Cyclone help documents, companion files and scoped
test metadata for gpui-pd and its embedded applications. Data only: no audio
engine, native plugins, GPL/LGPL/AGPL implementation sources or tutorial corpus.

Releases contain help-vanilla.zip, help-else.zip and help-cyclone.zip, plus an
index.json with URLs, SHA-256 hashes, byte counts and help counts. Consumers pin
the version and hashes, download selected packs on a developer machine or at
runtime, and cache/extract them. Default gpui-pd installations do not download help.

Each pack contains a manifest, metadata/search, original asset bytes and notices.
Source provenance and per-file license declarations live in provenance.json.
The retained help documents use the upstream repository default documentation
licenses; specific object implementation license exceptions do not cause that
implementation to be included here. Tutorial lessons, soundfonts and Tcl helpers
are excluded. The pack builder checks every hash and rejects copyleft declarations.
This audit documents the distribution selection; it is not a legal opinion.

| Library | Help patches | License |
| --- | ---: | --- |
| Pure Data Vanilla | 146 | BSD-3-Clause |
| ELSE | 643 | WTFPL |
| Cyclone | 193 | BSD-3-Clause |

## Build

```text
python scripts/build-release.py --version v0.1.0
```

Only Python's standard library is needed. Upstream help is never rewritten.
The MIT license covers the tooling; asset notices are under licenses/. Sources
are credited to Miller Puckette/Pure Data contributors, Alexandre Torres Porres
and ELSE contributors, and Cyclone's authors listed in its retained notice.

Direct GitHub release assets are suitable for native/developer downloads. Browser
fetches use the versioned GitHub Pages mirror for CORS, or a consumer's same-origin
copy. Browser/native loaders must verify the pinned pack hash before extraction.

## Immediate table of contents

The release index includes an `entries` array with each help file's assigned
stable `id`, object `name`, original `title`, `library`, and `path`. IDs are
namespaced strings stored in catalog.json; they are not array positions and
must be retained when an entry moves or its display name changes.

The separately hash-pinned catalog.json adds categories and compact test/filter
metadata. A runtime loads the index/catalog first to display the complete table
of contents immediately, then downloads only the selected library pack when a
help patch is opened. Neither a downstream build nor initial TOC display needs
to stage/download the help patches, audio companions or full search payload.
