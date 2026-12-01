# Voice effects

Each voice effect is one file here, `<id>.toml`, and its id is the name of the file. The filter on the microphone runs
the chain of the effect: the app writes each stage for the rate of the microphone.

```toml
order = 4
group = "ambiente"
compensation_db = 2.7
name = {pt = "Eco", en = "Echo"}
stage = [{kind = "delay", seconds = 0.28, feedback = 0.45, mix = 0.4}]
```

- `order`: the place of the effect in the list, an integer. No two effects share one.
- `group`: the id of its group: `radio`, `ambiente` or `personagem`.
- `compensation_db`: the gain after the chain, in dB, so that the effect neither drops nor blows up the voice. Then the
  filter levels the voice to the loudness it had before the effect, by 20 dB at most.
- `name`: the name on the screen, in `pt` and `en`.
- `stage`: the chain, one table per stage in the order the voice goes through them, with its `kind` and its numbers.
- `look`: optional, a table with the face of the pedal on the screen. Nothing reads it yet.

| `kind` | Numbers |
|---|---|
| `peak`, `low_shelf`, `high_shelf` | `hz`, `gain_db`, `q` |
| `lowpass` | `hz`, first order: 6 dB an octave |
| `gain` | `db` |
| `compressor` | `threshold_db`, `ratio`, `attack_ms`, `release_ms` |
| `limiter` | `threshold_db`, `release_ms` |
| `distortion` | `drive_db` |
| `bitcrush` | `bits` |
| `delay` | `seconds`, `feedback`, `mix` |
| `chorus` | `rate_hz`, `depth`, `delay_ms`, `feedback`, `mix` |
| `phaser` | `rate_hz`, `depth`, `hz`, `feedback`, `mix` |

Each kind does what a plugin of pedalboard did in v0.7.0, such as `PeakFilter` for `peak`, and each number is rounded
to a 32-bit float, as pedalboard kept it. A filter at 0.49 of the rate or above leaves the chain. A chain of more than
32 stages does not fit in the filter.

A new effect is one file here, in a PR of `Kind: voice-effect`, with no test: `effects_test.py`, one folder up, loads
each effect and writes its preset.
