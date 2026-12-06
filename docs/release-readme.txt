Tokyo Majin Gakuen: Gehouchou (PlayStation) - English translation v{version}
============================================================================

Unofficial fan translation of Tokyo Majin Gakuen: Gehouchou (Asmik Ace, Japan only) into English.
This zip holds the patches and an English player guide (guide/README.md: walkthrough, systems,
broadsheets, shikigami, weapons, accessories). You need your own dump of all three Japanese discs
(the Genteiban release). Do not ask for, or share, pre-patched images.

What you need (Redump, "Tokyo Majin Gakuen - Gehouchou (Japan)"), BIN/CUE:

  Tokyo Majin Gakuen - Gehouchou (Japan) (Disc 1) (You) (Genteiban).bin
    size {orig1_size} bytes
    CRC32 {orig1_crc32}
    MD5   {orig1_md5}
    SHA-1 {orig1_sha1}
  Tokyo Majin Gakuen - Gehouchou (Japan) (Disc 2) (In) (Genteiban).bin
    size {orig2_size} bytes
    CRC32 {orig2_crc32}
    MD5   {orig2_md5}
    SHA-1 {orig2_sha1}
  Tokyo Majin Gakuen - Gehouchou (Japan) (Disc 3) (Ja) (Genteiban).bin
    size {orig3_size} bytes
    CRC32 {orig3_crc32}
    MD5   {orig3_md5}
    SHA-1 {orig3_sha1}

How to patch
------------
1. Get an xdelta3 patcher: xdelta3 (command line), Delta Patcher / xdelta UI (Windows), or the online
   patcher at https://www.marcrobledo.com/RomPatcher.js/ .
2. Apply TMGG_EN_v{version}_DiscN.xdelta to the Disc N .bin, for N = 1, 2, 3. Command line:
     xdelta3 -d -s "...(Disc 1) (You) (Genteiban).bin" TMGG_EN_v{version}_Disc1.xdelta "Disc 1 EN.bin"
3. Keep your own .cue files: copy each .cue next to its patched .bin and edit the FILE line to the new
   .bin name (the track layout does not change).

Patched images:
  Disc 1: size {built1_size}, CRC32 {built1_crc32}, SHA-1 {built1_sha1}
  Disc 2: size {built2_size}, CRC32 {built2_crc32}, SHA-1 {built2_sha1}
  Disc 3: size {built3_size}, CRC32 {built3_crc32}, SHA-1 {built3_sha1}

Start a new game from a cold boot. Savestates made with other builds or the Japanese game can show
garbled text (the English font lives in the loaded program); memory card saves are fine.

Tested in PCSX-Redux (automated QA).

What is translated
------------------
  Story dialogue, choices, detours                  English
  Menus, battle, items, skills, shiki, system text  English
  Chapter cards, signs, newspaper, graphic menus    English (redrawn graphics)
  Staff roll                                        English
  Name entry                                        English prompts; the picker keeps the game's
                                                    kana / kanji / Latin pages
  Voices, songs, text burned into the videos        Japanese

Style: Japanese honorifics kept (-san, -sama, -dono), given name first.

Report bugs (a savestate or memory card file helps most):
  https://github.com/mtlgames/tokyo-majin-gakuen-gehouchou-en/issues

Credits
-------
Translation, tools and hacking: mtlgames, made with extensive AI assistance (Claude by Anthropic).
Corrections are very welcome. Tokyo Majin Gakuen: Gehouchou is (c) Asmik Ace and its rights holders.
This project is not affiliated with them.
