This folder is a European Union banking regulations knowledge vault. It follows the Open Knowledge Format (OKF). Knowledge is stored as plain markdown, one concept per file.

## Structure

- concepts/ - One concept per file. Filename is the concept in kebab-case, for example market-risk.md.
- concepts/index.md - Reserved OKF file. A map that links to concepts.
- sources/ - Raw sources, immutable.
- log.md - Reserved OKF file. Chronological capture and changes. Start each entry with `## [YYYY-MM-DD HH:MM] <operation> | <subject>` so the log stays parseable. Entries are in descending order: add each new entry at the top, directly under the `# Log` heading, so the newest is always first.
- to-do.md - A place to store ideas that may be implemented in the vault or for improvement of agent that operates in the vault.

## Writing a concept

- Start with YAML frontmatter. Recommended fields: title, description, tags, timestamp.
- Write a short plain-language definition first, then detail. The section does not have to be called *Details*, its aim is to tell more about the concept.
- Every concept that relates to other concepts **must** have *Related* section that links the related concepts.
- Link related concepts inline with standard markdown links, for example [obsidian](concepts/obsidian.md).
- All sources that contribute to the concept must be indicated in the "Source articles" section. Source points to the concept's source articles. If the source file exists in the [sources](sources/) folder, write it as a quoted wikilink with the full path, for example `resource: "[[sources/crr-article-1a.md]]"`.
- Never invent facts.
- Use plain punctiation, no em dashes.

## Saving an article to source

- File should be stored in `sources`, under relevant folder that should be named as regulatory title. Always propose regulatory title to the user and wait for confirmation before creating a subdirectory.
- Markdown file should start with YAML frontmatter. Required fields: regulation name, part, title, article, also chapter, section, sub-section when present. Recommended: description, tags, timestamp.

# Maintenance rules

- When you add a concept, add a link to it from any related concept that already exists and from concepts/index.md.
- Prefer editing an existing concept over creating a duplicate.
- If you are unsure whether two notes are the same idea, ask me. This folder is a knowledge vault. It follows the Open Knowledge Format (OKF). Knowledge is stored as plain markdown, one concept per file.