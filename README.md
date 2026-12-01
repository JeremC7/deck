# Talks · deck.marketing-makers.com

Static site. The home page lists every deck; each deck lives in its own folder.

    /                     library of decks (generated from tools/decks.json)
    /<slug>/              audience version, no speaker notes
    /<slug>/speaker/      same deck with the spoken script in its notes

Rebuild from the working folder (passation-deck-helmo):

    python3 tools/build.py . tools/engine-v2.html build/share --share
    python3 tools/build.py . tools/engine-v2.html build/presenter
    python3 tools/site.py github-pages

Then copy build/share into <slug>/ and build/presenter into <slug>/speaker/ (rewriting images/ to ../images/).

## Password-protected pages

`chu-brugmann/` is protected: its content (page, slide images, PDF, PPTX) is stored encrypted in `chu-brugmann/data/` and decrypted in the browser once the visitor enters the password. The password is not in this repository. To read or rebuild the content, see `tools/protect.py`; never commit the decrypted source folder.
