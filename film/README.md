# RankedBooks demo

From `film/`, run `npm ci` and `node ranked.mjs` with the repo's `bloodqlc` binary built at the root and FFmpeg with libx264 installed. The script takes the RankedBooks SQL and call from the page, generates Blood against the authors schema and animates the field names into the generated structs. It writes `site/ranked.mp4` and the poster `site/ranked.jpg`.

# Original bloodqlc launch film

A silent 16-second Bloodshot project. Node draws transparent plates with the fonts in `site/fonts` and generates the timeline. Bloodshot animates, composites and encodes the film. The static page in `site/` works directly from disk.

## Render on Apple silicon

Use Node.js, npm, FFmpeg (including ffprobe) and the [Bloodshot CLI](https://github.com/anomalyco/bloodshot) on PATH. The Metal renderer also uses a configured Bloodshot checkout. These are the versions used for the included movie (CLI 0.1.1). From this directory, run the following in a shell with a fresh temporary directory for the checkout.

```sh
export BLOODSHOT_ROOT="$(mktemp -d)"
git clone https://github.com/anomalyco/bloodshot.git "$BLOODSHOT_ROOT"
(cd "$BLOODSHOT_ROOT" && git checkout 016e9041d3ec0563e1c632f597e0442386b0e837 && ./scripts/bloodshot setup --no-oidn)
npm ci
node make.mjs
```

Use `node make.mjs --art-only` to regenerate the README banner, site graphic and editable `build/film.json` without running Bloodshot. The generated JSON references the PNGs beside it. Times in the source are frames at 30 fps.
