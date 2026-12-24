# House of Stuart 0.2.5

Refresh the catalog flag to match the in-game artwork. Keep the existing Dominion fix and gameplay unchanged.

## Release on merge

Merging this change into the upstream main branch triggers **Release House of Stuart 0.2.5**.
The workflow downloads the exact 0.2.4 release, verifies its ZIP and archive,
builds the package with the new lossless flag and checks its SHA-256 against the reviewed build.
It publishes house_of_stuart-v0.2.5 in this repository, verifies the GitHub asset and then updates
garrison-publish.json. It preserves the selection tags and refuses a superseded version
or a conflicting asset. The catalog checks opted-in updates every 30 minutes.

Actions must be enabled and the job needs permission to write repository contents.
The workflow only runs for this release script on main or by manual dispatch.
If a run is interrupted, check the Actions log and retry it on main. A matching
release can be reused without uploading a second ZIP. Do not replace release assets.

## Local build

Use Python 3.13.3 on Windows with the published 0.2.4 ZIP.
Run this from the repository root in a fresh output directory.

    python release-build/catalog.py house_of_stuart-0.2.4.zip --out dist

Expected SHA-256 for house_of_stuart-0.2.5.zip

    ba0d05791e3295cef7e96b920116b0ba3836eac422bbb6bc51403448ffbecbc7

The local build stops after validation. The publisher script is restricted to the upstream workflow.

## Previous Dominion recipe for 0.2.4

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
