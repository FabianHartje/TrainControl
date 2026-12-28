# TrainControl

A single-file web app (`index.html`) that lets children drive a brick train slowly over Bluetooth. No build step and no dependencies. See `README.md` for use and `REQUIREMENTS.md` for the design language, requirements and Bluetooth commands, and `PROGRAMMING.md` for the program view.

## Rules

- Never send more than 76 of 255 (30%) to the JG_JMC hub, or more than 50% to the LEGO hub. The user raised the LEGO limit from 30% on 28 December 2026. `MAX_BYTE` and `MAX_PERCENT` enforce this just before each command is sent.
- Stop always wins: it is sent ahead of everything else and must work from every state.
- Raise `VERSION` in `index.html` with every change, and tell the user which number to look for.
- Run `python tests/test_app.py`, `python tests/test_program.py` and `python tests/test_lego.py` before every push. Every line must say PASS.
- Keep everything in one file. It must fit an iPhone 8 screen inside Bluefy (about 375 x 553 pt) without scrolling.
- The repository is public. Don't add personal details.

## JG_JMC hub facts

- The hub is named `JG_JMC-7034`, normally used with the XP Block app. The motor is on port A.
- Service `FFF0`, commands to `FFF2` with response, battery notifications on `FFF1`. The app doesn't use them, because the reported percentage never changed on the real hub.
- The hub ignores drive commands until it has received a Stop after being switched on.
- According to other projects it has no safety timeout: the motor can keep running if the connection drops.
- It switches itself off after about 10 minutes without commands.

## LEGO hub facts

- LEGO Powered Up hub 88009, found by its service `00001623-…`, not by name. One characteristic, `00001624-…`, takes writes without response and sends notifications.
- The app asks for a report (`0x82`) on every motor command and treats it as the hub's confirmation. See `openLego`.
- Bluefy is reported not to support `manufacturerData` filters, so the LEGO picker can also list other LEGO hubs and the LEGO remote.
- The two kinds of hub have separate connect buttons. Version 8 used one picker with both filters, and the JG_JMC train was reported as no longer supported. The likely cause, not confirmed, is that Bluefy then searches by service only.
- A LEGO train starts with a short push of at least `START_PERCENT`.
- Not tried on a real LEGO hub. The default speeds (25 to 50%), which way is forward, and what the motor does when the connection drops are all unknown.

## Tested on the real JG_JMC hub (27 December 2026)

- Speed values 1 to 48 all give the same speed on port A. That is the hub's minimum, and it is faster than an original LEGO train.
- So app steps 1 to 3 (values 3, 20 and 38) are the same speed, and step 4 (59) probably is too.
- Not yet reported: whether 76, 120, 180 and 255 are faster than 48, and how smoothly Rangiermode runs.

## Status

- Version 11: a picture button on the driving screen switches between the buttons (the default) and a permanent slider that replaces all three (`cfg.lever`). Letting go springs the slider back and stops the train, so the user wants no Stop button there. The user wants this switch on the kids' screen, not in the parent settings. It is shared by both kinds of hub.
- Version 9 gives each kind of hub its own connect button and adds the LEGO starting push.
- Version 8 adds the LEGO Powered Up hub. Each kind of hub has its own speeds, port and direction (`TUNING`).
- Version 7 adds the program view, not tried on the real train yet. Its hold slider was replaced in version 11.
- The step runner only picks the wanted position. The one send loop stays the only place that writes to the hub.
- Hold Forward or Reverse from standstill for Rangiermode; letting go stops. It is also the slider's first mark and the snail in a program. It pulses the motor, 150 ms on and 50 ms off by default.

## Next steps

1. Compare 48, 76, 120, 180 and 255 on the track to learn which speeds the hub really has.
2. Rework the five steps. The likely approach is pulsing, with a different pause for each step.
3. If pulsing is too jerky: diodes in the motor cable, or a LEGO Powered Up hub.
