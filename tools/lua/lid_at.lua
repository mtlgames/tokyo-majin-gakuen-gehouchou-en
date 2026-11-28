-- QA probe: open the CD lid at frame OPEN and close it at frame CLOSE (either may be nil): reaches the
-- OV_DISC messages (no disc / wrong disc / wait) on the disc-swap screen (docs/re/debug.md).
L.on_frame(function(n)
  if n == OPEN then PCSX.CDRom.openLid(); L.log(string.format("frame %d: lid open", n)) end
  if n == CLOSE then PCSX.CDRom.closeLid(); L.log(string.format("frame %d: lid closed", n)) end
end)
