# Yield curve interpolator

A curve with discount factors at one, three and five years does not directly tell you the factor at year two. Comparing different interpolation choices is important when debugging valuations. This reference tool exposes the method and refuses to silently extrapolate outside the input range.

## Try it

Python 3.10+; standard library only. From the repository root:

```sh
python yield_curve_interpolator.py example.json
```

In `example.json`, the 1Y and 3Y discount factors are 0.95 and 0.81. `log-discount` produces the 2Y factor `√(0.95 × 0.81)`, about **0.87721149**; its continuous zero rate is about 6.550358%. At 4Y the interpolated factor is 0.73668175 and zero rate is about 7.639982%. Both are marked `extrapolated: false`.

## Conventions and limits

Use positive, strictly increasing times in years and positive discount factors. `log-discount` interpolates `log(DF)`, then exponentiates. `linear-zero` interpolates the continuous zero rates `-log(DF)/t` before converting back to factors. Set `allow_extrapolation: true` to use nearest-edge segments and flag the results. Factors above one are allowed for negative rates. The tool does not bootstrap curves or certify no-arbitrage, smoothness, collateral conventions or market calibration.

## Develop

The script accepts a JSON filename or `-` for stdin and writes JSON to stdout. Its `run(data)` function accepts a loaded JSON object. Invalid CLI input exits with code 2.

```sh
python -m unittest discover -v
```

MIT license.
