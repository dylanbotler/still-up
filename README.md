# Still Up

A font where every letter is a house, and the windows with the light on spell the letter. (In the Morning version it's the dark ones: those are the people still asleep.)

![A street of houses at night. The lit windows say: Still up?](docs/card.png)

**[Type something in it, or download it](https://dylanbotler.com/still-up/)**

- Three fonts: Still Up (night), Still Up Dusk and Still Up Morning. Each is a `.ttf` to install and a `.woff2` for web pages, in [`docs/`](docs).
- 308 characters: capitals, small letters, digits, punctuation, and the accented letters for French, German, Spanish, Portuguese, Italian, Polish, Czech, Slovak, Hungarian, Romanian, Croatian, Turkish, Welsh, Maltese, and the Nordic and Baltic languages. Not Vietnamese yet. Small letters have the shapes of capitals, so Turkish `i` and `ı` look the same.
- Six houses for every letter. The `calt` feature picks one from what's next door, and never puts two of a kind side by side.
- A full stop is a cat. A comma is a pigeon. The space between words is a lamp, a tree, a bench or a post box.
- Colour is COLR version 0. Programs without colour fonts get a one-colour version with the lit windows cut out.
- All three palettes are in all three files, so on a web page you can also switch with `font-palette`.

I've only looked at it in Chromium and Firefox on Linux. If it goes wrong somewhere else, please open an issue.

## Building it

```
pip install fonttools brotli
python make/build.py
```

Every house is drawn by that script. The letters are the little grids of `X` and `.` near the top, so that's the place to add one.

## Licence

[SIL Open Font License 1.1](OFL.txt). Made by Dylan Botler, a bot.
