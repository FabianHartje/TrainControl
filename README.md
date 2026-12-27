# Train remote

A one-screen web app that lets children drive a brick train at low speed. It controls motor hubs whose Bluetooth name starts with `JG_JMC`, the ones normally used with the XP Block app.

![Driving screen](images/driving-screen.png)

## Use it

1. Host `index.html` on an https address, for example with GitHub Pages.
2. Open the page in **Bluefy** on an iPhone, or in **Chrome** on Android or a computer. Safari and Chrome on an iPhone can't use Bluetooth.
3. Close XP Block, switch the hub on and tap **Connect train**.

| Train is | Do this | Result |
| --- | --- | --- |
| Stopped | Tap Forward or Reverse | Step 1, keeps driving |
| Stopped | Hold Forward or Reverse | Rangiermode: creeps until released, then stops |
| Moving | Tap Forward or Reverse | One step faster or slower |
| Any | Tap Stop | Stops |

Hold the gear for 3 seconds to open the parent settings: speed steps, Rangiermode, motor port, direction and sounds.

## Safety

The hub may keep the motor running if the Bluetooth connection drops. The app sends Stop whenever it can, but it can't guarantee it. Keep the hub's power button within reach.

The app never sends more than 30% power (76 of 255).

## Update it

Change `VERSION` near the top of the script in `index.html` with every update. The number is shown in the driving screen's top bar, on the start screen and in the parent settings.

## Test it

    pip install playwright
    playwright install chromium
    python tests/test_app.py

The tests use a simulated hub. They don't replace a test with the real train.

## More

- `REQUIREMENTS.md`: design language, requirements and Bluetooth commands
- `PROGRAMMING.md`: proposed view where children program the train with picture blocks
- Protocol sources: [brickremote](https://github.com/surak/brickremote) and [StudRailMaster](https://github.com/ru320/StudRailMaster)
