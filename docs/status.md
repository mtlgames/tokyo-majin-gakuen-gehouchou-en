# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 1. Research and recon in progress. Last build: none.
- **Done:** Step 0: rom.sha1 (3 .bin), pre-commit -> `tools/check.py` (rejects failing tests, verified), guard hook canary blocked, AGENTS.md filled, original disc 1 boots to title with `tools/routes/boot.txt` + `tools/lua/redux_getlocl.lua` (PCSX-Redux GetlocL hang workaround, docs/re/emulator.md). Discs unpacked to `work/disc{1,2,3}/tree` (dumpsxiso).
- **Next:** Phase 1 recon: prior patches, file formats (MFP/FPK/RPK/MTP), text encoding, pointers, graphics-text survey.
- **Open bugs:** none.
- **Waiting on the user:** keyboard input in the PCSX-Redux window not tested by hand (headless scripted input works).
