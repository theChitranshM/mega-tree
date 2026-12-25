<div align="center">

# mega tree

gift 5 of the gifts i'm building for myself. the last one.

**we didn't make it to 24. obviously.**

<img src="media/hero.png" width="360" alt="render of a small blue and white christmas tree with a red star, standing on a red gift box with a screen in the front">

*render, not a photo. it's about 17 cm tall.*

</div>

## what it does

<img src="media/screen.gif" width="528" alt="the little screen: a pixel christmas tree with blinking baubles, presents under it and snow falling">

*drawn by the firmware's own drawing code.*

| you | it |
|---|---|
| plug it in | `MERRY CHRISTMAS` `GIFT 5/5`, then the tree and the snow |
| nothing | jingle bells on a loop, quietly. the star on top swings and doesn't stop |
| press the button | shuts the jingle up. press again, it's back |

## the kit

| part | exactly what |
|---|---|
| board | ESP32-WROOM-32 dev board, 30 pin, USB-C (i used the ELEGOO one) |
| screen | 0.96" OLED, SSD1306, I2C, 4 pins, **pins already soldered on** |
| star motor | SG90 servo and the two-arm horn that comes with it |
| sound | KY-006 **passive** buzzer module. an active one can't play a tune |
| button | KY-004 button module. this and the buzzer come in any "37 in 1" sensor kit |
| wires | 11 dupont jumpers: 8 female-female, 3 male-female |
| power | a usb-c cable that carries **data**, then any usb charger or power bank |
| box and tree | about 46 g of PLA in red, blue and white. [files here](case/) |

no soldering. no breadboard. no libraries. no screws or glue: the case pushes together.

## what's actually tested

- **tested:** both sketches compile for the ESP32 (core 3.3.12). the screen above is the real drawing code, run on a computer.
- **tested:** in the model, every printed part is watertight, each module and its jumper plugs fit in the box without touching each other or the plastic, and the three tree layers stack without clipping.
- **tested on hardware, in an earlier gift:** using D26 and D33 as grounds for a button and a buzzer ([don't press button](https://github.com/theChitranshM/dont-press-button)).
- **not tested yet:** this firmware has never been on a board and this case has never been printed. this line changes when that does.

## build it

### 1. wire it (10 minutes)

unplugged, module pin to board pin. two board pins are used as grounds, so you don't need a breadboard.

| module | module pin | board pin | jumper |
|---|---|---|---|
| screen | VCC | 3V3 | female-female |
| screen | GND | GND (the one next to 3V3) | female-female |
| screen | SCL | D22 | female-female |
| screen | SDA | D21 | female-female |
| button | S | D27 | female-female |
| button | - | D26 | female-female |
| buzzer | S | D25 | female-female |
| buzzer | - | D33 | female-female |
| servo | orange | D13 | male-female |
| servo | red | VIN | male-female |
| servo | brown | GND (the one next to VIN) | male-female |

the middle pin on the button and the buzzer stays empty.

> [!WARNING]
> read the labels on your screen before you power it. some are printed `GND VCC SCL SDA`, some `VCC GND SCL SDA`. swapped is how they die.

### 2. put the christmas in (2 minutes)

plug the board into your computer, then:

```bash
git clone https://github.com/theChitranshM/mega-tree.git
```

```bash
./mega-tree/flash.sh
```

it finds the board, gets the flashing tool if you don't have it, and installs the prebuilt firmware. mac and linux, needs python 3.

jingle, snow, star moving. **that's the build.** do this with everything loose, before any of it goes in the box.

### 3. put it in the tree

<img src="media/exploded.png" width="300" alt="render of the parts pulled apart, from the box up to the star">

three print files, one per colour. plates and assembly are in [`case/`](case/).

## make it yours

- **the picture** is one file, [`firmware/megatree/scene.h`](firmware/megatree/scene.h): the greeting, the label, the presents, the snow.
- **the tune, volume and star** are at the top of [`megatree.ino`](firmware/megatree/megatree.ino). `VOLUME` is out of 1023. `SWEEP_LO`, `SWEEP_HI` and `SWEEP_STEP` set how far and how fast the star swings.
- **to upload your changes:** Arduino IDE, `esp32` boards package by Espressif, board `ESP32 Dev Module`, open `firmware/megatree/`.
- **the gif** is rebuilt with `tools/gif.sh`.

## when it doesn't

- **no board found** · different cable. it's the cable
- **something's dead** · flash `firmware/hwtest/` and open serial at 115200. it tells you if the screen answers and shows the button, while chirping the buzzer and moving the servo
- **black screen** · SDA and SCL are swapped, or VCC and GND are
- **the buzzer only clicks or gives one note** · that's an active one. you want the passive one
- **it restarts when the star moves** · the servo is pulling too much from your usb port. use a wall charger
- **the power bank switches itself off** · some do that for small loads. use another, or a charger
- **it won't stop playing jingle bells** · that's the button

---

by [chitransh](https://github.com/theChitranshM). code is MIT. the font is the classic Adafruit_GFX 5x7, BSD. jingle bells is from 1857, public domain.
