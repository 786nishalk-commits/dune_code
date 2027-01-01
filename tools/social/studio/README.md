# Studio scenes for social pictures (Blender, free)

Copy this folder to a scratch folder and work there. Keep new scenes and pictures out of the repository until the owner approves the post.

1. `uv venv -p 3.13 v && uv pip install -p v/bin/python bpy==5.2.6`
2. `python3 tx.py` draws the words on screens, cards and tickets into `tx/` (needs playwright).
3. `v/bin/python laptop.py "$PWD/out.png" 0` makes a fast preview (under a minute). `1` instead of `0` makes the final picture (about 6 minutes, run it in the background).
4. Save it as JPG and add the headline with the "hero" style of `tools/social/make.py`.

Look: plaster wall in one colour, soft window light, one real object, one oversized card or button floating in front. `mk.py` has the wall, light, card and picture helpers; `lib.py` has the materials.

Already used, do not repeat: phone with coffee website, laptop with dashboard, kitchen ticket printer, wall calendar tiles, wooden Closed sign.
