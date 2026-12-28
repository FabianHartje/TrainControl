# Train remote

A one-screen web app that lets children drive a brick train at low speed. It works with two kinds of hub:

- **JG_JMC hubs:** the ones normally used with the XP Block app. Their Bluetooth name starts with `JG_JMC`.
- **LEGO Powered Up hub:** the two-port hub in LEGO City trains (88009). Tested with a simulated hub only so far.

![Driving screen](images/driving-screen.png)

## Use it

1. Host `index.html` on an https address, for example with GitHub Pages.
2. Open the page in **Bluefy** on an iPhone, or in **Chrome** on Android or a computer. Safari and Chrome on an iPhone can't use Bluetooth.
3. Close the XP Block or LEGO app, switch the hub on and tap **Connect XP Block train** or **Connect LEGO train**. With a LEGO hub, leave the LEGO remote off.

| Train is | Do this | Result |
| --- | --- | --- |
| Stopped | Tap Forward or Reverse | Step 1, keeps driving |
| Moving | Tap Forward or Reverse | One step faster or slower |
| Any | Hold Forward or Reverse | Opens a slider: up is faster forwards, down is slower and then backwards. Letting go stops |
| Any | Tap Stop | Stops |

To drive with buttons only, open the parent settings and set **Drive with** to **Buttons**. Holding then does nothing extra: each press is one step, and the train keeps driving after you let go. Set it back to **Slider** to use the slider again.

The button at the top left opens the **program view**. Children drag blocks for Forward, Reverse and Wait onto a track, and Go runs them in order. Tap a block on the track to change its time or speed, or to remove it.

![Program view](images/program-view.png)

Hold the gear for 3 seconds to open the parent settings: slider or buttons, speed steps, program, Rangiermode, motor port, direction and sounds. Each kind of hub keeps its own speeds, port and direction. If the lamp stays amber with a LEGO hub, check that the motor is plugged into the chosen port.

## Safety

The hub may keep the motor running if the Bluetooth connection drops. The app sends Stop whenever it can, but it can't guarantee it. Keep the hub's power button within reach.

The app never sends more than 30% power (76 of 255) to a JG_JMC hub, or more than 50% to a LEGO hub.

## Update it

Change `VERSION` near the top of the script in `index.html` with every update. The number is shown in the driving screen's top bar, on the start screen and in the parent settings.

## Test it

    pip install playwright
    playwright install chromium
    python tests/test_app.py
    python tests/test_program.py
    python tests/test_lego.py

The tests use a simulated hub. They don't replace a test with the real train.

## More

- `REQUIREMENTS.md`: design language, requirements and Bluetooth commands
- `PROGRAMMING.md`: the program view, where children program the train with picture blocks
- Protocol sources: [brickremote](https://github.com/surak/brickremote) and [StudRailMaster](https://github.com/ru320/StudRailMaster), and for the LEGO hub the [LEGO Wireless Protocol](https://lego.github.io/lego-ble-wireless-protocol-docs/)
