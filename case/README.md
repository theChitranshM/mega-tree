# the box and the tree

A gift box 84 x 82 x 34 mm with three ribbed tree layers on the lid and a star that swings. About 46 g of PLA,
17 cm tall. No supports, no screws, no glue, no tape: everything pushes or slots in. **never printed yet**: it is checked in the model only.

## print it

One file per colour, so there are no colour changes and nothing is purged. Parts are already laid out, by layer.

| load | open | what's on it | plastic |
|---|---|---|---|
| red | `tree_plate_1_red.3mf` | box, lid, star, star foot | about 29 g |
| blue | `tree_plate_2_blue.3mf` | bottom and middle tree layer | about 10 g |
| white | `tree_plate_3_white.3mf` | top layer (the snow), servo cap, two ribbons | about 7 g |

Set in the files: 0.28 mm layers, 2 walls, 5% infill, 0.4 mm nozzle, Arachne walls (the tree layers are one
0.6 mm line), no supports, no brim. Check your slicer kept them. Made on a Creality K2 (260 mm bed).
Weights are from the model. Print times are not listed because nobody has printed it.

Every part is also here as its own STL. Print the lid with its big flat face down.

## put it together

Wire and test everything loose first. Push straight and gently: the grips are tight by about 0.1 mm.

<img src="../media/inside.png" width="420" alt="render looking down into the box, showing where the board, screen, button and buzzer go. grey blocks are the jumper plugs">

*looking down into the box, screen side at the bottom. blue is a module, grey is its jumper plugs.*

1. **Screen:** slide it down the two front rails, glass toward the window, pins at the top. The bumps hold it flat.
2. **Button:** push it down into the groove on the right, switch toward the hole, pins toward the front.
3. **Board:** push its two ends down into the grooves by the left wall, chips facing the wall, pins pointing in, USB at the back, in the slot.
4. **Buzzer:** push it down flat between the four little posts, pins toward the front.
5. **Lid:** pass the three servo jumpers up through the hole, then push the lid down inside the walls until it sits on the corner ledges. The notch goes at the USB corner.
6. **Tree:** push the big layer down over the ring on the lid, then stack the other two, wires up the middle. Turn each until the ribs settle.
7. **Servo:** push it down into the cap until its ears sit flat, plug in the jumpers, push the cap into the top layer.
8. **Star:** power it on so the servo is moving. Push the two-arm horn's hub into the pocket under the foot, push the foot onto the servo, push the star into the slot.
9. **Ribbons:** push their pegs into the holes each side of the screen.

## if something doesn't fit

Every size is near the top of its function in [`source/tree_case.py`](source/tree_case.py). Change a number, then:

```bash
blender -b -P case/source/tree_case.py
```

```bash
python3 case/source/plates.py
```

The script re-checks that the modules fit and the parts are watertight.

- **screen rails too tight or loose:** the `14.25` and `12.9` in `base()`.
- **a grip is too tight or too loose:** the bumps are the small `disc(...)` lines in `base()`, `servo_cap()` and `star_foot()`. A bigger radius grips harder.
- **board groove:** the `3.35` and `5.0` in `base()`.
- **picture cut off in the window:** the window line in `base()`.
- **button doesn't click or is stuck in:** the strip width, `right-4.0`, in `base()`.
- **servo won't go in the cap:** the pocket in `servo_cap()`.
- **horn or star slot:** `star_foot()`. It is a small part and reprints in minutes.
