# Program view: specification

Status: **proposal, not built yet**. Last updated: 27 December 2026

Children build a small program for the train by dragging picture blocks onto a track. Tapping Go runs the blocks in order on the real train. This document adds to `REQUIREMENTS.md`; everything there still applies unless listed under Changes to the existing requirements.

- **Users:** children who can't read yet build and run programs. A parent sets the limits.
- **Success:** a child puts three blocks on the track and runs them without being told how.
- **Program:** an ordered list of up to 8 steps, run once or repeated. No conditions, variables or parallel steps.

## Screen

Sizes are for the smallest target, 375 x 553 pt (iPhone 8 in Bluefy). Nothing scrolls.

| Zone | Height | While building | While running |
| --- | --- | --- | --- |
| Top bar | 44 | Drive button, connection, empty-track basket, battery, settings | Same, without the basket |
| Track | 214 | 8 places on an oval track, in 2 rows of 4 | Same, with the current step ringed |
| Tray | 84 | Forward, Reverse, Wait, Repeat | Taken over by the two buttons below |
| Buttons | 160 | Go on the left, Stop on the right | Current step on the left, a taller Stop on the right |

The track runs left to right along the top and right to left along the bottom, like a board game. Arrows on the rails show the way. With Repeat on, the last arrow lights up and closes the oval.

## Blocks

| Block | Looks like | The train |
| --- | --- | --- |
| Forward | Green, triangle up | Drives forward |
| Reverse | Blue, triangle down | Drives backwards |
| Wait | Amber, ink clock | Stands still |

- **Time** is shown as 1 to 5 upright bars, like railway sleepers. Each bar is 2 seconds. A new block has 2 bars. Dots stay reserved for speed steps in the driving view.
- **Speed** is shown as an animal on Forward and Reverse. Hare drives at one speed step, step 1 unless a parent changes it. Snail uses Rangiermode. A new block is a hare.
- **Go** is a dark railway signal with a round green lamp, so it can't be mistaken for the Forward block.
- Red and the octagon still belong to Stop alone.

The program sets time, not distance. The hub doesn't report how far the train has gone, so the same program can end in a different place when the battery is low or the train is heavier.

## Requirements

**Must** items are needed for the first version of this view. **Should** items can follow.

### Building

| ID | Requirement | Priority |
| --- | --- | --- |
| B1 | Dragging a block from the tray to the track adds it where it is dropped. Later blocks move along to make room. | Must |
| B2 | Dragging a block along the track moves it to a new place. | Must |
| B3 | While a block from the track is being dragged, the tray becomes a basket. Dropping the block there removes it. | Must |
| B4 | A block dropped anywhere else goes back to where it came from. Nothing is lost by a slip. | Must |
| B5 | Tapping a block in the tray adds it at the end, so building never requires dragging. | Must |
| B6 | Tapping a block on the track selects it. The tray then shows less time, more time, hare or snail, and the basket. Tapping it again, or tapping the empty track, brings the tray back. | Must |
| B7 | The dragged block is drawn above the finger and a gap opens where it will land. | Must |
| B8 | With 8 blocks on the track, the tray blocks fade and can't be added. | Must |
| B9 | On an empty track, a hand shows once how to drag a block. It goes away at the first touch. | Should |
| B10 | The basket in the top bar empties the track. For 5 seconds it becomes an undo arrow. | Should |
| B11 | The program and the Repeat setting are kept on the phone between uses. | Must |

### Running

| ID | Requirement | Priority |
| --- | --- | --- |
| R1 | Go runs the steps in order from the first one. After the last step the train stops and the tray comes back. | Must |
| R2 | With Repeat on, the program starts again after the last step, until Stop or R8. | Must |
| R3 | The current step has a ring, and its bars empty as the time passes. | Must |
| R4 | A step's time starts when the hub accepts its first command. Each step ends within 0.3 seconds of its set time. | Must |
| R5 | Between steps in opposite directions the app sends Stop and waits 0.5 seconds. Steps in the same direction join without a stop. | Must |
| R6 | Blocks can't be changed while the program runs. | Must |
| R7 | Go with an empty track sends nothing. The tray blocks wiggle. | Must |
| R8 | A program ends after 5 minutes without a tap, as in S6. | Must |

### Safety

| ID | Requirement | Priority |
| --- | --- | --- |
| X1 | Stop is visible in every state of this view, at least 160 pt high, and works even while another finger is dragging. | Must |
| X2 | Stop ends the whole program, not just the current step. Go starts again from the first step; there is no pause or resume. | Must |
| X3 | Switching between driving and programming stops the train. | Must |
| X4 | A lost connection, or a hidden or closed app, ends the program. It never continues by itself after a reconnect, and the blocks are still there. | Must |
| X5 | The program only chooses positions the driving view already has (Rangiermode and steps 1 to 5). The 76 of 255 limit stays in the one place where commands are made. | Must |
| X6 | While the program runs, nothing sits where Go was that reacts to a tap, so a double tap can't stop the train by accident. | Must |

### Parent settings

| ID | Requirement | Priority |
| --- | --- | --- |
| PS1 | A parent can hide the Program button. It is shown by default. | Should |
| PS2 | A parent can set the length of one bar from 1 to 5 seconds. The default is 2. | Should |
| PS3 | A parent can choose which speed step the hare uses. The default is step 1. | Must |

### Access

| ID | Requirement | Priority |
| --- | --- | --- |
| A1 | Every block has a spoken label with its place, kind, time and speed, such as "Step 2 of 4, Forward, 4 seconds, hare". | Must |
| A2 | Every touch target is at least 44 x 44 pt. Blocks are 68 x 84 pt. | Must |
| A3 | With a keyboard, the arrow keys move the selected block and Delete removes it. | Should |
| A4 | With reduced motion switched on, blocks jump into place instead of sliding. | Should |

## States

| State | Go | Stop | Drag or tap a block | Drive button | Connection lost |
| --- | --- | --- | --- | --- | --- |
| Empty track | Tray wiggles | Sends Stop | Adds a block, goes to Building | Driving view | Red screen, then Empty track |
| Building | Goes to Running | Sends Stop | Changes the program | Driving view | Red screen, then Building |
| Dragging | Not reachable with the same finger | Sends Stop, block goes back | Follows the finger | Ignored | Block goes back, red screen |
| Block selected | Goes to Running | Sends Stop | Changes or deselects | Driving view | Red screen, then Building |
| Running | Not shown | Sends Stop, goes to Building | Ignored | Stops, driving view | Red screen, then Building |

## How it fits the existing code

- A step runner sets the same wanted position that the driving buttons set. The one existing send loop stays the only place that writes to the hub, so Stop priority, repeats, Rangiermode pulses and the limit need no second version.
- Stored as JSON under its own key: `{"steps":[{"kind":"f","bars":2,"slow":false}],"repeat":false}`, with kinds `f`, `r` and `w`. Anything invalid is dropped when loading, and at most 8 steps are read.

## Screens

The design canvas shows every state. Each screen exists because of these requirements:

| Screen | Shows |
| --- | --- |
| 1 Start | P1 (unchanged) |
| 2 Driving | D1 with the new Program button, PS1 |
| 3 Rangiermode | Unchanged, except that the version number makes room for the word |
| 4 Empty track | B9, R7 |
| 5 Dragging a new block | B1, B7 |
| 6 Program built | B5, B10, B11 |
| 7 Block selected | B6 |
| 8 Moving or removing | B2, B3, B4 |
| 9 Full track with Repeat | B8, R2 |
| 10 Running | R1, R3, R6, X1, X6 |
| 11 Waiting at a step | R3 |
| 12 Connection lost | S3, X4 |
| 13 Parent settings | PS1 to PS3 |

## Acceptance tests

With the simulated hub:

- [ ] Forward 2 bars, Wait 1 bar, Reverse 2 bars sends those directions in that order, and Stop at the end.
- [ ] Forward followed by Reverse has at least 0.5 seconds of Stop between them.
- [ ] Stop at any moment, including during a drag, sends Stop next and nothing but Stop afterwards.
- [ ] With the hare at step 5 and all steps at the maximum, no command has a speed above 76.
- [ ] Losing the connection in step 2 and reconnecting leaves the train stopped and the program on the track.
- [ ] Reloading the page brings back the same blocks.
- [ ] At 375 x 553 nothing scrolls or overlaps in any state.

With the real train:

- [ ] Hare and snail look clearly different on the track.
- [ ] A child builds and runs three steps without being told how.
- [ ] A child finds Stop at once while a program runs.

## Changes to the existing requirements

To be made in `REQUIREMENTS.md` when this proposal is approved:

- **D1:** the driving view keeps its three driving controls and gains one picture button in the top bar that opens programming.
- **Principle 3:** dragging is allowed in the program view, always with a way to do the same by tapping.
- **Colour:** amber also marks the Wait block and the current step.
- **Not in the first version:** "saved routes" becomes "more than one saved program".

## Open decisions

1. **Are two speeds real on this hub?** Speed values 1 to 48 run at the same speed, so five speeds in a block would promise something the train can't do. Hare and snail depend on Rangiermode being smooth and slower on the track. If it isn't, leave the animals out.
2. **Is 2 seconds per bar right?** It depends on the size of the track. Test with the train.

## Left out on purpose

Several saved programs, repeat for only part of a program, sensors, sounds as blocks, and sharing programs.
