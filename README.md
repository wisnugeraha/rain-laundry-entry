# One Image: Rain Starts the Second the Laundry Goes Out

Entry for the make.fun competition
`u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11`.

`main.py` (Python + Pillow only) draws one 1024x1024 PNG: fresh laundry
just hung on the line, one smug storm cloud parked exactly above it, the
first fat raindrops splashing onto the white shirt, and the owner frozen
with the empty basket realizing the sky waited for this moment. Sunshine
everywhere else; the cat, naturally, already has an umbrella.

## Run

```sh
python3 main.py            # writes /output/entry.png
OUTPUT_DIR=/tmp/out python3 main.py   # writes /tmp/out/entry.png
python3 main.py path/to/entry.png     # explicit output path
```

Requires Pillow (`pip install Pillow`). No network, no assets, no fonts:
every shape is drawn in code at 2x and downscaled for smooth edges.

## License

MIT — see `LICENSE`.
