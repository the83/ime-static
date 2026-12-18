---
# ---------------------------------------------------------------------------
# A new news post. Change the title, then write the post below the second
# "---" line, in Markdown. To add a picture, put the file in this folder and
# list it under "images": the first one is shown above the text.
# See "Adding a news post" in README.md.
# ---------------------------------------------------------------------------

title: "{{ replace (replaceRE `^\d{4}-\d{2}-\d{2}-` "" .File.ContentBaseName) "-" " " | title }}"
# Optional: the summary shown in search results and link previews (under 160
# characters). Without it, the start of the post is used.
# description: ""
# Posts are listed newest first by this date.
date: {{ .Date }}
images: []
---

Write the post here. Leave a blank line between paragraphs.
