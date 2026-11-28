---
name: restructure-project-documentation
description: Move canonical Markdown pages and rename sections while preserving the meaning of known bookmarks, navigation links and script references. Use for a bounded documentation migration with declared audiences and consumers.
---

# Restructure project documentation

Start with the project index and agree on the tracked sources, audience, exclusions and destination. For each move record the owning document, baseline revision, old and new Markdown paths, rendered URLs and exact heading IDs. Obtain the IDs from rendered pages. Record known external bookmarks and consumers whose behavior cannot be verified.

1. Open the original published bookmark before the change. Confirm which heading it targets. Search for the old path and anchor in document links, indexes, scripts, tests, build configuration and publication allowlists. Include relative links and paths relative to the site base.
2. Move the canonical source and update the heading, inbound and outbound links, script references and allowlist together. Preserve procedure text, command blocks and audience restrictions. Index a README maintained beside code in place. When separating audiences, check that each deliverable has access to its referenced documents and attachments.
3. Retain the old published URL. Prefer the project's existing redirect mechanism when it can map both the page and the fragment. For a static HTML site, the included helper can generate an alias for one moved page and one renamed heading. Arrange for the consumer's CI to have a pinned copy of the helper. Run it after rendering the canonical page and before link checks, manifest generation and packaging on every build.

```sh
python scripts/write_alias.py --site-dir site --old-page retries.html --new-page operations/queue-handover.html --old-id check-queued-retries --new-id review-pending-retries
```

Paths are HTML filenames relative to the built site. Supply the rendered IDs without the hash mark. The helper requires a unique destination heading and a filesystem that supports hard links. It refuses a collision with different output. The alias uses JavaScript for automatic navigation and provides a link for readers with scripting disabled. Other fragment IDs pass through unchanged. Identify any additional renamed sections before selecting this helper.

4. Run the affected script consumers. After publication, compare the live manifest with the source revision when one is available. Open the original bookmark in a fresh browser context and check the final URL, target heading text and visibility in the viewport. Follow the updated reader links. Verify the search index points to the canonical article and the old page serves only the transition.
5. Report the path and fragment mapping, checked consumers, publication evidence and any unresolved references. Use maintain-technical-documentation for separate editorial or contract changes and the project's existing workflow to publish the site.
