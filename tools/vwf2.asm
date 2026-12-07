.psx
; D41: proportional letters in the list text routine (upload 0x80035E14, draw 0x80035F30: 12-px cells).
; Source of insert.VWF2 / VWF2_W (words copied there): tools/armips/armips.exe tools/vwf2.asm (writes *.bin here).

; upload: lead byte -> code as before; 0xA0-0xDF -> code 0xFA00|byte (s1 = lead, s2 = string)
.create "up.bin", 0x80035E78
  addiu s2, s2, 1
  sltiu v0, s1, 0x80
  bnez v0, 0x80035EF4        ; ASCII: skipped
  addiu v0, s1, -0xA0
  sltiu v0, v0, 0x40
  beqz v0, 0x80035E9C        ; lead byte
  nop
  addiu s1, zero, 0xFA       ; letter byte: lead 0xFA, the lbu at 0x80035E9C reloads the byte as its low half
  addiu s2, s2, -1
.close

; draw: same, v1 = lead, s3 = string; the first byte is kept at 0x2C(sp) for the advance
.create "draw.bin", 0x800360F0
  addiu s3, s3, 1
  sltiu v0, v1, 0x80
  bnez v0, 0x8003636C
  addiu v0, v1, -0xA0
  sltiu v0, v0, 0x40
  beqz v0, 0x80036114
  sw v1, 0x2C(sp)
  addiu v1, zero, 0xFA
  addiu s3, s3, -1
.close

; advance: x += W2(first byte) (vertical mode: y += 12 as before)
.create "adv.bin", 0x80036340
  lw t0, 0x2C(sp)
  jal 0x8001339C
  addiu v1, t0, -0xA0
  lui v1, 0x800E
  lh v1, 0x406E(v1)
  lhu t1, 0x18(sp)
  bnez v1, 0x80036368
  addu t1, t1, v0
  j 0x8003636C
  sh t1, 0x18(sp)
  addiu fp, fp, 0xC
.close

; W2: v1 = byte - 0xA0, t0 = byte -> v0 = 3/4 of the letter's width (VWF_TABLE 0x80024B58), else 12
.create "w2.bin", 0x8001339C
  sltiu v1, v1, 0x40
  beqz v1, @@norm
  andi v0, t0, 0x3F
  srl v1, v0, 1
  lui t2, 0x8002
  addu t2, t2, v1
  lbu t2, 0x4B58(t2)
  andi v0, v0, 1
  sll v0, v0, 2
  srlv t2, t2, v0
  andi t2, t2, 0xF
  srl v0, t2, 2
  jr ra
  subu v0, t2, v0
@@norm:
  jr ra
  addiu v0, zero, 0xC
.close
