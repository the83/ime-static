---
# ---------------------------------------------------------------------------
# A new product. Fill in the fields below, put the product's pictures, manuals
# and firmware files in this same folder, and list them by file name.
# Everything between the two "---" lines is settings; the text after the
# second "---" is the Description tab, written in Markdown.
# See "Adding or editing a product" in README.md.
# ---------------------------------------------------------------------------

title: "{{ replace .File.ContentBaseName "-" " " | title }}"
model_number: "IME0000"
# One line shown under the product's picture on the Products page.
tagline: "Short description"
# Optional: the summary shown in search results and link previews (under 160
# characters). Without it, one is made from the title, tagline and text.
# description: ""
# Products are listed newest first by this date.
date: {{ .Date }}

# Picture files in this folder. The first one is shown on the Products page;
# with more than one, the product page shows a slideshow.
images:
  - "photo.jpg"

# Downloads shown in the Manual and Firmware tabs.
# "name" is the link text; "file" is the file in this folder.
manuals:
  - name: "Product manual"
    file: "manual.pdf"
firmware: []
#  - name: "Firmware v1.0"
#    file: "firmware-v1.0.zip"

# The Specs tab. Markdown or HTML. Keep the two-space indent.
specs: |-
  - First feature
  - Second feature
---

Describe the product here. Leave a blank line between paragraphs.
