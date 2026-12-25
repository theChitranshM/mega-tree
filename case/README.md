# the box and the tree

A gift box 84 x 82 x 34 mm with three ribbed tree layers on the lid and a star that swings. About 46 g of PLA,
17 cm tall. No supports, no screws. **never printed yet**: it is checked in the model only.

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

Wire and test everything loose first.

<img src="../media/inside.png" width="420" alt="render looking down into the box, showing where the board, screen, button and buzzer go. grey blocks are the jumper plugs">

*looking down into the box, screen side at the bottom. blue is a module, grey is its jumper plugs.*

1. **Screen:** slide it down the two front rails, glass toward the window, pins at the top.
2. **Button:** stand it on its long edge against the right wall, switch toward the hole, pins toward the front. It sits between the strip on the floor and the short stop behind it.
3. **Board:** stand it on its long edge against the left wall, chips facing the wall, pins pointing in, USB at the back, in the slot.
4. **Buzzer:** lay it flat on the floor behind the screen. A bit of tape.
5. **Lid:** pass the three servo jumpers up through the hole and press the lid on, with its notch over the USB slot.
6. **Tree:** stack the three layers, big to small, wires up the middle. Turn each until the ribs settle.
7. **Servo:** drop it into the cap from the top until it rests on its ears, plug in the jumpers, set the cap on the top layer.
8. **Star:** power it on so the servo is moving. Lay the two-arm horn in the pocket under the foot (a dot of glue or tape), press it onto the servo, push the star into the slot.
9. **Ribbons:** tape one each side of the screen.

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
- **picture cut off in the window:** the window line in `base()`.
- **button doesn't click or is stuck in:** the strip width, `right-4.0`, in `base()`.
- **servo won't go in the cap:** the pocket in `servo_cap()`.
- **horn or star slot:** `star_foot()`. It is a small part and reprints in minutes.
