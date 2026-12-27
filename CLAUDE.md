# TrainControl

A single-file web app (`index.html`) that lets children drive a brick train slowly over Bluetooth. No build step and no dependencies. See `README.md` for use and `REQUIREMENTS.md` for the design language, requirements and Bluetooth commands, and `PROGRAMMING.md` for the program view.

## Rules

- Never send more than 76 of 255 (30%) to the motor. `MAX_BYTE` enforces this just before each command is sent.
- Stop always wins: it is sent ahead of everything else and must work from every state.
- Raise `VERSION` in `index.html` with every change, and tell the user which number to look for.
- Run `python tests/test_app.py` and `python tests/test_program.py` before every push. Every line must say PASS.
- Keep everything in one file. It must fit an iPhone 8 screen inside Bluefy (about 375 x 553 pt) without scrolling.
- The repository is public. Don't add personal details.

## Hub facts

- The hub is named `JG_JMC-7034`, normally used with the XP Block app. The motor is on port A.
- Service `FFF0`, commands to `FFF2` with response, battery notifications on `FFF1`. The app doesn't use them, because the reported percentage never changed on the real hub.
- The hub ignores drive commands until it has received a Stop after being switched on.
- According to other projects it has no safety timeout: the motor can keep running if the connection drops.
- It switches itself off after about 10 minutes without commands.

## Tested on the real hub (27 December 2026)

- Speed values 1 to 48 all give the same speed on port A. That is the hub's minimum, and it is faster than an original LEGO train.
- So app steps 1 to 3 (values 3, 20 and 38) are the same speed, and step 4 (59) probably is too.
- Not yet reported: whether 76, 120, 180 and 255 are faster than 48, and how smoothly Rangiermode runs.

## Status

- Version 7 adds the program view and the hold slider. Neither has been tried on the real train yet.
- The step runner only picks the wanted position. The one send loop stays the only place that writes to the hub.
- Hold Forward or Reverse for a slider; letting go stops. Its slowest position is Rangiermode, which the snail in a program also uses. It pulses the motor, 150 ms on and 50 ms off by default.

## Next steps

1. Compare 48, 76, 120, 180 and 255 on the track to learn which speeds the hub really has.
2. Rework the five steps. The likely approach is pulsing, with a different pause for each step.
3. If pulsing is too jerky: diodes in the motor cable, or a LEGO Powered Up hub.
