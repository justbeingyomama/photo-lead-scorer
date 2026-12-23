# Photo Lead Scorer

Find the property listings whose photos need work.

If you sell photography, staging, or listing marketing, weak photos are a buying signal. This tool checks each listing's photos and puts the ones that need help at the top, with the reason. The reason gives you an honest first line for your message.

This is a generic version of a tool I built for an in-house marketing team. The sample listings are made up, and code draws the sample rooms.

## How it decides

1. **Measurements** catch clear problems for free: dark, blurry, upright, washed out, or placeholder cards.
2. **Claude** can judge the rest by looking at framing, light, and clutter. This step is optional.

Verdicts are `no photos`, `weak`, `mixed`, `unclear`, and `good`.

## Try it

You need Python 3.10 or later.

```bash
pip install -r requirements.txt
python3 examples/make_samples.py
python3 -m photo_scorer examples/listings.csv
```

To let Claude judge the unclear ones:

```bash
pip install -r requirements-claude.txt
export ANTHROPIC_API_KEY=your-key
python3 -m photo_scorer examples/listings.csv --judge claude
```

This option sends a small copy of up to six photos per unclear listing to Anthropic.

## Use your own listings

Make a CSV with a `listing` column and a `photos` column that names a folder. Other columns are kept. Use photos you have permission to use.

## Choices I made

- **Measurements never say "good".** A bright phone snapshot passes every measurement and still looks careless. Without Claude, those listings are marked `unclear`.
- **Unsure means `mixed`.** Telling someone their good photos are bad costs you the lead.
- **A missing folder stops the run.** Otherwise a typing mistake would look like a listing with no photos.

## Limits

- The tool does not collect listings or photos.
- The limits were tuned on real estate photos. Check a sample by eye before you use the results.

## Tests

```bash
python3 -m unittest discover -s tests
```
