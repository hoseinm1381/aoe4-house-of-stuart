# House of Stuart 0.2.4 candidate

The recipe builds on the same [0.2.2 ZIP](https://github.com/hoseinm1381/aoe4-house-of-stuart/releases/tag/house_of_stuart-v0.2.2)
used for 0.2.3. It applies the 0.2.3 flags and adds the Dominion fix. Run these
commands from the repository root with Python 3.11+ and Garrison's
`sga-archiver` 0.3.0 on PATH. The optional Python package `lupa` enables
the Lua 5.3 lookup test.

```sh
python release-build/test_build.py
python release-build/build.py house_of_stuart-0.2.2.zip --out dist
```

The builder verifies the input ZIP and SGA, checks each changed member and
reads back the output ZIP. Compared with 0.2.3, the only changed SGA members
are the civilization dispatcher and its hash in `garrison/civilizations.json`.

## Check Dominion in a skirmish

Start a Standard Skirmish with House of Stuart against a House of Stuart AI,
Tuning Pack set to None and Dominion checked under Win Conditions. After
pressing Play, verify that the Monarch objective appears and the local
Monarch can move. The SCAR log should contain two `STUART_DOMINION_KING`
lines. For a control run, clear Dominion before starting a new match.
