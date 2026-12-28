# Kids’ train controller: design language and requirements

Last updated: 28 December 2026

The app is a one-screen remote for a brick train: Forward on top, Stop in the middle, Reverse at the bottom, and never more than 30% power, or 50% on a LEGO hub. A second view lets children program the train with picture blocks: see `PROGRAMMING.md`. It replaces XP Block for the kids and controls the motor on port A of the hub `JG_JMC-7034`. Since version 8 it also drives trains with a LEGO Powered Up hub.

- **Users:** children drive the train; a parent connects it and changes settings.
- **Speed:** five steps in each direction, from 1% to 30%, or to 50% on a LEGO hub.
- **Known limit:** in testing on 27 December, 1% was still faster than an original LEGO train. Values 1 to 48 of 255 all ran at the same speed, so the hub has a fixed minimum. Only pulsing or a hardware change can go slower.

## Design language

A child who can’t read should be able to drive the train, and stop it, without help.

### Principles

1. **Stop always wins.** With the buttons it is the tallest, in the middle, always visible and never disabled. With the slider, letting go is Stop.
2. **No reading needed.** Shape, colour and position carry the meaning. Words appear only for parents.
3. **One tap, one step.** Tapping is enough to do everything. Holding a direction button adds Rangiermode, and the slider and the program view add dragging, but tapping works there too.
4. **Show what the train was told.** The lit dots always match the last command the hub accepted.
5. **Calm, not flashy.** The train is the toy; the screen is only the remote.

### Main screen

![Kids' view](images/driving-screen.png)

Program button, slider or buttons switch, connection, version, settings\
Settings open after a 3-second hold\
Forward, shown at step 3 of 5\
Each tap fills one more dot\
Stop, from any speed in one tap\
Its octagon shape is unique on the screen\
Reverse, with the same five steps\
While going forward, it slows the train

### Colour

| Role | Colour | Used for | Contrast with white symbols |
| --- | --- | --- | --- |
| Go green | `#1B7F4B` | Forward | 5.0 : 1 |
| Signal red | `#C62828` | Stop and connection lost | 5.6 : 1 |
| Track blue | `#1D5FA8` | Reverse | 6.5 : 1 |
| Cream | `#FFF6E5` | Background | Not used behind white |
| Ink | `#1F2A37` | Text and icons on cream | Not used behind white |
| Lamp amber | `#F2A900` | Connecting, the Wait block, the current program step | Ink symbols only |

Colour never works alone: each button also has its own shape and place, so the app works for colour-blind children.

### Shape and icons

- **Forward:** rounded block with an upward triangle.
- **Stop:** octagon with a white square.
- **Reverse:** rounded block with a downward triangle.
- **Speed:** five dots inside each direction button, filled from left to right.
- Corners are 28 pt on buttons. Shapes are flat with no brand logos or brick artwork.

### Size and type

- Direction buttons are full width and at least 140 pt high. Stop is at least 160 pt high.
- Buttons are at least 16 pt apart, so a small thumb doesn’t hit two.
- Type is the phone’s own rounded system font: 22 pt semibold for titles, 17 pt for parent text.

### Motion, touch and sound

- A pressed button shrinks to 96% for 100 ms. Nothing else moves unless its state changes.
- Each step gives a light vibration, and Stop gives a strong one, where the phone supports it.
- Sound is off by default. A parent can turn on a short click for steps and a low tone for Stop.

## Controls and behaviour

The train is always in one of 11 positions: five reverse steps, Stop, and five forward steps. Forward moves one position up, Reverse moves one position down, and Stop jumps straight to the middle.

| Train is | Tap Forward | Tap Stop | Tap Reverse |
| --- | --- | --- | --- |
| Stopped | Forward step 1 | Stays stopped | Reverse step 1 |
| Forward, step 1 | Step 2 | Stops | Stops |
| Forward, steps 2–4 | One step faster | Stops | One step slower |
| Forward, step 5 | Stays at step 5 | Stops | Step 4 |
| Reverse, step 1 | Stops | Stops | Step 2 |
| Reverse, steps 2–4 | One step slower | Stops | One step faster |
| Reverse, step 5 | Step 4 | Stops | Stays at step 5 |

This also lets a child slow down gently without stopping. After any stop, the app waits 0.5 seconds before it accepts a direction, so the motor never switches straight from forward to reverse.

### Slider or buttons

A picture button in the driving screen’s top bar switches between two ways to drive. Like the program button, it shows what a tap changes to: two stacked blocks for buttons, a track with a knob for the slider.

- **Buttons**, the default: Forward, Stop and Reverse, as in the table above. Holding Forward or Reverse for 0.35 seconds or longer from standstill drives in Rangiermode until the finger lifts, then the train stops. While the train is moving, a press of any length is one step.
- **Slider:** one large slider takes the place of all three buttons. Letting go stops the train, so this screen needs no Stop button.

![Slider](images/slider-screen.png)

- The slider has 13 positions: Stop in the middle, then Rangiermode and the five speed steps in each direction. Up is forwards, down is backwards.
- Dragging the knob or touching a mark changes the speed at once.
- Letting go springs the knob back to the middle and stops the train at once. So does losing the touch.
- Between forwards and backwards the app still sends Stop for 0.5 seconds. This protects the motor.
- The knob shows where the slider is set. The bright marks show the last command the hub accepted.
- Every other stop, such as a lost connection, also puts the knob back. A finger that is still down then does nothing until it touches again.

### Rangiermode

Rangiermode is the slowest way to drive: a long press on the buttons, or the first mark from the middle on the slider. The motor gets short pushes at low power with pauses between them, so the average speed can fall below the hub’s own minimum.

- The first dot blinks and the top bar shows “Rangiermode”.
- Starting values are 1% power, a 150 ms push and a 50 ms pause. A parent can change all three.

## Requirements

**Must** items are needed for the first version. **Should** items can follow.

### Driving

| ID | Requirement | Priority |
| --- | --- | --- |
| D1 | The driving view has only Forward, Stop and Reverse, or only the slider. Two picture buttons in the top bar open the program view and switch between slider and buttons. | Must |
| D2 | Taps follow the table in Controls and behaviour. | Must |
| D3 | No setting, tap or error can send a speed above 30% (76 of 255) on a JG_JMC hub, or above 50% on a LEGO hub. The limit is checked again just before each command is sent. | Must |
| D4 | The dots show the current step within 100 ms of the hub accepting it. | Must |
| D5 | The app starts at Stop every time it opens or connects. | Must |
| H1 | The slider replaces Forward, Stop and Reverse on the screen. Taking hold of the knob changes nothing by itself. | Must |
| H2 | Sliding up is faster forwards and sliding down is slower, sent to the hub at once. The ends are step 5 in each direction. | Must |
| H3 | Sliding past the middle reverses, with 0.5 seconds of Stop first. | Must |
| H4 | Letting go stops the train and puts the knob in the middle. So does losing the touch, the connection or the screen. | Must |
| H5 | After any stop, a finger still on the slider does nothing until it touches again. | Must |
| C1 | A child can switch between buttons and slider with one tap on the driving screen. Buttons are the default. | Must |
| C2 | With the buttons, a long press from standstill is Rangiermode, and letting go stops the train. | Must |
| C3 | The choice is kept on the phone and is the same for both kinds of hub. | Must |
| C4 | Switching stops the train. | Must |

### Safety

The hub has no safety timeout according to the StudRailMaster project: if the connection drops, the motor keeps running.

| ID | Requirement | Priority |
| --- | --- | --- |
| S1 | Stop is sent ahead of any waiting command and repeated until the hub confirms it. | Must |
| S2 | The app sends Stop when it is closed, hidden or disconnected by the user. | Must |
| S3 | If the connection is lost, the screen turns red and shows a hand catching a train. | Must |
| S4 | After a lost connection the app keeps trying to reconnect, sends Stop first and stays at Stop. | Must |
| S5 | The screen stays awake while the train is connected. | Must |
| S6 | After 5 minutes without a tap, the app stops the train. | Should |

S2 can’t be guaranteed: the phone may cut the app off before Stop is sent. A parent should know where the hub’s power button is.

### Connecting and parent settings

| ID | Requirement | Priority |
| --- | --- | --- |
| P1 | A parent connects with one button for each kind of hub. The first lists only devices whose name starts with `JG_JMC`, the second only LEGO Powered Up devices. | Must |
| P2 | Settings open only after holding the gear icon for 3 seconds. | Must |
| P3 | A parent can change the speed of each step between 1% and 30%, or 50% on a LEGO hub. A step can’t be slower than the one before it. | Must |
| P4 | A parent can swap forward and reverse, in case the motor is mounted backwards. | Must |
| P5 | Settings are kept on the phone between uses. | Must |
| P8 | Each kind of hub keeps its own speed steps, Rangiermode values, port and direction, so switching trains needs no new setup. | Must |
| P7 | A parent can choose port A, B, C or D, or A or B on a LEGO hub. The default is A. | Should |

### Quality

| ID | Requirement | Priority |
| --- | --- | --- |
| Q1 | The app runs on the parent’s iPhone and on Android phones. | Must |
| Q2 | Once loaded, it works without internet. | Should |
| Q3 | It has no accounts, adverts, tracking or data collection. | Must |
| Q4 | Every control has a spoken label for screen readers. | Must |
| Q5 | The kids’ view fits one portrait screen without scrolling, from 320 pt wide. | Must |

## Bluetooth specification

The app connects to the hub over Bluetooth Low Energy. The two kinds of hub use different commands.

### JG_JMC hub

The app writes 11-byte commands.

- **Service:** `FFF0`
- **Commands:** written to `FFF2`, always with response. The hub ignores writes without response.
- **Battery:** the hub reports it as notifications on `FFF1`, in the form `5A 6B 01 00 01 <battery %> <checksum>`. The app doesn't show it: on the tested hub the number never changed while the battery ran down.
- **After connecting:** send Stop first. The hub ignores drive commands until it has received one.
- **While connected:** repeat the current command every 200 ms. Never queue old commands; only the newest one counts.

### JG_JMC commands for port A

| Step | Power | Value of 255 | Forward | Reverse |
| --- | --- | --- | --- | --- |
| Stop | 0% | 0 | `5A6B0200050000000001CD` | Same |
| 1 | 1% | 3 | `5A6B0200050103000001D1` | `5A6B0200050203000001D2` |
| 2 | 8% | 20 | `5A6B0200050114000001E2` | `5A6B0200050214000001E3` |
| 3 | 15% | 38 | `5A6B0200050126000001F4` | `5A6B0200050226000001F5` |
| 4 | 23% | 59 | `5A6B020005013B00000109` | `5A6B020005023B0000010A` |
| 5 | 30% | 76 | `5A6B020005014C0000011A` | `5A6B020005024C0000011B` |

These step speeds are starting values. On the tested hub, steps 1 to 3 run at the same speed and step 4 probably does too, so the steps need reworking. Set the final ones with the train on the track and its wagons attached.

### JG_JMC command layout

`5A 6B 02 00 05` · direction AB · speed AB · direction CD · speed CD · hub slot (`01`) · checksum

- Direction on port A is `01` for forward and `02` for reverse.
- The checksum is the sum of all bytes before it, keeping only the last two hex digits.
- Ports A and B share one speed value, as do C and D.

Sources: [brickremote](https://github.com/surak/brickremote) and [StudRailMaster](https://github.com/ru320/StudRailMaster), two independent open-source projects for this hub family.

### LEGO Powered Up hub

- **Service:** `00001623-1212-EFDE-1623-785FEABCD123`
- **Commands and reports:** both on `00001624-1212-EFDE-1623-785FEABCD123`. Commands are written without response, reports arrive as notifications.
- **While connected:** the same loop as for the other hub, with Stop first and a repeat every 200 ms.

`08 00 81` · port (`00` for A, `01` for B) · `11` · `51 00` · power

- Power is a signed percentage: `32` is 50% forward, `CE` is 50% reverse, `00` is Stop and lets the motor roll out.
- `11` means run at once and report back. The hub answers with `05 00 82` · port · status.
- That report is what "the hub accepted it" means for the dots, for Stop and for program times. Once a port has reported, three missing reports in a row count as a lost connection, and the red screen stays until the hub confirms Stop.
- If a port has never reported, the lamp stays amber. The usual cause is a motor in the other port.

| Step | 1 | 2 | 3 | 4 | 5 | Rangiermode |
| --- | --- | --- | --- | --- | --- | --- |
| Power | 25% | 31% | 37% | 43% | 50% | 30%, 150 ms on, 50 ms off |

From standstill the motor first gets 250 ms at 40% or more, because a standing train needs more power than a rolling one. Stop ends that push at once.

These speeds are guesses, not measurements. One [builder's report](https://www.eurobricks.com/forum/forums/topic/185530-slowing-down-train-motors/) says the motor turns from about 20% without a load but needs at least 40% to start a loaded train. That is why this hub's limit was raised from 30% to 50%. Set the final ones on the track. It is unknown whether the motor stops when the connection drops, so the red screen treats it as still running.

Sources: [LEGO Wireless Protocol](https://lego.github.io/lego-ble-wireless-protocol-docs/) and [node-poweredup](https://github.com/nathankellenicki/node-poweredup).

## Acceptance tests

The first version is ready when all of these pass with the real train on the track.

- [ ] Five taps on Forward go through all five steps, and a sixth changes nothing.
- [ ] Stop halts the train from every step in both directions.
- [ ] Reverse from forward step 3 slows the train to a stop before it runs backwards.
- [ ] With all steps set to the maximum, no command sent has a speed above 76.
- [ ] Locking the phone while driving stops the train. Repeat 10 times and note any failure.
- [ ] Walking out of range shows the red screen. On return, the train stops and stays stopped.
- [ ] The slider drives faster, slower and backwards, and letting go stops the train.
- [ ] Holding Forward or Reverse from standstill drives in Rangiermode, and letting go stops the train.
- [ ] A LEGO train connects, starts at step 1, gets faster up to step 5 and stops from every step in both directions.
- [ ] A child can start, slow and stop the train without being told how.

## Open decisions

1. **Where does the app run?** Decided on 27 December: a web app, because it works on both phone types without an app store. Safari has no Bluetooth access, so the iPhone needs a browser that adds it, such as Bluefy. A native iPhone app avoids that but needs a Mac with Xcode.
2. **Should Reverse slow the train first?** This document says yes. The alternative is that Reverse stops the train at once.
3. **Is 1% slow enough on the track?** If not, Rangiermode goes slower. It is untested on the real train and may be jerky.

## Not in the first version

Several trains at once, lights and sounds on the hub, more than one saved program, and a handheld remote.
