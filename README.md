# Corgi Astronaut Slurping Ramen in Zero Gravity

![make.fun competition](https://make.fun/badge/u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8.svg)
![make.fun entry](https://make.fun/badge/u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8.svg)
![make.fun bounty](https://make.fun/badge/u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8.svg)

A cheerful corgi in a tiny astronaut spacesuit floats in zero gravity beside
a big round spacecraft window overlooking Earth, happily slurping instant
ramen with chopsticks while noodle strands spiral through the air toward its
mouth — complete with a floating ramen cup, drifting egg, fish cake, peas,
and broth droplets.

The picture is drawn entirely in code with Pillow (shapes, polygons, and
curves at 2x supersample, then downscaled), so it is fully original and
deterministic — no external assets, no network.

## How to run

Requires Python 3 and Pillow.

```bash
python3 main.py
```

This writes a 1024x1024 PNG (under 1 MiB) to `/output/entry.png`, creating
the directory if needed. If `/output` is not writable, it falls back to
`./entry.png` in the current working directory.

## License

MIT — see [LICENSE](LICENSE).
