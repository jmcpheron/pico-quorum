// Written by gen_asm.py (group 4): do not edit. Keccak-f[1600] for the Cortex-M33,
// bit-interleaved, with lazy rotation; gen_asm.py says how. Called from kc_core.c.
    .syntax unified
    .thumb
    .text
    .align 2
kc_rc:
    .word 0x00000001, 0x00000000
    .word 0x00000000, 0x00000089
    .word 0x00000000, 0x8000008b
    .word 0x00000000, 0x80008080
    .word 0x00000001, 0x0000008b
    .word 0x00000001, 0x00008000
    .word 0x00000001, 0x80008088
    .word 0x00000001, 0x80000082
    .word 0x00000000, 0x0000000b
    .word 0x00000000, 0x0000000a
    .word 0x00000001, 0x00008082
    .word 0x00000000, 0x00008003
    .word 0x00000001, 0x0000808b
    .word 0x00000001, 0x8000000b
    .word 0x00000001, 0x8000008a
    .word 0x00000001, 0x80000081
    .word 0x00000000, 0x80000081
    .word 0x00000000, 0x80000008
    .word 0x00000000, 0x00000083
    .word 0x00000000, 0x80008003
    .word 0x00000001, 0x80008088
    .word 0x00000000, 0x80000088
    .word 0x00000001, 0x00008000
    .word 0x00000000, 0x80008082

    .global kc_perm5_asm
    .type kc_perm5_asm, %function
    .thumb_func
kc_perm5_asm:                   // only lanes 0-4 of the result are right
    movs r1, #1
    b 1f

    .global kc_perm_asm
    .type kc_perm_asm, %function
    .thumb_func
kc_perm_asm:
    movs r1, #0
1:
    push {r4-r11, lr}
    sub sp, #272
    mov lr, r0
    str r1, [sp, #268]
    adr r0, kc_rc
    str r0, [sp, #260]
    movs r0, #5
    str r0, [sp, #264]
    // the column parities of the state as given
    ldr r0, [lr, #0]
    ldr r1, [lr, #40]
    ldr r2, [lr, #80]
    ldr r3, [lr, #120]
    ldr r4, [lr, #160]
    eor r1, r1, r2
    eor r3, r3, r4
    eor r0, r0, r1
    eor r0, r0, r3
    str r0, [sp, #240]
    ldr r0, [lr, #4]
    ldr r1, [lr, #44]
    ldr r2, [lr, #84]
    ldr r3, [lr, #124]
    ldr r4, [lr, #164]
    eor r1, r1, r2
    eor r3, r3, r4
    eor r8, r0, r1
    eor r8, r8, r3
    ldr r0, [lr, #8]
    ldr r1, [lr, #48]
    ldr r2, [lr, #88]
    ldr r3, [lr, #128]
    ldr r4, [lr, #168]
    eor r1, r1, r2
    eor r3, r3, r4
    eor r0, r0, r1
    eor r0, r0, r3
    str r0, [sp, #244]
    ldr r0, [lr, #12]
    ldr r1, [lr, #52]
    ldr r2, [lr, #92]
    ldr r3, [lr, #132]
    ldr r4, [lr, #172]
    eor r1, r1, r2
    eor r3, r3, r4
    eor r9, r0, r1
    eor r9, r9, r3
    ldr r0, [lr, #16]
    ldr r1, [lr, #56]
    ldr r2, [lr, #96]
    ldr r3, [lr, #136]
    ldr r4, [lr, #176]
    eor r1, r1, r2
    eor r3, r3, r4
    eor r0, r0, r1
    eor r0, r0, r3
    str r0, [sp, #248]
    ldr r0, [lr, #20]
    ldr r1, [lr, #60]
    ldr r2, [lr, #100]
    ldr r3, [lr, #140]
    ldr r4, [lr, #180]
    eor r1, r1, r2
    eor r3, r3, r4
    eor r10, r0, r1
    eor r10, r10, r3
    ldr r0, [lr, #24]
    ldr r1, [lr, #64]
    ldr r2, [lr, #104]
    ldr r3, [lr, #144]
    ldr r4, [lr, #184]
    eor r1, r1, r2
    eor r3, r3, r4
    eor r0, r0, r1
    eor r0, r0, r3
    str r0, [sp, #252]
    ldr r0, [lr, #28]
    ldr r1, [lr, #68]
    ldr r2, [lr, #108]
    ldr r3, [lr, #148]
    ldr r4, [lr, #188]
    eor r1, r1, r2
    eor r3, r3, r4
    eor r11, r0, r1
    eor r11, r11, r3
    ldr r0, [lr, #32]
    ldr r1, [lr, #72]
    ldr r2, [lr, #112]
    ldr r3, [lr, #152]
    ldr r4, [lr, #192]
    eor r1, r1, r2
    eor r3, r3, r4
    eor r0, r0, r1
    eor r0, r0, r3
    str r0, [sp, #256]
    ldr r0, [lr, #36]
    ldr r1, [lr, #76]
    ldr r2, [lr, #116]
    ldr r3, [lr, #156]
    ldr r4, [lr, #196]
    eor r1, r1, r2
    eor r3, r3, r4
    eor r12, r0, r1
    eor r12, r12, r3
    ldr r4, [sp, #256]
    ldr r1, [sp, #244]
    ldr r0, [sp, #240]
    ldr r2, [sp, #248]
    ldr r3, [sp, #252]
    eor r5, r4, r9, ror #31
    str r5, [sp, #200]
    eor r6, r12, r1
    str r6, [sp, #204]
    eor r5, r0, r10, ror #31
    str r5, [sp, #208]
    eor r6, r8, r2
    str r6, [sp, #212]
    eor r5, r1, r11, ror #31
    str r5, [sp, #216]
    eor r6, r9, r3
    str r6, [sp, #220]
    eor r5, r2, r12, ror #31
    str r5, [sp, #224]
    eor r6, r10, r4
    str r6, [sp, #228]
    eor r5, r3, r8, ror #31
    str r5, [sp, #232]
    eor r6, r11, r0
    str r6, [sp, #236]
loop:
    // round 0 of 4 in the loop
    ldr r0, [lr, #0]
    ldr r5, [sp, #200]
    ldr r1, [lr, #48]
    eor r0, r0, r5
    ldr r5, [sp, #208]
    ldr r2, [lr, #100]
    eor r1, r1, r5
    ldr r5, [sp, #220]
    ldr r3, [lr, #148]
    eor r2, r2, r5
    ldr r5, [sp, #228]
    ldr r4, [lr, #192]
    eor r3, r3, r5
    ldr r5, [sp, #232]
    bic r6, r2, r1
    eor r4, r4, r5
    ldr r5, [sp, #260]
    ldr r5, [r5, #0]
    eor r8, r0, r6, ror #10
    eor r8, r8, r5
    str r8, [sp, #0]
    bic r6, r3, r2, ror #21
    eor r9, r1, r6, ror #11
    str r9, [sp, #8]
    bic r6, r4, r3, ror #28
    eor r10, r2, r6, ror #15
    str r10, [sp, #16]
    bic r6, r0, r4, ror #25
    eor r11, r3, r6, ror #11
    str r11, [sp, #24]
    bic r6, r1, r0, ror #22
    eor r12, r4, r6, ror #17
    str r12, [sp, #32]
    ldr r0, [lr, #24]
    ldr r5, [sp, #224]
    ldr r1, [lr, #72]
    eor r0, r0, r5
    ldr r5, [sp, #232]
    ldr r2, [lr, #84]
    eor r1, r1, r5
    ldr r5, [sp, #204]
    ldr r3, [lr, #132]
    eor r2, r2, r5
    ldr r5, [sp, #212]
    ldr r4, [lr, #180]
    eor r3, r3, r5
    ldr r5, [sp, #220]
    bic r6, r2, r1, ror #24
    eor r4, r4, r5
    eor r7, r0, r6, ror #12
    str r7, [sp, #40]
    eor r8, r8, r7, ror #18
    bic r6, r3, r2, ror #21
    eor r7, r1, r6, ror #19
    str r7, [sp, #48]
    eor r9, r9, r7, ror #12
    bic r6, r4, r3, ror #8
    eor r7, r2, r6, ror #3
    str r7, [sp, #56]
    eor r10, r10, r7, ror #20
    bic r6, r0, r4, ror #15
    eor r7, r3, r6, ror #9
    str r7, [sp, #64]
    eor r11, r11, r7, ror #20
    bic r6, r1, r0, ror #28
    eor r7, r4, r6, ror #21
    str r7, [sp, #72]
    eor r12, r12, r7, ror #8
    ldr r0, [lr, #12]
    ldr r5, [sp, #212]
    ldr r1, [lr, #56]
    eor r0, r0, r5
    ldr r5, [sp, #216]
    ldr r2, [lr, #108]
    eor r1, r1, r5
    ldr r5, [sp, #228]
    ldr r3, [lr, #152]
    eor r2, r2, r5
    ldr r5, [sp, #232]
    ldr r4, [lr, #160]
    eor r3, r3, r5
    ldr r5, [sp, #200]
    bic r6, r2, r1, ror #10
    eor r4, r4, r5
    eor r7, r0, r6, ror #20
    str r7, [sp, #80]
    eor r8, r8, r7, ror #31
    bic r6, r3, r2, ror #23
    eor r7, r1, r6, ror #31
    str r7, [sp, #88]
    eor r9, r9, r7, ror #19
    bic r6, r4, r3, ror #5
    eor r7, r2, r6, ror #4
    str r7, [sp, #96]
    eor r10, r10, r7, ror #9
    bic r6, r0, r4, ror #24
    eor r7, r3, r6, ror #3
    str r7, [sp, #104]
    eor r11, r11, r7, ror #7
    bic r6, r1, r0, ror #2
    eor r7, r4, r6, ror #6
    str r7, [sp, #112]
    eor r12, r12, r7, ror #30
    ldr r0, [lr, #36]
    ldr r5, [sp, #236]
    ldr r1, [lr, #40]
    eor r0, r0, r5
    ldr r5, [sp, #200]
    ldr r2, [lr, #88]
    eor r1, r1, r5
    ldr r5, [sp, #208]
    ldr r3, [lr, #140]
    eor r2, r2, r5
    ldr r5, [sp, #220]
    ldr r4, [lr, #184]
    eor r3, r3, r5
    ldr r5, [sp, #224]
    bic r6, r2, r1, ror #19
    eor r4, r4, r5
    eor r7, r0, r6, ror #9
    str r7, [sp, #120]
    eor r8, r8, r7, ror #18
    bic r6, r3, r2, ror #3
    eor r7, r1, r6, ror #10
    str r7, [sp, #128]
    eor r9, r9, r7, ror #4
    bic r6, r4, r3, ror #20
    eor r7, r2, r6, ror #9
    str r7, [sp, #136]
    eor r10, r10, r7, ror #17
    bic r6, r0, r4, ror #18
    eor r7, r3, r6, ror #26
    str r7, [sp, #144]
    eor r11, r11, r7, ror #3
    bic r6, r1, r0, ror #4
    eor r7, r4, r6, ror #10
    str r7, [sp, #152]
    eor r12, r12, r7, ror #11
    ldr r0, [lr, #16]
    ldr r5, [sp, #216]
    ldr r1, [lr, #68]
    eor r0, r0, r5
    ldr r5, [sp, #228]
    ldr r2, [lr, #116]
    eor r1, r1, r5
    ldr r5, [sp, #236]
    ldr r3, [lr, #124]
    eor r2, r2, r5
    ldr r5, [sp, #204]
    ldr r4, [lr, #168]
    eor r3, r3, r5
    ldr r5, [sp, #208]
    bic r6, r2, r1, ror #24
    eor r4, r4, r5
    eor r7, r0, r6, ror #11
    str r7, [sp, #160]
    eor r8, r8, r7, ror #1
    bic r6, r3, r2, ror #1
    eor r7, r1, r6, ror #7
    str r7, [sp, #168]
    eor r9, r9, r7, ror #26
    bic r6, r4, r3, ror #12
    eor r7, r2, r6, ror #19
    str r7, [sp, #176]
    eor r10, r10, r7, ror #2
    bic r6, r0, r4, ror #30
    eor r7, r3, r6, ror #22
    str r7, [sp, #184]
    eor r11, r11, r7, ror #22
    bic r6, r1, r0, ror #29
    eor r7, r4, r6, ror #5
    str r7, [sp, #192]
    eor r12, r12, r7, ror #6
    str r8, [sp, #240]
    str r9, [sp, #244]
    str r10, [sp, #248]
    str r11, [sp, #252]
    str r12, [sp, #256]
    ldr r0, [lr, #4]
    ldr r5, [sp, #204]
    ldr r1, [lr, #52]
    eor r0, r0, r5
    ldr r5, [sp, #212]
    ldr r2, [lr, #96]
    eor r1, r1, r5
    ldr r5, [sp, #216]
    ldr r3, [lr, #144]
    eor r2, r2, r5
    ldr r5, [sp, #224]
    ldr r4, [lr, #196]
    eor r3, r3, r5
    ldr r5, [sp, #236]
    bic r6, r2, r1, ror #31
    eor r4, r4, r5
    ldr r5, [sp, #260]
    ldr r5, [r5, #4]
    eor r8, r0, r6, ror #11
    eor r8, r8, r5
    str r8, [sp, #4]
    bic r6, r3, r2, ror #21
    eor r9, r1, r6, ror #12
    str r9, [sp, #12]
    bic r6, r4, r3, ror #29
    eor r10, r2, r6, ror #14
    str r10, [sp, #20]
    bic r6, r0, r4, ror #25
    eor r11, r3, r6, ror #10
    str r11, [sp, #28]
    bic r6, r1, r0, ror #22
    eor r12, r4, r6, ror #17
    str r12, [sp, #36]
    ldr r0, [lr, #28]
    ldr r5, [sp, #228]
    ldr r1, [lr, #76]
    eor r0, r0, r5
    ldr r5, [sp, #236]
    ldr r2, [lr, #80]
    eor r1, r1, r5
    ldr r5, [sp, #200]
    ldr r3, [lr, #128]
    eor r2, r2, r5
    ldr r5, [sp, #208]
    ldr r4, [lr, #176]
    eor r3, r3, r5
    ldr r5, [sp, #216]
    bic r6, r2, r1, ror #23
    eor r4, r4, r5
    eor r7, r0, r6, ror #13
    str r7, [sp, #44]
    eor r8, r8, r7, ror #18
    bic r6, r3, r2, ror #21
    eor r7, r1, r6, ror #20
    str r7, [sp, #52]
    eor r9, r9, r7, ror #12
    bic r6, r4, r3, ror #8
    eor r7, r2, r6, ror #3
    str r7, [sp, #60]
    eor r10, r10, r7, ror #20
    bic r6, r0, r4, ror #16
    eor r7, r3, r6, ror #8
    str r7, [sp, #68]
    eor r11, r11, r7, ror #20
    bic r6, r1, r0, ror #28
    eor r7, r4, r6, ror #20
    str r7, [sp, #76]
    eor r12, r12, r7, ror #9
    ldr r0, [lr, #8]
    ldr r5, [sp, #208]
    ldr r1, [lr, #60]
    eor r0, r0, r5
    ldr r5, [sp, #220]
    ldr r2, [lr, #104]
    eor r1, r1, r5
    ldr r5, [sp, #224]
    ldr r3, [lr, #156]
    eor r2, r2, r5
    ldr r5, [sp, #236]
    ldr r4, [lr, #164]
    eor r3, r3, r5
    ldr r5, [sp, #204]
    bic r6, r2, r1, ror #9
    eor r4, r4, r5
    eor r7, r0, r6, ror #20
    str r7, [sp, #84]
    eor r8, r8, r7
    bic r6, r3, r2, ror #24
    eor r7, r1, r6, ror #31
    str r7, [sp, #92]
    eor r9, r9, r7, ror #19
    bic r6, r4, r3, ror #5
    eor r7, r2, r6, ror #3
    str r7, [sp, #100]
    eor r10, r10, r7, ror #9
    bic r6, r0, r4, ror #23
    eor r7, r3, r6, ror #4
    str r7, [sp, #108]
    eor r11, r11, r7, ror #6
    bic r6, r1, r0, ror #3
    eor r7, r4, r6, ror #6
    str r7, [sp, #116]
    eor r12, r12, r7, ror #30
    ldr r0, [lr, #32]
    ldr r5, [sp, #232]
    ldr r1, [lr, #44]
    eor r0, r0, r5
    ldr r5, [sp, #204]
    ldr r2, [lr, #92]
    eor r1, r1, r5
    ldr r5, [sp, #212]
    ldr r3, [lr, #136]
    eor r2, r2, r5
    ldr r5, [sp, #216]
    ldr r4, [lr, #188]
    eor r3, r3, r5
    ldr r5, [sp, #228]
    bic r6, r2, r1, ror #19
    eor r4, r4, r5
    eor r7, r0, r6, ror #8
    str r7, [sp, #124]
    eor r8, r8, r7, ror #19
    bic r6, r3, r2, ror #2
    eor r7, r1, r6, ror #11
    str r7, [sp, #132]
    eor r9, r9, r7, ror #4
    bic r6, r4, r3, ror #21
    eor r7, r2, r6, ror #9
    str r7, [sp, #140]
    eor r10, r10, r7, ror #16
    bic r6, r0, r4, ror #17
    eor r7, r3, r6, ror #26
    str r7, [sp, #148]
    eor r11, r11, r7, ror #3
    bic r6, r1, r0, ror #5
    eor r7, r4, r6, ror #10
    str r7, [sp, #156]
    eor r12, r12, r7, ror #11
    ldr r0, [lr, #20]
    ldr r5, [sp, #220]
    ldr r1, [lr, #64]
    eor r0, r0, r5
    ldr r5, [sp, #224]
    ldr r2, [lr, #112]
    eor r1, r1, r5
    ldr r5, [sp, #232]
    ldr r3, [lr, #120]
    eor r2, r2, r5
    ldr r5, [sp, #200]
    ldr r4, [lr, #172]
    eor r3, r3, r5
    ldr r5, [sp, #212]
    bic r6, r2, r1, ror #24
    eor r4, r4, r5
    eor r7, r0, r6, ror #12
    str r7, [sp, #164]
    eor r8, r8, r7, ror #1
    bic r6, r3, r2, ror #1
    eor r7, r1, r6, ror #7
    str r7, [sp, #172]
    eor r9, r9, r7, ror #27
    bic r6, r4, r3, ror #13
    eor r7, r2, r6, ror #18
    str r7, [sp, #180]
    eor r10, r10, r7, ror #2
    bic r6, r0, r4, ror #30
    eor r7, r3, r6, ror #21
    str r7, [sp, #188]
    eor r11, r11, r7, ror #22
    bic r6, r1, r0, ror #28
    eor r7, r4, r6, ror #6
    str r7, [sp, #196]
    eor r12, r12, r7, ror #6
    ldr r4, [sp, #256]
    ldr r1, [sp, #244]
    ldr r0, [sp, #240]
    ldr r2, [sp, #248]
    ldr r3, [sp, #252]
    eor r5, r4, r9, ror #16
    str r5, [sp, #200]
    eor r6, r12, r1, ror #17
    str r6, [sp, #204]
    eor r5, r0, r10, ror #10
    str r5, [sp, #208]
    eor r6, r8, r2, ror #10
    str r6, [sp, #212]
    eor r5, r1, r11, ror #11
    str r5, [sp, #216]
    eor r6, r9, r3, ror #11
    str r6, [sp, #220]
    eor r5, r2, r12, ror #14
    str r5, [sp, #224]
    eor r6, r10, r4, ror #14
    str r6, [sp, #228]
    eor r5, r3, r8, ror #10
    str r5, [sp, #232]
    eor r6, r11, r0, ror #10
    str r6, [sp, #236]
    // round 1 of 4 in the loop
    ldr r0, [sp, #0]
    ldr r5, [sp, #200]
    ldr r1, [sp, #48]
    eor r0, r0, r5, ror #25
    ldr r5, [sp, #208]
    ldr r2, [sp, #100]
    eor r1, r1, r5, ror #10
    ldr r5, [sp, #220]
    ldr r3, [sp, #148]
    eor r2, r2, r5, ror #22
    ldr r5, [sp, #228]
    ldr r4, [sp, #192]
    eor r3, r3, r5, ror #18
    ldr r5, [sp, #232]
    bic r6, r2, r1, ror #2
    eor r4, r4, r5, ror #22
    ldr r5, [sp, #260]
    ldr r5, [r5, #8]
    eor r8, r0, r6, ror #30
    eor r8, r8, r5
    str r8, [lr, #0]
    bic r6, r3, r2, ror #16
    eor r9, r1, r6, ror #14
    str r9, [lr, #8]
    bic r6, r4, r3, ror #22
    eor r10, r2, r6, ror #26
    str r10, [lr, #16]
    bic r6, r0, r4, ror #24
    eor r11, r3, r6, ror #18
    str r11, [lr, #24]
    bic r6, r1, r0
    eor r12, r4, r6, ror #8
    str r12, [lr, #32]
    ldr r0, [sp, #24]
    ldr r5, [sp, #224]
    ldr r1, [sp, #72]
    eor r0, r0, r5, ror #21
    ldr r5, [sp, #232]
    ldr r2, [sp, #84]
    eor r1, r1, r5, ror #20
    ldr r5, [sp, #204]
    ldr r3, [sp, #132]
    eor r2, r2, r5, ror #25
    ldr r5, [sp, #212]
    ldr r4, [sp, #180]
    eor r3, r3, r5, ror #18
    ldr r5, [sp, #220]
    bic r6, r2, r1, ror #25
    eor r4, r4, r5, ror #29
    eor r7, r0, r6, ror #23
    str r7, [lr, #40]
    eor r8, r8, r7, ror #7
    bic r6, r3, r2, ror #7
    eor r7, r1, r6
    str r7, [lr, #48]
    eor r9, r9, r7, ror #23
    bic r6, r4, r3, ror #9
    eor r7, r2, r6, ror #16
    str r7, [lr, #56]
    eor r10, r10, r7
    bic r6, r0, r4, ror #7
    eor r7, r3, r6, ror #16
    str r7, [lr, #64]
    eor r11, r11, r7, ror #9
    bic r6, r1, r0, ror #16
    eor r7, r4, r6, ror #9
    str r7, [lr, #72]
    eor r12, r12, r7, ror #22
    ldr r0, [sp, #12]
    ldr r5, [sp, #212]
    ldr r1, [sp, #56]
    eor r0, r0, r5, ror #22
    ldr r5, [sp, #216]
    ldr r2, [sp, #108]
    eor r1, r1, r5, ror #12
    ldr r5, [sp, #228]
    ldr r3, [sp, #152]
    eor r2, r2, r5, ror #15
    ldr r5, [sp, #232]
    ldr r4, [sp, #160]
    eor r3, r3, r5, ror #17
    ldr r5, [sp, #200]
    bic r6, r2, r1, ror #12
    eor r4, r4, r5, ror #24
    eor r7, r0, r6, ror #6
    str r7, [lr, #80]
    eor r8, r8, r7, ror #9
    bic r6, r3, r2, ror #15
    eor r7, r1, r6, ror #5
    str r7, [lr, #88]
    eor r9, r9, r7, ror #27
    bic r6, r4, r3, ror #8
    eor r7, r2, r6, ror #9
    str r7, [lr, #96]
    eor r10, r10, r7, ror #17
    bic r6, r0, r4, ror #15
    eor r7, r3, r6, ror #9
    str r7, [lr, #104]
    eor r11, r11, r7, ror #18
    bic r6, r1, r0, ror #14
    eor r7, r4, r6, ror #3
    str r7, [lr, #112]
    eor r12, r12, r7
    ldr r0, [sp, #36]
    ldr r5, [sp, #236]
    ldr r1, [sp, #40]
    eor r0, r0, r5, ror #29
    ldr r5, [sp, #200]
    ldr r2, [sp, #88]
    eor r1, r1, r5, ror #7
    ldr r5, [sp, #208]
    ldr r3, [sp, #140]
    eor r2, r2, r5, ror #3
    ldr r5, [sp, #220]
    ldr r4, [sp, #184]
    eor r3, r3, r5, ror #15
    ldr r5, [sp, #224]
    bic r6, r2, r1, ror #8
    eor r4, r4, r5, ror #31
    eor r7, r0, r6, ror #13
    str r7, [lr, #120]
    eor r8, r8, r7, ror #11
    bic r6, r3, r2, ror #5
    eor r7, r1, r6, ror #19
    str r7, [lr, #128]
    eor r9, r9, r7
    bic r6, r4, r3, ror #4
    eor r7, r2, r6, ror #23
    str r7, [lr, #136]
    eor r10, r10, r7, ror #26
    bic r6, r0, r4, ror #4
    eor r7, r3, r6, ror #24
    str r7, [lr, #144]
    eor r11, r11, r7, ror #5
    bic r6, r1, r0, ror #11
    eor r7, r4, r6, ror #17
    str r7, [lr, #152]
    eor r12, r12, r7, ror #23
    ldr r0, [sp, #16]
    ldr r5, [sp, #216]
    ldr r1, [sp, #68]
    eor r0, r0, r5
    ldr r5, [sp, #228]
    ldr r2, [sp, #116]
    eor r1, r1, r5, ror #1
    ldr r5, [sp, #236]
    ldr r3, [sp, #124]
    eor r2, r2, r5, ror #31
    ldr r5, [sp, #204]
    ldr r4, [sp, #168]
    eor r3, r3, r5, ror #6
    ldr r5, [sp, #208]
    bic r6, r2, r1, ror #11
    eor r4, r4, r5, ror #28
    eor r7, r0, r6, ror #24
    str r7, [lr, #160]
    eor r8, r8, r7, ror #11
    bic r6, r3, r2, ror #5
    eor r7, r1, r6, ror #16
    str r7, [lr, #168]
    eor r9, r9, r7, ror #14
    bic r6, r4, r3, ror #27
    eor r7, r2, r6
    str r7, [lr, #176]
    eor r10, r10, r7, ror #5
    bic r6, r0, r4, ror #24
    eor r7, r3, r6, ror #13
    str r7, [lr, #184]
    eor r11, r11, r7, ror #16
    bic r6, r1, r0, ror #29
    eor r7, r4, r6, ror #11
    str r7, [lr, #192]
    eor r12, r12, r7, ror #11
    str r8, [sp, #240]
    str r9, [sp, #244]
    str r10, [sp, #248]
    str r11, [sp, #252]
    str r12, [sp, #256]
    ldr r0, [sp, #4]
    ldr r5, [sp, #204]
    ldr r1, [sp, #52]
    eor r0, r0, r5, ror #25
    ldr r5, [sp, #212]
    ldr r2, [sp, #96]
    eor r1, r1, r5, ror #10
    ldr r5, [sp, #216]
    ldr r3, [sp, #144]
    eor r2, r2, r5, ror #23
    ldr r5, [sp, #224]
    ldr r4, [sp, #196]
    eor r3, r3, r5, ror #18
    ldr r5, [sp, #236]
    bic r6, r2, r1, ror #2
    eor r4, r4, r5, ror #23
    ldr r5, [sp, #260]
    ldr r5, [r5, #12]
    eor r8, r0, r6, ror #30
    eor r8, r8, r5
    str r8, [lr, #4]
    bic r6, r3, r2, ror #16
    eor r9, r1, r6, ror #14
    str r9, [lr, #12]
    bic r6, r4, r3, ror #22
    eor r10, r2, r6, ror #26
    str r10, [lr, #20]
    bic r6, r0, r4, ror #24
    eor r11, r3, r6, ror #18
    str r11, [lr, #28]
    bic r6, r1, r0
    eor r12, r4, r6, ror #8
    str r12, [lr, #36]
    ldr r0, [sp, #28]
    ldr r5, [sp, #228]
    ldr r1, [sp, #76]
    eor r0, r0, r5, ror #21
    ldr r5, [sp, #236]
    ldr r2, [sp, #80]
    eor r1, r1, r5, ror #20
    ldr r5, [sp, #200]
    ldr r3, [sp, #128]
    eor r2, r2, r5, ror #26
    ldr r5, [sp, #208]
    ldr r4, [sp, #176]
    eor r3, r3, r5, ror #18
    ldr r5, [sp, #216]
    bic r6, r2, r1, ror #26
    eor r4, r4, r5, ror #30
    eor r7, r0, r6, ror #22
    str r7, [lr, #44]
    eor r8, r8, r7, ror #8
    bic r6, r3, r2, ror #6
    eor r7, r1, r6
    str r7, [lr, #52]
    eor r9, r9, r7, ror #24
    bic r6, r4, r3, ror #10
    eor r7, r2, r6, ror #16
    str r7, [lr, #60]
    eor r10, r10, r7
    bic r6, r0, r4, ror #6
    eor r7, r3, r6, ror #16
    str r7, [lr, #68]
    eor r11, r11, r7, ror #10
    bic r6, r1, r0, ror #16
    eor r7, r4, r6, ror #10
    str r7, [lr, #76]
    eor r12, r12, r7, ror #22
    ldr r0, [sp, #8]
    ldr r5, [sp, #208]
    ldr r1, [sp, #60]
    eor r0, r0, r5, ror #22
    ldr r5, [sp, #220]
    ldr r2, [sp, #104]
    eor r1, r1, r5, ror #11
    ldr r5, [sp, #224]
    ldr r3, [sp, #156]
    eor r2, r2, r5, ror #14
    ldr r5, [sp, #236]
    ldr r4, [sp, #164]
    eor r3, r3, r5, ror #18
    ldr r5, [sp, #204]
    bic r6, r2, r1, ror #12
    eor r4, r4, r5, ror #24
    eor r7, r0, r6, ror #6
    str r7, [lr, #84]
    eor r8, r8, r7, ror #10
    bic r6, r3, r2, ror #16
    eor r7, r1, r6, ror #4
    str r7, [lr, #92]
    eor r9, r9, r7, ror #28
    bic r6, r4, r3, ror #8
    eor r7, r2, r6, ror #8
    str r7, [lr, #100]
    eor r10, r10, r7, ror #18
    bic r6, r0, r4, ror #14
    eor r7, r3, r6, ror #10
    str r7, [lr, #108]
    eor r11, r11, r7, ror #18
    bic r6, r1, r0, ror #14
    eor r7, r4, r6, ror #4
    str r7, [lr, #116]
    eor r12, r12, r7
    ldr r0, [sp, #32]
    ldr r5, [sp, #232]
    ldr r1, [sp, #44]
    eor r0, r0, r5, ror #28
    ldr r5, [sp, #204]
    ldr r2, [sp, #92]
    eor r1, r1, r5, ror #7
    ldr r5, [sp, #212]
    ldr r3, [sp, #136]
    eor r2, r2, r5, ror #3
    ldr r5, [sp, #216]
    ldr r4, [sp, #188]
    eor r3, r3, r5, ror #15
    ldr r5, [sp, #228]
    bic r6, r2, r1, ror #8
    eor r4, r4, r5, ror #31
    eor r7, r0, r6, ror #12
    str r7, [lr, #124]
    eor r8, r8, r7, ror #12
    bic r6, r3, r2, ror #4
    eor r7, r1, r6, ror #20
    str r7, [lr, #132]
    eor r9, r9, r7
    bic r6, r4, r3, ror #4
    eor r7, r2, r6, ror #24
    str r7, [lr, #140]
    eor r10, r10, r7, ror #26
    bic r6, r0, r4, ror #4
    eor r7, r3, r6, ror #24
    str r7, [lr, #148]
    eor r11, r11, r7, ror #6
    bic r6, r1, r0, ror #12
    eor r7, r4, r6, ror #16
    str r7, [lr, #156]
    eor r12, r12, r7, ror #24
    ldr r0, [sp, #20]
    ldr r5, [sp, #220]
    ldr r1, [sp, #64]
    eor r0, r0, r5, ror #31
    ldr r5, [sp, #224]
    ldr r2, [sp, #112]
    eor r1, r1, r5, ror #1
    ldr r5, [sp, #232]
    ldr r3, [sp, #120]
    eor r2, r2, r5, ror #30
    ldr r5, [sp, #200]
    ldr r4, [sp, #172]
    eor r3, r3, r5, ror #7
    ldr r5, [sp, #212]
    bic r6, r2, r1, ror #10
    eor r4, r4, r5, ror #27
    eor r7, r0, r6, ror #24
    str r7, [lr, #164]
    eor r8, r8, r7, ror #12
    bic r6, r3, r2, ror #6
    eor r7, r1, r6, ror #16
    str r7, [lr, #172]
    eor r9, r9, r7, ror #14
    bic r6, r4, r3, ror #26
    eor r7, r2, r6
    str r7, [lr, #180]
    eor r10, r10, r7, ror #6
    bic r6, r0, r4, ror #24
    eor r7, r3, r6, ror #14
    str r7, [lr, #188]
    eor r11, r11, r7, ror #16
    bic r6, r1, r0, ror #30
    eor r7, r4, r6, ror #10
    str r7, [lr, #196]
    eor r12, r12, r7, ror #12
    ldr r4, [sp, #256]
    ldr r1, [sp, #244]
    ldr r0, [sp, #240]
    ldr r2, [sp, #248]
    ldr r3, [sp, #252]
    eor r5, r4, r9, ror #7
    str r5, [sp, #200]
    eor r6, r12, r1, ror #8
    str r6, [sp, #204]
    eor r5, r0, r10, ror #29
    str r5, [sp, #208]
    eor r6, r8, r2, ror #30
    str r6, [sp, #212]
    eor r5, r1, r11, ror #13
    str r5, [sp, #216]
    eor r6, r9, r3, ror #14
    str r6, [sp, #220]
    eor r5, r2, r12, ror #25
    str r5, [sp, #224]
    eor r6, r10, r4, ror #26
    str r6, [sp, #228]
    eor r5, r3, r8, ror #17
    str r5, [sp, #232]
    eor r6, r11, r0, ror #18
    str r6, [sp, #236]
    // round 2 of 4 in the loop
    ldr r0, [lr, #0]
    ldr r5, [sp, #200]
    ldr r1, [lr, #48]
    eor r0, r0, r5, ror #24
    ldr r5, [sp, #208]
    ldr r2, [lr, #100]
    eor r1, r1, r5, ror #9
    ldr r5, [sp, #220]
    ldr r3, [lr, #148]
    eor r2, r2, r5, ror #16
    ldr r5, [sp, #228]
    ldr r4, [lr, #192]
    eor r3, r3, r5, ror #10
    ldr r5, [sp, #232]
    bic r6, r2, r1, ror #7
    eor r4, r4, r5, ror #11
    ldr r5, [sp, #260]
    ldr r5, [r5, #16]
    eor r8, r0, r6, ror #26
    eor r8, r8, r5
    str r8, [sp, #0]
    bic r6, r3, r2, ror #17
    eor r9, r1, r6, ror #8
    str r9, [sp, #8]
    bic r6, r4, r3, ror #13
    eor r10, r2, r6, ror #2
    str r10, [sp, #16]
    bic r6, r0, r4, ror #28
    eor r11, r3, r6, ror #23
    str r11, [sp, #24]
    bic r6, r1, r0, ror #31
    eor r12, r4, r6, ror #5
    str r12, [sp, #32]
    ldr r0, [lr, #24]
    ldr r5, [sp, #224]
    ldr r1, [lr, #72]
    eor r0, r0, r5, ror #16
    ldr r5, [sp, #232]
    ldr r2, [lr, #84]
    eor r1, r1, r5
    ldr r5, [sp, #204]
    ldr r3, [lr, #132]
    eor r2, r2, r5, ror #14
    ldr r5, [sp, #212]
    ldr r4, [lr, #180]
    eor r3, r3, r5
    ldr r5, [sp, #220]
    bic r6, r2, r1, ror #28
    eor r4, r4, r5, ror #28
    eor r7, r0, r6, ror #8
    str r7, [sp, #40]
    eor r8, r8, r7
    bic r6, r3, r2, ror #31
    eor r7, r1, r6, ror #5
    str r7, [sp, #48]
    eor r9, r9, r7, ror #3
    bic r6, r4, r3, ror #4
    eor r7, r2, r6, ror #29
    str r7, [sp, #56]
    eor r10, r10, r7, ror #14
    bic r6, r0, r4, ror #5
    eor r7, r3, r6, ror #23
    str r7, [sp, #64]
    eor r11, r11, r7
    bic r6, r1, r0, ror #28
    eor r7, r4, r6, ror #31
    str r7, [sp, #72]
    eor r12, r12, r7, ror #9
    ldr r0, [lr, #12]
    ldr r5, [sp, #212]
    ldr r1, [lr, #56]
    eor r0, r0, r5
    ldr r5, [sp, #216]
    ldr r2, [lr, #108]
    eor r1, r1, r5, ror #2
    ldr r5, [sp, #228]
    ldr r3, [lr, #152]
    eor r2, r2, r5, ror #30
    ldr r5, [sp, #232]
    ldr r4, [lr, #160]
    eor r3, r3, r5, ror #31
    ldr r5, [sp, #200]
    bic r6, r2, r1, ror #8
    eor r4, r4, r5, ror #13
    eor r7, r0, r6, ror #20
    str r7, [sp, #80]
    eor r8, r8, r7, ror #31
    bic r6, r3, r2, ror #8
    eor r7, r1, r6, ror #16
    str r7, [sp, #88]
    eor r9, r9, r7, ror #26
    bic r6, r4, r3, ror #9
    eor r7, r2, r6, ror #15
    str r7, [sp, #96]
    eor r10, r10, r7, ror #25
    bic r6, r0, r4, ror #3
    eor r7, r3, r6, ror #20
    str r7, [sp, #104]
    eor r11, r11, r7, ror #2
    bic r6, r1, r0, ror #4
    eor r7, r4, r6, ror #25
    str r7, [sp, #112]
    eor r12, r12, r7, ror #6
    ldr r0, [lr, #36]
    ldr r5, [sp, #236]
    ldr r1, [lr, #40]
    eor r0, r0, r5, ror #22
    ldr r5, [sp, #200]
    ldr r2, [lr, #88]
    eor r1, r1, r5, ror #17
    ldr r5, [sp, #208]
    ldr r3, [lr, #140]
    eor r2, r2, r5, ror #5
    ldr r5, [sp, #220]
    ldr r4, [lr, #184]
    eor r3, r3, r5, ror #8
    ldr r5, [sp, #224]
    bic r6, r2, r1, ror #31
    eor r4, r4, r5
    eor r7, r0, r6, ror #12
    str r7, [sp, #120]
    eor r8, r8, r7, ror #10
    bic r6, r3, r2, ror #6
    eor r7, r1, r6, ror #27
    str r7, [sp, #128]
    eor r9, r9, r7, ror #20
    bic r6, r4, r3, ror #14
    eor r7, r2, r6, ror #12
    str r7, [sp, #136]
    eor r10, r10, r7, ror #28
    bic r6, r0, r4, ror #24
    eor r7, r3, r6, ror #26
    str r7, [sp, #144]
    eor r11, r11, r7, ror #7
    bic r6, r1, r0, ror #21
    eor r7, r4, r6, ror #19
    str r7, [sp, #152]
    eor r12, r12, r7, ror #6
    ldr r0, [lr, #16]
    ldr r5, [sp, #216]
    ldr r1, [lr, #68]
    eor r0, r0, r5, ror #2
    ldr r5, [sp, #228]
    ldr r2, [lr, #116]
    eor r1, r1, r5, ror #6
    ldr r5, [sp, #236]
    ldr r3, [lr, #124]
    eor r2, r2, r5, ror #22
    ldr r5, [sp, #204]
    ldr r4, [lr, #168]
    eor r3, r3, r5, ror #12
    ldr r5, [sp, #208]
    bic r6, r2, r1, ror #24
    eor r4, r4, r5, ror #18
    eor r7, r0, r6, ror #5
    str r7, [sp, #160]
    eor r8, r8, r7, ror #31
    bic r6, r3, r2, ror #13
    eor r7, r1, r6, ror #27
    str r7, [sp, #168]
    eor r9, r9, r7, ror #27
    bic r6, r4, r3, ror #10
    eor r7, r2, r6, ror #9
    str r7, [sp, #176]
    eor r10, r10, r7, ror #10
    bic r6, r0, r4, ror #14
    eor r7, r3, r6, ror #8
    str r7, [sp, #184]
    eor r11, r11, r7, ror #14
    bic r6, r1, r0, ror #3
    eor r7, r4, r6, ror #15
    str r7, [sp, #192]
    eor r12, r12, r7, ror #17
    str r8, [sp, #240]
    str r9, [sp, #244]
    str r10, [sp, #248]
    str r11, [sp, #252]
    str r12, [sp, #256]
    ldr r0, [lr, #4]
    ldr r5, [sp, #204]
    ldr r1, [lr, #52]
    eor r0, r0, r5, ror #24
    ldr r5, [sp, #212]
    ldr r2, [lr, #96]
    eor r1, r1, r5, ror #8
    ldr r5, [sp, #216]
    ldr r3, [lr, #144]
    eor r2, r2, r5, ror #17
    ldr r5, [sp, #224]
    ldr r4, [lr, #196]
    eor r3, r3, r5, ror #11
    ldr r5, [sp, #236]
    bic r6, r2, r1, ror #8
    eor r4, r4, r5, ror #10
    ldr r5, [sp, #260]
    ldr r5, [r5, #20]
    eor r8, r0, r6, ror #26
    eor r8, r8, r5
    str r8, [sp, #4]
    bic r6, r3, r2, ror #17
    eor r9, r1, r6, ror #7
    str r9, [sp, #12]
    bic r6, r4, r3, ror #12
    eor r10, r2, r6, ror #3
    str r10, [sp, #20]
    bic r6, r0, r4, ror #29
    eor r11, r3, r6, ror #23
    str r11, [sp, #28]
    bic r6, r1, r0, ror #30
    eor r12, r4, r6, ror #5
    str r12, [sp, #36]
    ldr r0, [lr, #28]
    ldr r5, [sp, #228]
    ldr r1, [lr, #76]
    eor r0, r0, r5, ror #16
    ldr r5, [sp, #236]
    ldr r2, [lr, #80]
    eor r1, r1, r5
    ldr r5, [sp, #200]
    ldr r3, [lr, #128]
    eor r2, r2, r5, ror #15
    ldr r5, [sp, #208]
    ldr r4, [lr, #176]
    eor r3, r3, r5
    ldr r5, [sp, #216]
    bic r6, r2, r1, ror #28
    eor r4, r4, r5, ror #29
    eor r7, r0, r6, ror #8
    str r7, [sp, #44]
    eor r8, r8, r7
    bic r6, r3, r2, ror #30
    eor r7, r1, r6, ror #6
    str r7, [sp, #52]
    eor r9, r9, r7, ror #2
    bic r6, r4, r3, ror #5
    eor r7, r2, r6, ror #29
    str r7, [sp, #60]
    eor r10, r10, r7, ror #14
    bic r6, r0, r4, ror #5
    eor r7, r3, r6, ror #22
    str r7, [sp, #68]
    eor r11, r11, r7, ror #1
    bic r6, r1, r0, ror #28
    eor r7, r4, r6, ror #31
    str r7, [sp, #76]
    eor r12, r12, r7, ror #8
    ldr r0, [lr, #8]
    ldr r5, [sp, #208]
    ldr r1, [lr, #60]
    eor r0, r0, r5
    ldr r5, [sp, #220]
    ldr r2, [lr, #104]
    eor r1, r1, r5, ror #2
    ldr r5, [sp, #224]
    ldr r3, [lr, #156]
    eor r2, r2, r5, ror #30
    ldr r5, [sp, #236]
    ldr r4, [lr, #164]
    eor r3, r3, r5, ror #30
    ldr r5, [sp, #204]
    bic r6, r2, r1, ror #7
    eor r4, r4, r5, ror #12
    eor r7, r0, r6, ror #20
    str r7, [sp, #84]
    eor r8, r8, r7
    bic r6, r3, r2, ror #8
    eor r7, r1, r6, ror #17
    str r7, [sp, #92]
    eor r9, r9, r7, ror #25
    bic r6, r4, r3, ror #9
    eor r7, r2, r6, ror #15
    str r7, [sp, #100]
    eor r10, r10, r7, ror #26
    bic r6, r0, r4, ror #3
    eor r7, r3, r6, ror #20
    str r7, [sp, #108]
    eor r11, r11, r7, ror #3
    bic r6, r1, r0, ror #5
    eor r7, r4, r6, ror #24
    str r7, [sp, #116]
    eor r12, r12, r7, ror #6
    ldr r0, [lr, #32]
    ldr r5, [sp, #232]
    ldr r1, [lr, #44]
    eor r0, r0, r5, ror #22
    ldr r5, [sp, #204]
    ldr r2, [lr, #92]
    eor r1, r1, r5, ror #16
    ldr r5, [sp, #212]
    ldr r3, [lr, #136]
    eor r2, r2, r5, ror #4
    ldr r5, [sp, #216]
    ldr r4, [lr, #188]
    eor r3, r3, r5, ror #8
    ldr r5, [sp, #228]
    bic r6, r2, r1, ror #31
    eor r4, r4, r5
    eor r7, r0, r6, ror #12
    str r7, [sp, #124]
    eor r8, r8, r7, ror #11
    bic r6, r3, r2, ror #6
    eor r7, r1, r6, ror #27
    str r7, [sp, #132]
    eor r9, r9, r7, ror #20
    bic r6, r4, r3, ror #15
    eor r7, r2, r6, ror #11
    str r7, [sp, #140]
    eor r10, r10, r7, ror #29
    bic r6, r0, r4, ror #23
    eor r7, r3, r6, ror #26
    str r7, [sp, #148]
    eor r11, r11, r7, ror #8
    bic r6, r1, r0, ror #21
    eor r7, r4, r6, ror #20
    str r7, [sp, #156]
    eor r12, r12, r7, ror #5
    ldr r0, [lr, #20]
    ldr r5, [sp, #220]
    ldr r1, [lr, #64]
    eor r0, r0, r5, ror #2
    ldr r5, [sp, #224]
    ldr r2, [lr, #112]
    eor r1, r1, r5, ror #7
    ldr r5, [sp, #232]
    ldr r3, [lr, #120]
    eor r2, r2, r5, ror #22
    ldr r5, [sp, #200]
    ldr r4, [lr, #172]
    eor r3, r3, r5, ror #13
    ldr r5, [sp, #212]
    bic r6, r2, r1, ror #23
    eor r4, r4, r5, ror #18
    eor r7, r0, r6, ror #6
    str r7, [sp, #164]
    eor r8, r8, r7, ror #31
    bic r6, r3, r2, ror #14
    eor r7, r1, r6, ror #27
    str r7, [sp, #172]
    eor r9, r9, r7, ror #26
    bic r6, r4, r3, ror #10
    eor r7, r2, r6, ror #8
    str r7, [sp, #180]
    eor r10, r10, r7, ror #11
    bic r6, r0, r4, ror #14
    eor r7, r3, r6, ror #8
    str r7, [sp, #188]
    eor r11, r11, r7, ror #14
    bic r6, r1, r0, ror #3
    eor r7, r4, r6, ror #15
    str r7, [sp, #196]
    eor r12, r12, r7, ror #16
    ldr r4, [sp, #256]
    ldr r1, [sp, #244]
    ldr r0, [sp, #240]
    ldr r2, [sp, #248]
    ldr r3, [sp, #252]
    eor r5, r4, r9, ror #5
    str r5, [sp, #200]
    eor r6, r12, r1, ror #4
    str r6, [sp, #204]
    eor r5, r0, r10, ror #25
    str r5, [sp, #208]
    eor r6, r8, r2, ror #26
    str r6, [sp, #212]
    eor r5, r1, r11, ror #7
    str r5, [sp, #216]
    eor r6, r9, r3, ror #7
    str r6, [sp, #220]
    eor r5, r2, r12, ror #2
    str r5, [sp, #224]
    eor r6, r10, r4, ror #2
    str r6, [sp, #228]
    eor r5, r3, r8, ror #22
    str r5, [sp, #232]
    eor r6, r11, r0, ror #23
    str r6, [sp, #236]
    // round 3 of 4 in the loop
    ldr r0, [sp, #0]
    ldr r5, [sp, #200]
    ldr r1, [sp, #48]
    eor r0, r0, r5, ror #28
    ldr r5, [sp, #208]
    ldr r2, [sp, #100]
    eor r1, r1, r5, ror #28
    ldr r5, [sp, #220]
    ldr r3, [sp, #148]
    eor r2, r2, r5, ror #14
    ldr r5, [sp, #228]
    ldr r4, [sp, #192]
    eor r3, r3, r5, ror #9
    ldr r5, [sp, #232]
    bic r6, r2, r1, ror #16
    eor r4, r4, r5, ror #28
    ldr r5, [sp, #260]
    ldr r5, [r5, #24]
    eor r8, r0, r6, ror #30
    eor r8, r8, r5
    str r8, [lr, #0]
    bic r6, r3, r2, ror #24
    eor r9, r1, r6, ror #24
    ror r9, r9, #14
    str r9, [lr, #8]
    bic r6, r4, r3
    eor r10, r2, r6, ror #8
    ror r10, r10, #30
    str r10, [lr, #16]
    bic r6, r0, r4, ror #6
    eor r11, r6, r3, ror #6
    str r11, [lr, #24]
    bic r6, r1, r0, ror #18
    eor r12, r4, r6, ror #8
    ror r12, r12, #6
    str r12, [lr, #32]
    ldr r0, [sp, #24]
    ldr r5, [sp, #224]
    ldr r1, [sp, #72]
    eor r0, r0, r5, ror #17
    ldr r5, [sp, #232]
    ldr r2, [sp, #84]
    eor r1, r1, r5, ror #4
    ldr r5, [sp, #204]
    ldr r3, [sp, #132]
    eor r2, r2, r5, ror #29
    ldr r5, [sp, #212]
    ldr r4, [sp, #180]
    eor r3, r3, r5, ror #10
    ldr r5, [sp, #220]
    bic r6, r2, r1, ror #29
    eor r4, r4, r5, ror #29
    eor r7, r0, r6, ror #3
    ror r7, r7, #27
    str r7, [lr, #40]
    eor r8, r8, r7
    bic r6, r3, r2, ror #31
    eor r7, r1, r6, ror #4
    ror r7, r7, #27
    str r7, [lr, #48]
    eor r9, r9, r7
    bic r6, r4, r3, ror #25
    eor r7, r2, r6, ror #8
    ror r7, r7, #30
    str r7, [lr, #56]
    eor r10, r10, r7
    bic r6, r0, r4, ror #11
    eor r7, r3, r6, ror #28
    ror r7, r7, #31
    str r7, [lr, #64]
    eor r11, r11, r7
    bic r6, r1, r0
    eor r7, r4, r6, ror #21
    ror r7, r7, #6
    str r7, [lr, #72]
    eor r12, r12, r7
    ldr r0, [sp, #12]
    ldr r5, [sp, #212]
    ldr r1, [sp, #56]
    eor r0, r0, r5, ror #30
    ldr r5, [sp, #216]
    ldr r2, [sp, #108]
    eor r1, r1, r5, ror #25
    ldr r5, [sp, #228]
    ldr r3, [sp, #152]
    eor r2, r2, r5, ror #14
    ldr r5, [sp, #232]
    ldr r4, [sp, #160]
    eor r3, r3, r5, ror #7
    ldr r5, [sp, #200]
    bic r6, r2, r1, ror #6
    eor r4, r4, r5, ror #29
    eor r7, r0, r6, ror #30
    ror r7, r7, #1
    str r7, [lr, #80]
    eor r8, r8, r7
    bic r6, r3, r2, ror #1
    eor r7, r1, r6, ror #25
    ror r7, r7, #5
    str r7, [lr, #88]
    eor r9, r9, r7
    bic r6, r4, r3, ror #8
    eor r7, r2, r6, ror #23
    ror r7, r7, #31
    str r7, [lr, #96]
    eor r10, r10, r7
    bic r6, r0, r4, ror #21
    eor r7, r3, r6, ror #3
    ror r7, r7, #30
    str r7, [lr, #104]
    eor r11, r11, r7
    bic r6, r1, r0, ror #28
    eor r7, r4, r6, ror #15
    ror r7, r7, #22
    str r7, [lr, #112]
    eor r12, r12, r7
    ldr r0, [sp, #36]
    ldr r5, [sp, #236]
    ldr r1, [sp, #40]
    eor r0, r0, r5, ror #12
    ldr r5, [sp, #200]
    ldr r2, [sp, #88]
    eor r1, r1, r5, ror #28
    ldr r5, [sp, #208]
    ldr r3, [sp, #140]
    eor r2, r2, r5, ror #5
    ldr r5, [sp, #220]
    ldr r4, [sp, #184]
    eor r3, r3, r5, ror #11
    ldr r5, [sp, #224]
    bic r6, r2, r1, ror #24
    eor r4, r4, r5, ror #3
    eor r7, r0, r6, ror #7
    ror r7, r7, #15
    str r7, [lr, #120]
    eor r8, r8, r7
    bic r6, r3, r2, ror #7
    eor r7, r1, r6, ror #1
    ror r7, r7, #14
    str r7, [lr, #128]
    eor r9, r9, r7
    bic r6, r4, r3, ror #20
    eor r7, r2, r6, ror #5
    ror r7, r7, #22
    str r7, [lr, #136]
    eor r10, r10, r7
    bic r6, r0, r4, ror #12
    eor r7, r3, r6
    ror r7, r7, #15
    str r7, [lr, #144]
    eor r11, r11, r7
    bic r6, r1, r0, ror #1
    eor r7, r4, r6, ror #19
    ror r7, r7, #27
    str r7, [lr, #152]
    eor r12, r12, r7
    ldr r0, [sp, #16]
    ldr r5, [sp, #216]
    ldr r1, [sp, #68]
    eor r0, r0, r5, ror #7
    ldr r5, [sp, #228]
    ldr r2, [sp, #116]
    eor r1, r1, r5, ror #16
    ldr r5, [sp, #236]
    ldr r3, [sp, #124]
    eor r2, r2, r5, ror #6
    ldr r5, [sp, #204]
    ldr r4, [sp, #168]
    eor r3, r3, r5, ror #18
    ldr r5, [sp, #208]
    bic r6, r2, r1, ror #31
    eor r4, r4, r5, ror #4
    eor r7, r0, r6, ror #20
    ror r7, r7, #27
    str r7, [lr, #160]
    eor r8, r8, r7
    bic r6, r3, r2, ror #25
    eor r7, r1, r6, ror #8
    ror r7, r7, #14
    str r7, [lr, #168]
    eor r9, r9, r7
    bic r6, r4, r3, ror #27
    eor r7, r2, r6, ror #12
    ror r7, r7, #15
    str r7, [lr, #176]
    eor r10, r10, r7
    bic r6, r0, r4
    eor r7, r3, r6, ror #5
    ror r7, r7, #22
    str r7, [lr, #184]
    eor r11, r11, r7
    bic r6, r1, r0, ror #13
    eor r7, r4, r6, ror #19
    ror r7, r7, #27
    str r7, [lr, #192]
    eor r12, r12, r7
    str r8, [sp, #240]
    str r9, [sp, #244]
    str r10, [sp, #248]
    str r11, [sp, #252]
    str r12, [sp, #256]
    ldr r0, [sp, #4]
    ldr r5, [sp, #204]
    ldr r1, [sp, #52]
    eor r0, r0, r5, ror #29
    ldr r5, [sp, #212]
    ldr r2, [sp, #96]
    eor r1, r1, r5, ror #28
    ldr r5, [sp, #216]
    ldr r3, [sp, #144]
    eor r2, r2, r5, ror #14
    ldr r5, [sp, #224]
    ldr r4, [sp, #196]
    eor r3, r3, r5, ror #10
    ldr r5, [sp, #236]
    bic r6, r2, r1, ror #16
    eor r4, r4, r5, ror #28
    ldr r5, [sp, #260]
    ldr r5, [r5, #28]
    eor r8, r0, r6, ror #30
    eor r8, r8, r5
    str r8, [lr, #4]
    bic r6, r3, r2, ror #24
    eor r9, r1, r6, ror #24
    ror r9, r9, #14
    str r9, [lr, #12]
    bic r6, r4, r3
    eor r10, r2, r6, ror #8
    ror r10, r10, #30
    str r10, [lr, #20]
    bic r6, r0, r4, ror #6
    eor r11, r6, r3, ror #6
    str r11, [lr, #28]
    bic r6, r1, r0, ror #18
    eor r12, r4, r6, ror #8
    ror r12, r12, #6
    str r12, [lr, #36]
    ldr r0, [sp, #28]
    ldr r5, [sp, #228]
    ldr r1, [sp, #76]
    eor r0, r0, r5, ror #17
    ldr r5, [sp, #236]
    ldr r2, [sp, #80]
    eor r1, r1, r5, ror #4
    ldr r5, [sp, #200]
    ldr r3, [sp, #128]
    eor r2, r2, r5, ror #29
    ldr r5, [sp, #208]
    ldr r4, [sp, #176]
    eor r3, r3, r5, ror #11
    ldr r5, [sp, #216]
    bic r6, r2, r1, ror #29
    eor r4, r4, r5, ror #29
    eor r7, r0, r6, ror #3
    ror r7, r7, #27
    str r7, [lr, #44]
    eor r8, r8, r7
    bic r6, r3, r2, ror #31
    eor r7, r1, r6, ror #4
    ror r7, r7, #27
    str r7, [lr, #52]
    eor r9, r9, r7
    bic r6, r4, r3, ror #25
    eor r7, r2, r6, ror #8
    ror r7, r7, #30
    str r7, [lr, #60]
    eor r10, r10, r7
    bic r6, r0, r4, ror #11
    eor r7, r3, r6, ror #28
    ror r7, r7, #31
    str r7, [lr, #68]
    eor r11, r11, r7
    bic r6, r1, r0
    eor r7, r4, r6, ror #21
    ror r7, r7, #6
    str r7, [lr, #76]
    eor r12, r12, r7
    ldr r0, [sp, #8]
    ldr r5, [sp, #208]
    ldr r1, [sp, #60]
    eor r0, r0, r5, ror #31
    ldr r5, [sp, #220]
    ldr r2, [sp, #104]
    eor r1, r1, r5, ror #26
    ldr r5, [sp, #224]
    ldr r3, [sp, #156]
    eor r2, r2, r5, ror #15
    ldr r5, [sp, #236]
    ldr r4, [sp, #164]
    eor r3, r3, r5, ror #7
    ldr r5, [sp, #204]
    bic r6, r2, r1, ror #6
    eor r4, r4, r5, ror #30
    eor r7, r0, r6, ror #30
    ror r7, r7, #1
    str r7, [lr, #84]
    eor r8, r8, r7
    bic r6, r3, r2, ror #1
    eor r7, r1, r6, ror #25
    ror r7, r7, #5
    str r7, [lr, #92]
    eor r9, r9, r7
    bic r6, r4, r3, ror #8
    eor r7, r2, r6, ror #23
    ror r7, r7, #31
    str r7, [lr, #100]
    eor r10, r10, r7
    bic r6, r0, r4, ror #21
    eor r7, r3, r6, ror #3
    ror r7, r7, #30
    str r7, [lr, #108]
    eor r11, r11, r7
    bic r6, r1, r0, ror #28
    eor r7, r4, r6, ror #15
    ror r7, r7, #22
    str r7, [lr, #116]
    eor r12, r12, r7
    ldr r0, [sp, #32]
    ldr r5, [sp, #232]
    ldr r1, [sp, #44]
    eor r0, r0, r5, ror #13
    ldr r5, [sp, #204]
    ldr r2, [sp, #92]
    eor r1, r1, r5, ror #29
    ldr r5, [sp, #212]
    ldr r3, [sp, #136]
    eor r2, r2, r5, ror #5
    ldr r5, [sp, #216]
    ldr r4, [sp, #188]
    eor r3, r3, r5, ror #11
    ldr r5, [sp, #228]
    bic r6, r2, r1, ror #24
    eor r4, r4, r5, ror #3
    eor r7, r0, r6, ror #7
    ror r7, r7, #15
    str r7, [lr, #124]
    eor r8, r8, r7
    bic r6, r3, r2, ror #7
    eor r7, r1, r6, ror #1
    ror r7, r7, #14
    str r7, [lr, #132]
    eor r9, r9, r7
    bic r6, r4, r3, ror #20
    eor r7, r2, r6, ror #5
    ror r7, r7, #22
    str r7, [lr, #140]
    eor r10, r10, r7
    bic r6, r0, r4, ror #12
    eor r7, r3, r6
    ror r7, r7, #15
    str r7, [lr, #148]
    eor r11, r11, r7
    bic r6, r1, r0, ror #1
    eor r7, r4, r6, ror #19
    ror r7, r7, #27
    str r7, [lr, #156]
    eor r12, r12, r7
    ldr r0, [sp, #20]
    ldr r5, [sp, #220]
    ldr r1, [sp, #64]
    eor r0, r0, r5, ror #8
    ldr r5, [sp, #224]
    ldr r2, [sp, #112]
    eor r1, r1, r5, ror #17
    ldr r5, [sp, #232]
    ldr r3, [sp, #120]
    eor r2, r2, r5, ror #7
    ldr r5, [sp, #200]
    ldr r4, [sp, #172]
    eor r3, r3, r5, ror #18
    ldr r5, [sp, #212]
    bic r6, r2, r1, ror #31
    eor r4, r4, r5, ror #4
    eor r7, r0, r6, ror #20
    ror r7, r7, #27
    str r7, [lr, #164]
    eor r8, r8, r7
    bic r6, r3, r2, ror #25
    eor r7, r1, r6, ror #8
    ror r7, r7, #14
    str r7, [lr, #172]
    eor r9, r9, r7
    bic r6, r4, r3, ror #27
    eor r7, r2, r6, ror #12
    ror r7, r7, #15
    str r7, [lr, #180]
    eor r10, r10, r7
    bic r6, r0, r4
    eor r7, r3, r6, ror #5
    ror r7, r7, #22
    str r7, [lr, #188]
    eor r11, r11, r7
    bic r6, r1, r0, ror #13
    eor r7, r4, r6, ror #19
    ror r7, r7, #27
    str r7, [lr, #196]
    eor r12, r12, r7
    ldr r4, [sp, #256]
    ldr r1, [sp, #244]
    ldr r0, [sp, #240]
    ldr r2, [sp, #248]
    ldr r3, [sp, #252]
    eor r5, r4, r9, ror #31
    str r5, [sp, #200]
    eor r6, r12, r1
    str r6, [sp, #204]
    eor r5, r0, r10, ror #31
    str r5, [sp, #208]
    eor r6, r8, r2
    str r6, [sp, #212]
    eor r5, r1, r11, ror #31
    str r5, [sp, #216]
    eor r6, r9, r3
    str r6, [sp, #220]
    eor r5, r2, r12, ror #31
    str r5, [sp, #224]
    eor r6, r10, r4
    str r6, [sp, #228]
    eor r5, r3, r8, ror #31
    str r5, [sp, #232]
    eor r6, r11, r0
    str r6, [sp, #236]
    ldr r0, [sp, #260]
    adds r0, #32
    str r0, [sp, #260]
    ldr r0, [sp, #264]
    subs r0, #1
    str r0, [sp, #264]
    bne.w loop
    // round 20
    ldr r0, [lr, #0]
    ldr r5, [sp, #200]
    ldr r1, [lr, #48]
    eor r0, r0, r5
    ldr r5, [sp, #208]
    ldr r2, [lr, #100]
    eor r1, r1, r5
    ldr r5, [sp, #220]
    ldr r3, [lr, #148]
    eor r2, r2, r5
    ldr r5, [sp, #228]
    ldr r4, [lr, #192]
    eor r3, r3, r5
    ldr r5, [sp, #232]
    bic r6, r2, r1
    eor r4, r4, r5
    ldr r5, [sp, #260]
    ldr r5, [r5, #0]
    eor r8, r0, r6, ror #10
    eor r8, r8, r5
    str r8, [sp, #0]
    bic r6, r3, r2, ror #21
    eor r9, r1, r6, ror #11
    str r9, [sp, #8]
    bic r6, r4, r3, ror #28
    eor r10, r2, r6, ror #15
    str r10, [sp, #16]
    bic r6, r0, r4, ror #25
    eor r11, r3, r6, ror #11
    str r11, [sp, #24]
    bic r6, r1, r0, ror #22
    eor r12, r4, r6, ror #17
    str r12, [sp, #32]
    ldr r0, [lr, #24]
    ldr r5, [sp, #224]
    ldr r1, [lr, #72]
    eor r0, r0, r5
    ldr r5, [sp, #232]
    ldr r2, [lr, #84]
    eor r1, r1, r5
    ldr r5, [sp, #204]
    ldr r3, [lr, #132]
    eor r2, r2, r5
    ldr r5, [sp, #212]
    ldr r4, [lr, #180]
    eor r3, r3, r5
    ldr r5, [sp, #220]
    bic r6, r2, r1, ror #24
    eor r4, r4, r5
    eor r7, r0, r6, ror #12
    str r7, [sp, #40]
    eor r8, r8, r7, ror #18
    bic r6, r3, r2, ror #21
    eor r7, r1, r6, ror #19
    str r7, [sp, #48]
    eor r9, r9, r7, ror #12
    bic r6, r4, r3, ror #8
    eor r7, r2, r6, ror #3
    str r7, [sp, #56]
    eor r10, r10, r7, ror #20
    bic r6, r0, r4, ror #15
    eor r7, r3, r6, ror #9
    str r7, [sp, #64]
    eor r11, r11, r7, ror #20
    bic r6, r1, r0, ror #28
    eor r7, r4, r6, ror #21
    str r7, [sp, #72]
    eor r12, r12, r7, ror #8
    ldr r0, [lr, #12]
    ldr r5, [sp, #212]
    ldr r1, [lr, #56]
    eor r0, r0, r5
    ldr r5, [sp, #216]
    ldr r2, [lr, #108]
    eor r1, r1, r5
    ldr r5, [sp, #228]
    ldr r3, [lr, #152]
    eor r2, r2, r5
    ldr r5, [sp, #232]
    ldr r4, [lr, #160]
    eor r3, r3, r5
    ldr r5, [sp, #200]
    bic r6, r2, r1, ror #10
    eor r4, r4, r5
    eor r7, r0, r6, ror #20
    str r7, [sp, #80]
    eor r8, r8, r7, ror #31
    bic r6, r3, r2, ror #23
    eor r7, r1, r6, ror #31
    str r7, [sp, #88]
    eor r9, r9, r7, ror #19
    bic r6, r4, r3, ror #5
    eor r7, r2, r6, ror #4
    str r7, [sp, #96]
    eor r10, r10, r7, ror #9
    bic r6, r0, r4, ror #24
    eor r7, r3, r6, ror #3
    str r7, [sp, #104]
    eor r11, r11, r7, ror #7
    bic r6, r1, r0, ror #2
    eor r7, r4, r6, ror #6
    str r7, [sp, #112]
    eor r12, r12, r7, ror #30
    ldr r0, [lr, #36]
    ldr r5, [sp, #236]
    ldr r1, [lr, #40]
    eor r0, r0, r5
    ldr r5, [sp, #200]
    ldr r2, [lr, #88]
    eor r1, r1, r5
    ldr r5, [sp, #208]
    ldr r3, [lr, #140]
    eor r2, r2, r5
    ldr r5, [sp, #220]
    ldr r4, [lr, #184]
    eor r3, r3, r5
    ldr r5, [sp, #224]
    bic r6, r2, r1, ror #19
    eor r4, r4, r5
    eor r7, r0, r6, ror #9
    str r7, [sp, #120]
    eor r8, r8, r7, ror #18
    bic r6, r3, r2, ror #3
    eor r7, r1, r6, ror #10
    str r7, [sp, #128]
    eor r9, r9, r7, ror #4
    bic r6, r4, r3, ror #20
    eor r7, r2, r6, ror #9
    str r7, [sp, #136]
    eor r10, r10, r7, ror #17
    bic r6, r0, r4, ror #18
    eor r7, r3, r6, ror #26
    str r7, [sp, #144]
    eor r11, r11, r7, ror #3
    bic r6, r1, r0, ror #4
    eor r7, r4, r6, ror #10
    str r7, [sp, #152]
    eor r12, r12, r7, ror #11
    ldr r0, [lr, #16]
    ldr r5, [sp, #216]
    ldr r1, [lr, #68]
    eor r0, r0, r5
    ldr r5, [sp, #228]
    ldr r2, [lr, #116]
    eor r1, r1, r5
    ldr r5, [sp, #236]
    ldr r3, [lr, #124]
    eor r2, r2, r5
    ldr r5, [sp, #204]
    ldr r4, [lr, #168]
    eor r3, r3, r5
    ldr r5, [sp, #208]
    bic r6, r2, r1, ror #24
    eor r4, r4, r5
    eor r7, r0, r6, ror #11
    str r7, [sp, #160]
    eor r8, r8, r7, ror #1
    bic r6, r3, r2, ror #1
    eor r7, r1, r6, ror #7
    str r7, [sp, #168]
    eor r9, r9, r7, ror #26
    bic r6, r4, r3, ror #12
    eor r7, r2, r6, ror #19
    str r7, [sp, #176]
    eor r10, r10, r7, ror #2
    bic r6, r0, r4, ror #30
    eor r7, r3, r6, ror #22
    str r7, [sp, #184]
    eor r11, r11, r7, ror #22
    bic r6, r1, r0, ror #29
    eor r7, r4, r6, ror #5
    str r7, [sp, #192]
    eor r12, r12, r7, ror #6
    str r8, [sp, #240]
    str r9, [sp, #244]
    str r10, [sp, #248]
    str r11, [sp, #252]
    str r12, [sp, #256]
    ldr r0, [lr, #4]
    ldr r5, [sp, #204]
    ldr r1, [lr, #52]
    eor r0, r0, r5
    ldr r5, [sp, #212]
    ldr r2, [lr, #96]
    eor r1, r1, r5
    ldr r5, [sp, #216]
    ldr r3, [lr, #144]
    eor r2, r2, r5
    ldr r5, [sp, #224]
    ldr r4, [lr, #196]
    eor r3, r3, r5
    ldr r5, [sp, #236]
    bic r6, r2, r1, ror #31
    eor r4, r4, r5
    ldr r5, [sp, #260]
    ldr r5, [r5, #4]
    eor r8, r0, r6, ror #11
    eor r8, r8, r5
    str r8, [sp, #4]
    bic r6, r3, r2, ror #21
    eor r9, r1, r6, ror #12
    str r9, [sp, #12]
    bic r6, r4, r3, ror #29
    eor r10, r2, r6, ror #14
    str r10, [sp, #20]
    bic r6, r0, r4, ror #25
    eor r11, r3, r6, ror #10
    str r11, [sp, #28]
    bic r6, r1, r0, ror #22
    eor r12, r4, r6, ror #17
    str r12, [sp, #36]
    ldr r0, [lr, #28]
    ldr r5, [sp, #228]
    ldr r1, [lr, #76]
    eor r0, r0, r5
    ldr r5, [sp, #236]
    ldr r2, [lr, #80]
    eor r1, r1, r5
    ldr r5, [sp, #200]
    ldr r3, [lr, #128]
    eor r2, r2, r5
    ldr r5, [sp, #208]
    ldr r4, [lr, #176]
    eor r3, r3, r5
    ldr r5, [sp, #216]
    bic r6, r2, r1, ror #23
    eor r4, r4, r5
    eor r7, r0, r6, ror #13
    str r7, [sp, #44]
    eor r8, r8, r7, ror #18
    bic r6, r3, r2, ror #21
    eor r7, r1, r6, ror #20
    str r7, [sp, #52]
    eor r9, r9, r7, ror #12
    bic r6, r4, r3, ror #8
    eor r7, r2, r6, ror #3
    str r7, [sp, #60]
    eor r10, r10, r7, ror #20
    bic r6, r0, r4, ror #16
    eor r7, r3, r6, ror #8
    str r7, [sp, #68]
    eor r11, r11, r7, ror #20
    bic r6, r1, r0, ror #28
    eor r7, r4, r6, ror #20
    str r7, [sp, #76]
    eor r12, r12, r7, ror #9
    ldr r0, [lr, #8]
    ldr r5, [sp, #208]
    ldr r1, [lr, #60]
    eor r0, r0, r5
    ldr r5, [sp, #220]
    ldr r2, [lr, #104]
    eor r1, r1, r5
    ldr r5, [sp, #224]
    ldr r3, [lr, #156]
    eor r2, r2, r5
    ldr r5, [sp, #236]
    ldr r4, [lr, #164]
    eor r3, r3, r5
    ldr r5, [sp, #204]
    bic r6, r2, r1, ror #9
    eor r4, r4, r5
    eor r7, r0, r6, ror #20
    str r7, [sp, #84]
    eor r8, r8, r7
    bic r6, r3, r2, ror #24
    eor r7, r1, r6, ror #31
    str r7, [sp, #92]
    eor r9, r9, r7, ror #19
    bic r6, r4, r3, ror #5
    eor r7, r2, r6, ror #3
    str r7, [sp, #100]
    eor r10, r10, r7, ror #9
    bic r6, r0, r4, ror #23
    eor r7, r3, r6, ror #4
    str r7, [sp, #108]
    eor r11, r11, r7, ror #6
    bic r6, r1, r0, ror #3
    eor r7, r4, r6, ror #6
    str r7, [sp, #116]
    eor r12, r12, r7, ror #30
    ldr r0, [lr, #32]
    ldr r5, [sp, #232]
    ldr r1, [lr, #44]
    eor r0, r0, r5
    ldr r5, [sp, #204]
    ldr r2, [lr, #92]
    eor r1, r1, r5
    ldr r5, [sp, #212]
    ldr r3, [lr, #136]
    eor r2, r2, r5
    ldr r5, [sp, #216]
    ldr r4, [lr, #188]
    eor r3, r3, r5
    ldr r5, [sp, #228]
    bic r6, r2, r1, ror #19
    eor r4, r4, r5
    eor r7, r0, r6, ror #8
    str r7, [sp, #124]
    eor r8, r8, r7, ror #19
    bic r6, r3, r2, ror #2
    eor r7, r1, r6, ror #11
    str r7, [sp, #132]
    eor r9, r9, r7, ror #4
    bic r6, r4, r3, ror #21
    eor r7, r2, r6, ror #9
    str r7, [sp, #140]
    eor r10, r10, r7, ror #16
    bic r6, r0, r4, ror #17
    eor r7, r3, r6, ror #26
    str r7, [sp, #148]
    eor r11, r11, r7, ror #3
    bic r6, r1, r0, ror #5
    eor r7, r4, r6, ror #10
    str r7, [sp, #156]
    eor r12, r12, r7, ror #11
    ldr r0, [lr, #20]
    ldr r5, [sp, #220]
    ldr r1, [lr, #64]
    eor r0, r0, r5
    ldr r5, [sp, #224]
    ldr r2, [lr, #112]
    eor r1, r1, r5
    ldr r5, [sp, #232]
    ldr r3, [lr, #120]
    eor r2, r2, r5
    ldr r5, [sp, #200]
    ldr r4, [lr, #172]
    eor r3, r3, r5
    ldr r5, [sp, #212]
    bic r6, r2, r1, ror #24
    eor r4, r4, r5
    eor r7, r0, r6, ror #12
    str r7, [sp, #164]
    eor r8, r8, r7, ror #1
    bic r6, r3, r2, ror #1
    eor r7, r1, r6, ror #7
    str r7, [sp, #172]
    eor r9, r9, r7, ror #27
    bic r6, r4, r3, ror #13
    eor r7, r2, r6, ror #18
    str r7, [sp, #180]
    eor r10, r10, r7, ror #2
    bic r6, r0, r4, ror #30
    eor r7, r3, r6, ror #21
    str r7, [sp, #188]
    eor r11, r11, r7, ror #22
    bic r6, r1, r0, ror #28
    eor r7, r4, r6, ror #6
    str r7, [sp, #196]
    eor r12, r12, r7, ror #6
    ldr r4, [sp, #256]
    ldr r1, [sp, #244]
    ldr r0, [sp, #240]
    ldr r2, [sp, #248]
    ldr r3, [sp, #252]
    eor r5, r4, r9, ror #16
    str r5, [sp, #200]
    eor r6, r12, r1, ror #17
    str r6, [sp, #204]
    eor r5, r0, r10, ror #10
    str r5, [sp, #208]
    eor r6, r8, r2, ror #10
    str r6, [sp, #212]
    eor r5, r1, r11, ror #11
    str r5, [sp, #216]
    eor r6, r9, r3, ror #11
    str r6, [sp, #220]
    eor r5, r2, r12, ror #14
    str r5, [sp, #224]
    eor r6, r10, r4, ror #14
    str r6, [sp, #228]
    eor r5, r3, r8, ror #10
    str r5, [sp, #232]
    eor r6, r11, r0, ror #10
    str r6, [sp, #236]
    // round 21
    ldr r0, [sp, #0]
    ldr r5, [sp, #200]
    ldr r1, [sp, #48]
    eor r0, r0, r5, ror #25
    ldr r5, [sp, #208]
    ldr r2, [sp, #100]
    eor r1, r1, r5, ror #10
    ldr r5, [sp, #220]
    ldr r3, [sp, #148]
    eor r2, r2, r5, ror #22
    ldr r5, [sp, #228]
    ldr r4, [sp, #192]
    eor r3, r3, r5, ror #18
    ldr r5, [sp, #232]
    bic r6, r2, r1, ror #2
    eor r4, r4, r5, ror #22
    ldr r5, [sp, #260]
    ldr r5, [r5, #8]
    eor r8, r0, r6, ror #30
    eor r8, r8, r5
    str r8, [lr, #0]
    bic r6, r3, r2, ror #16
    eor r9, r1, r6, ror #14
    str r9, [lr, #8]
    bic r6, r4, r3, ror #22
    eor r10, r2, r6, ror #26
    str r10, [lr, #16]
    bic r6, r0, r4, ror #24
    eor r11, r3, r6, ror #18
    str r11, [lr, #24]
    bic r6, r1, r0
    eor r12, r4, r6, ror #8
    str r12, [lr, #32]
    ldr r0, [sp, #24]
    ldr r5, [sp, #224]
    ldr r1, [sp, #72]
    eor r0, r0, r5, ror #21
    ldr r5, [sp, #232]
    ldr r2, [sp, #84]
    eor r1, r1, r5, ror #20
    ldr r5, [sp, #204]
    ldr r3, [sp, #132]
    eor r2, r2, r5, ror #25
    ldr r5, [sp, #212]
    ldr r4, [sp, #180]
    eor r3, r3, r5, ror #18
    ldr r5, [sp, #220]
    bic r6, r2, r1, ror #25
    eor r4, r4, r5, ror #29
    eor r7, r0, r6, ror #23
    str r7, [lr, #40]
    eor r8, r8, r7, ror #7
    bic r6, r3, r2, ror #7
    eor r7, r1, r6
    str r7, [lr, #48]
    eor r9, r9, r7, ror #23
    bic r6, r4, r3, ror #9
    eor r7, r2, r6, ror #16
    str r7, [lr, #56]
    eor r10, r10, r7
    bic r6, r0, r4, ror #7
    eor r7, r3, r6, ror #16
    str r7, [lr, #64]
    eor r11, r11, r7, ror #9
    bic r6, r1, r0, ror #16
    eor r7, r4, r6, ror #9
    str r7, [lr, #72]
    eor r12, r12, r7, ror #22
    ldr r0, [sp, #12]
    ldr r5, [sp, #212]
    ldr r1, [sp, #56]
    eor r0, r0, r5, ror #22
    ldr r5, [sp, #216]
    ldr r2, [sp, #108]
    eor r1, r1, r5, ror #12
    ldr r5, [sp, #228]
    ldr r3, [sp, #152]
    eor r2, r2, r5, ror #15
    ldr r5, [sp, #232]
    ldr r4, [sp, #160]
    eor r3, r3, r5, ror #17
    ldr r5, [sp, #200]
    bic r6, r2, r1, ror #12
    eor r4, r4, r5, ror #24
    eor r7, r0, r6, ror #6
    str r7, [lr, #80]
    eor r8, r8, r7, ror #9
    bic r6, r3, r2, ror #15
    eor r7, r1, r6, ror #5
    str r7, [lr, #88]
    eor r9, r9, r7, ror #27
    bic r6, r4, r3, ror #8
    eor r7, r2, r6, ror #9
    str r7, [lr, #96]
    eor r10, r10, r7, ror #17
    bic r6, r0, r4, ror #15
    eor r7, r3, r6, ror #9
    str r7, [lr, #104]
    eor r11, r11, r7, ror #18
    bic r6, r1, r0, ror #14
    eor r7, r4, r6, ror #3
    str r7, [lr, #112]
    eor r12, r12, r7
    ldr r0, [sp, #36]
    ldr r5, [sp, #236]
    ldr r1, [sp, #40]
    eor r0, r0, r5, ror #29
    ldr r5, [sp, #200]
    ldr r2, [sp, #88]
    eor r1, r1, r5, ror #7
    ldr r5, [sp, #208]
    ldr r3, [sp, #140]
    eor r2, r2, r5, ror #3
    ldr r5, [sp, #220]
    ldr r4, [sp, #184]
    eor r3, r3, r5, ror #15
    ldr r5, [sp, #224]
    bic r6, r2, r1, ror #8
    eor r4, r4, r5, ror #31
    eor r7, r0, r6, ror #13
    str r7, [lr, #120]
    eor r8, r8, r7, ror #11
    bic r6, r3, r2, ror #5
    eor r7, r1, r6, ror #19
    str r7, [lr, #128]
    eor r9, r9, r7
    bic r6, r4, r3, ror #4
    eor r7, r2, r6, ror #23
    str r7, [lr, #136]
    eor r10, r10, r7, ror #26
    bic r6, r0, r4, ror #4
    eor r7, r3, r6, ror #24
    str r7, [lr, #144]
    eor r11, r11, r7, ror #5
    bic r6, r1, r0, ror #11
    eor r7, r4, r6, ror #17
    str r7, [lr, #152]
    eor r12, r12, r7, ror #23
    ldr r0, [sp, #16]
    ldr r5, [sp, #216]
    ldr r1, [sp, #68]
    eor r0, r0, r5
    ldr r5, [sp, #228]
    ldr r2, [sp, #116]
    eor r1, r1, r5, ror #1
    ldr r5, [sp, #236]
    ldr r3, [sp, #124]
    eor r2, r2, r5, ror #31
    ldr r5, [sp, #204]
    ldr r4, [sp, #168]
    eor r3, r3, r5, ror #6
    ldr r5, [sp, #208]
    bic r6, r2, r1, ror #11
    eor r4, r4, r5, ror #28
    eor r7, r0, r6, ror #24
    str r7, [lr, #160]
    eor r8, r8, r7, ror #11
    bic r6, r3, r2, ror #5
    eor r7, r1, r6, ror #16
    str r7, [lr, #168]
    eor r9, r9, r7, ror #14
    bic r6, r4, r3, ror #27
    eor r7, r2, r6
    str r7, [lr, #176]
    eor r10, r10, r7, ror #5
    bic r6, r0, r4, ror #24
    eor r7, r3, r6, ror #13
    str r7, [lr, #184]
    eor r11, r11, r7, ror #16
    bic r6, r1, r0, ror #29
    eor r7, r4, r6, ror #11
    str r7, [lr, #192]
    eor r12, r12, r7, ror #11
    str r8, [sp, #240]
    str r9, [sp, #244]
    str r10, [sp, #248]
    str r11, [sp, #252]
    str r12, [sp, #256]
    ldr r0, [sp, #4]
    ldr r5, [sp, #204]
    ldr r1, [sp, #52]
    eor r0, r0, r5, ror #25
    ldr r5, [sp, #212]
    ldr r2, [sp, #96]
    eor r1, r1, r5, ror #10
    ldr r5, [sp, #216]
    ldr r3, [sp, #144]
    eor r2, r2, r5, ror #23
    ldr r5, [sp, #224]
    ldr r4, [sp, #196]
    eor r3, r3, r5, ror #18
    ldr r5, [sp, #236]
    bic r6, r2, r1, ror #2
    eor r4, r4, r5, ror #23
    ldr r5, [sp, #260]
    ldr r5, [r5, #12]
    eor r8, r0, r6, ror #30
    eor r8, r8, r5
    str r8, [lr, #4]
    bic r6, r3, r2, ror #16
    eor r9, r1, r6, ror #14
    str r9, [lr, #12]
    bic r6, r4, r3, ror #22
    eor r10, r2, r6, ror #26
    str r10, [lr, #20]
    bic r6, r0, r4, ror #24
    eor r11, r3, r6, ror #18
    str r11, [lr, #28]
    bic r6, r1, r0
    eor r12, r4, r6, ror #8
    str r12, [lr, #36]
    ldr r0, [sp, #28]
    ldr r5, [sp, #228]
    ldr r1, [sp, #76]
    eor r0, r0, r5, ror #21
    ldr r5, [sp, #236]
    ldr r2, [sp, #80]
    eor r1, r1, r5, ror #20
    ldr r5, [sp, #200]
    ldr r3, [sp, #128]
    eor r2, r2, r5, ror #26
    ldr r5, [sp, #208]
    ldr r4, [sp, #176]
    eor r3, r3, r5, ror #18
    ldr r5, [sp, #216]
    bic r6, r2, r1, ror #26
    eor r4, r4, r5, ror #30
    eor r7, r0, r6, ror #22
    str r7, [lr, #44]
    eor r8, r8, r7, ror #8
    bic r6, r3, r2, ror #6
    eor r7, r1, r6
    str r7, [lr, #52]
    eor r9, r9, r7, ror #24
    bic r6, r4, r3, ror #10
    eor r7, r2, r6, ror #16
    str r7, [lr, #60]
    eor r10, r10, r7
    bic r6, r0, r4, ror #6
    eor r7, r3, r6, ror #16
    str r7, [lr, #68]
    eor r11, r11, r7, ror #10
    bic r6, r1, r0, ror #16
    eor r7, r4, r6, ror #10
    str r7, [lr, #76]
    eor r12, r12, r7, ror #22
    ldr r0, [sp, #8]
    ldr r5, [sp, #208]
    ldr r1, [sp, #60]
    eor r0, r0, r5, ror #22
    ldr r5, [sp, #220]
    ldr r2, [sp, #104]
    eor r1, r1, r5, ror #11
    ldr r5, [sp, #224]
    ldr r3, [sp, #156]
    eor r2, r2, r5, ror #14
    ldr r5, [sp, #236]
    ldr r4, [sp, #164]
    eor r3, r3, r5, ror #18
    ldr r5, [sp, #204]
    bic r6, r2, r1, ror #12
    eor r4, r4, r5, ror #24
    eor r7, r0, r6, ror #6
    str r7, [lr, #84]
    eor r8, r8, r7, ror #10
    bic r6, r3, r2, ror #16
    eor r7, r1, r6, ror #4
    str r7, [lr, #92]
    eor r9, r9, r7, ror #28
    bic r6, r4, r3, ror #8
    eor r7, r2, r6, ror #8
    str r7, [lr, #100]
    eor r10, r10, r7, ror #18
    bic r6, r0, r4, ror #14
    eor r7, r3, r6, ror #10
    str r7, [lr, #108]
    eor r11, r11, r7, ror #18
    bic r6, r1, r0, ror #14
    eor r7, r4, r6, ror #4
    str r7, [lr, #116]
    eor r12, r12, r7
    ldr r0, [sp, #32]
    ldr r5, [sp, #232]
    ldr r1, [sp, #44]
    eor r0, r0, r5, ror #28
    ldr r5, [sp, #204]
    ldr r2, [sp, #92]
    eor r1, r1, r5, ror #7
    ldr r5, [sp, #212]
    ldr r3, [sp, #136]
    eor r2, r2, r5, ror #3
    ldr r5, [sp, #216]
    ldr r4, [sp, #188]
    eor r3, r3, r5, ror #15
    ldr r5, [sp, #228]
    bic r6, r2, r1, ror #8
    eor r4, r4, r5, ror #31
    eor r7, r0, r6, ror #12
    str r7, [lr, #124]
    eor r8, r8, r7, ror #12
    bic r6, r3, r2, ror #4
    eor r7, r1, r6, ror #20
    str r7, [lr, #132]
    eor r9, r9, r7
    bic r6, r4, r3, ror #4
    eor r7, r2, r6, ror #24
    str r7, [lr, #140]
    eor r10, r10, r7, ror #26
    bic r6, r0, r4, ror #4
    eor r7, r3, r6, ror #24
    str r7, [lr, #148]
    eor r11, r11, r7, ror #6
    bic r6, r1, r0, ror #12
    eor r7, r4, r6, ror #16
    str r7, [lr, #156]
    eor r12, r12, r7, ror #24
    ldr r0, [sp, #20]
    ldr r5, [sp, #220]
    ldr r1, [sp, #64]
    eor r0, r0, r5, ror #31
    ldr r5, [sp, #224]
    ldr r2, [sp, #112]
    eor r1, r1, r5, ror #1
    ldr r5, [sp, #232]
    ldr r3, [sp, #120]
    eor r2, r2, r5, ror #30
    ldr r5, [sp, #200]
    ldr r4, [sp, #172]
    eor r3, r3, r5, ror #7
    ldr r5, [sp, #212]
    bic r6, r2, r1, ror #10
    eor r4, r4, r5, ror #27
    eor r7, r0, r6, ror #24
    str r7, [lr, #164]
    eor r8, r8, r7, ror #12
    bic r6, r3, r2, ror #6
    eor r7, r1, r6, ror #16
    str r7, [lr, #172]
    eor r9, r9, r7, ror #14
    bic r6, r4, r3, ror #26
    eor r7, r2, r6
    str r7, [lr, #180]
    eor r10, r10, r7, ror #6
    bic r6, r0, r4, ror #24
    eor r7, r3, r6, ror #14
    str r7, [lr, #188]
    eor r11, r11, r7, ror #16
    bic r6, r1, r0, ror #30
    eor r7, r4, r6, ror #10
    str r7, [lr, #196]
    eor r12, r12, r7, ror #12
    ldr r4, [sp, #256]
    ldr r1, [sp, #244]
    ldr r0, [sp, #240]
    ldr r2, [sp, #248]
    ldr r3, [sp, #252]
    eor r5, r4, r9, ror #7
    str r5, [sp, #200]
    eor r6, r12, r1, ror #8
    str r6, [sp, #204]
    eor r5, r0, r10, ror #29
    str r5, [sp, #208]
    eor r6, r8, r2, ror #30
    str r6, [sp, #212]
    eor r5, r1, r11, ror #13
    str r5, [sp, #216]
    eor r6, r9, r3, ror #14
    str r6, [sp, #220]
    eor r5, r2, r12, ror #25
    str r5, [sp, #224]
    eor r6, r10, r4, ror #26
    str r6, [sp, #228]
    eor r5, r3, r8, ror #17
    str r5, [sp, #232]
    eor r6, r11, r0, ror #18
    str r6, [sp, #236]
    // round 22
    ldr r0, [lr, #0]
    ldr r5, [sp, #200]
    ldr r1, [lr, #48]
    eor r0, r0, r5, ror #24
    ldr r5, [sp, #208]
    ldr r2, [lr, #100]
    eor r1, r1, r5, ror #9
    ldr r5, [sp, #220]
    ldr r3, [lr, #148]
    eor r2, r2, r5, ror #16
    ldr r5, [sp, #228]
    ldr r4, [lr, #192]
    eor r3, r3, r5, ror #10
    ldr r5, [sp, #232]
    bic r6, r2, r1, ror #7
    eor r4, r4, r5, ror #11
    ldr r5, [sp, #260]
    ldr r5, [r5, #16]
    eor r8, r0, r6, ror #26
    eor r8, r8, r5
    str r8, [sp, #0]
    bic r6, r3, r2, ror #17
    eor r9, r1, r6, ror #8
    str r9, [sp, #8]
    bic r6, r4, r3, ror #13
    eor r10, r2, r6, ror #2
    str r10, [sp, #16]
    bic r6, r0, r4, ror #28
    eor r11, r3, r6, ror #23
    str r11, [sp, #24]
    bic r6, r1, r0, ror #31
    eor r12, r4, r6, ror #5
    str r12, [sp, #32]
    ldr r0, [lr, #24]
    ldr r5, [sp, #224]
    ldr r1, [lr, #72]
    eor r0, r0, r5, ror #16
    ldr r5, [sp, #232]
    ldr r2, [lr, #84]
    eor r1, r1, r5
    ldr r5, [sp, #204]
    ldr r3, [lr, #132]
    eor r2, r2, r5, ror #14
    ldr r5, [sp, #212]
    ldr r4, [lr, #180]
    eor r3, r3, r5
    ldr r5, [sp, #220]
    bic r6, r2, r1, ror #28
    eor r4, r4, r5, ror #28
    eor r7, r0, r6, ror #8
    str r7, [sp, #40]
    eor r8, r8, r7
    bic r6, r3, r2, ror #31
    eor r7, r1, r6, ror #5
    str r7, [sp, #48]
    eor r9, r9, r7, ror #3
    bic r6, r4, r3, ror #4
    eor r7, r2, r6, ror #29
    str r7, [sp, #56]
    eor r10, r10, r7, ror #14
    bic r6, r0, r4, ror #5
    eor r7, r3, r6, ror #23
    str r7, [sp, #64]
    eor r11, r11, r7
    bic r6, r1, r0, ror #28
    eor r7, r4, r6, ror #31
    str r7, [sp, #72]
    eor r12, r12, r7, ror #9
    ldr r0, [lr, #12]
    ldr r5, [sp, #212]
    ldr r1, [lr, #56]
    eor r0, r0, r5
    ldr r5, [sp, #216]
    ldr r2, [lr, #108]
    eor r1, r1, r5, ror #2
    ldr r5, [sp, #228]
    ldr r3, [lr, #152]
    eor r2, r2, r5, ror #30
    ldr r5, [sp, #232]
    ldr r4, [lr, #160]
    eor r3, r3, r5, ror #31
    ldr r5, [sp, #200]
    bic r6, r2, r1, ror #8
    eor r4, r4, r5, ror #13
    eor r7, r0, r6, ror #20
    str r7, [sp, #80]
    eor r8, r8, r7, ror #31
    bic r6, r3, r2, ror #8
    eor r7, r1, r6, ror #16
    str r7, [sp, #88]
    eor r9, r9, r7, ror #26
    bic r6, r4, r3, ror #9
    eor r7, r2, r6, ror #15
    str r7, [sp, #96]
    eor r10, r10, r7, ror #25
    bic r6, r0, r4, ror #3
    eor r7, r3, r6, ror #20
    str r7, [sp, #104]
    eor r11, r11, r7, ror #2
    bic r6, r1, r0, ror #4
    eor r7, r4, r6, ror #25
    str r7, [sp, #112]
    eor r12, r12, r7, ror #6
    ldr r0, [lr, #36]
    ldr r5, [sp, #236]
    ldr r1, [lr, #40]
    eor r0, r0, r5, ror #22
    ldr r5, [sp, #200]
    ldr r2, [lr, #88]
    eor r1, r1, r5, ror #17
    ldr r5, [sp, #208]
    ldr r3, [lr, #140]
    eor r2, r2, r5, ror #5
    ldr r5, [sp, #220]
    ldr r4, [lr, #184]
    eor r3, r3, r5, ror #8
    ldr r5, [sp, #224]
    bic r6, r2, r1, ror #31
    eor r4, r4, r5
    eor r7, r0, r6, ror #12
    str r7, [sp, #120]
    eor r8, r8, r7, ror #10
    bic r6, r3, r2, ror #6
    eor r7, r1, r6, ror #27
    str r7, [sp, #128]
    eor r9, r9, r7, ror #20
    bic r6, r4, r3, ror #14
    eor r7, r2, r6, ror #12
    str r7, [sp, #136]
    eor r10, r10, r7, ror #28
    bic r6, r0, r4, ror #24
    eor r7, r3, r6, ror #26
    str r7, [sp, #144]
    eor r11, r11, r7, ror #7
    bic r6, r1, r0, ror #21
    eor r7, r4, r6, ror #19
    str r7, [sp, #152]
    eor r12, r12, r7, ror #6
    ldr r0, [lr, #16]
    ldr r5, [sp, #216]
    ldr r1, [lr, #68]
    eor r0, r0, r5, ror #2
    ldr r5, [sp, #228]
    ldr r2, [lr, #116]
    eor r1, r1, r5, ror #6
    ldr r5, [sp, #236]
    ldr r3, [lr, #124]
    eor r2, r2, r5, ror #22
    ldr r5, [sp, #204]
    ldr r4, [lr, #168]
    eor r3, r3, r5, ror #12
    ldr r5, [sp, #208]
    bic r6, r2, r1, ror #24
    eor r4, r4, r5, ror #18
    eor r7, r0, r6, ror #5
    str r7, [sp, #160]
    eor r8, r8, r7, ror #31
    bic r6, r3, r2, ror #13
    eor r7, r1, r6, ror #27
    str r7, [sp, #168]
    eor r9, r9, r7, ror #27
    bic r6, r4, r3, ror #10
    eor r7, r2, r6, ror #9
    str r7, [sp, #176]
    eor r10, r10, r7, ror #10
    bic r6, r0, r4, ror #14
    eor r7, r3, r6, ror #8
    str r7, [sp, #184]
    eor r11, r11, r7, ror #14
    bic r6, r1, r0, ror #3
    eor r7, r4, r6, ror #15
    str r7, [sp, #192]
    eor r12, r12, r7, ror #17
    str r8, [sp, #240]
    str r9, [sp, #244]
    str r10, [sp, #248]
    str r11, [sp, #252]
    str r12, [sp, #256]
    ldr r0, [lr, #4]
    ldr r5, [sp, #204]
    ldr r1, [lr, #52]
    eor r0, r0, r5, ror #24
    ldr r5, [sp, #212]
    ldr r2, [lr, #96]
    eor r1, r1, r5, ror #8
    ldr r5, [sp, #216]
    ldr r3, [lr, #144]
    eor r2, r2, r5, ror #17
    ldr r5, [sp, #224]
    ldr r4, [lr, #196]
    eor r3, r3, r5, ror #11
    ldr r5, [sp, #236]
    bic r6, r2, r1, ror #8
    eor r4, r4, r5, ror #10
    ldr r5, [sp, #260]
    ldr r5, [r5, #20]
    eor r8, r0, r6, ror #26
    eor r8, r8, r5
    str r8, [sp, #4]
    bic r6, r3, r2, ror #17
    eor r9, r1, r6, ror #7
    str r9, [sp, #12]
    bic r6, r4, r3, ror #12
    eor r10, r2, r6, ror #3
    str r10, [sp, #20]
    bic r6, r0, r4, ror #29
    eor r11, r3, r6, ror #23
    str r11, [sp, #28]
    bic r6, r1, r0, ror #30
    eor r12, r4, r6, ror #5
    str r12, [sp, #36]
    ldr r0, [lr, #28]
    ldr r5, [sp, #228]
    ldr r1, [lr, #76]
    eor r0, r0, r5, ror #16
    ldr r5, [sp, #236]
    ldr r2, [lr, #80]
    eor r1, r1, r5
    ldr r5, [sp, #200]
    ldr r3, [lr, #128]
    eor r2, r2, r5, ror #15
    ldr r5, [sp, #208]
    ldr r4, [lr, #176]
    eor r3, r3, r5
    ldr r5, [sp, #216]
    bic r6, r2, r1, ror #28
    eor r4, r4, r5, ror #29
    eor r7, r0, r6, ror #8
    str r7, [sp, #44]
    eor r8, r8, r7
    bic r6, r3, r2, ror #30
    eor r7, r1, r6, ror #6
    str r7, [sp, #52]
    eor r9, r9, r7, ror #2
    bic r6, r4, r3, ror #5
    eor r7, r2, r6, ror #29
    str r7, [sp, #60]
    eor r10, r10, r7, ror #14
    bic r6, r0, r4, ror #5
    eor r7, r3, r6, ror #22
    str r7, [sp, #68]
    eor r11, r11, r7, ror #1
    bic r6, r1, r0, ror #28
    eor r7, r4, r6, ror #31
    str r7, [sp, #76]
    eor r12, r12, r7, ror #8
    ldr r0, [lr, #8]
    ldr r5, [sp, #208]
    ldr r1, [lr, #60]
    eor r0, r0, r5
    ldr r5, [sp, #220]
    ldr r2, [lr, #104]
    eor r1, r1, r5, ror #2
    ldr r5, [sp, #224]
    ldr r3, [lr, #156]
    eor r2, r2, r5, ror #30
    ldr r5, [sp, #236]
    ldr r4, [lr, #164]
    eor r3, r3, r5, ror #30
    ldr r5, [sp, #204]
    bic r6, r2, r1, ror #7
    eor r4, r4, r5, ror #12
    eor r7, r0, r6, ror #20
    str r7, [sp, #84]
    eor r8, r8, r7
    bic r6, r3, r2, ror #8
    eor r7, r1, r6, ror #17
    str r7, [sp, #92]
    eor r9, r9, r7, ror #25
    bic r6, r4, r3, ror #9
    eor r7, r2, r6, ror #15
    str r7, [sp, #100]
    eor r10, r10, r7, ror #26
    bic r6, r0, r4, ror #3
    eor r7, r3, r6, ror #20
    str r7, [sp, #108]
    eor r11, r11, r7, ror #3
    bic r6, r1, r0, ror #5
    eor r7, r4, r6, ror #24
    str r7, [sp, #116]
    eor r12, r12, r7, ror #6
    ldr r0, [lr, #32]
    ldr r5, [sp, #232]
    ldr r1, [lr, #44]
    eor r0, r0, r5, ror #22
    ldr r5, [sp, #204]
    ldr r2, [lr, #92]
    eor r1, r1, r5, ror #16
    ldr r5, [sp, #212]
    ldr r3, [lr, #136]
    eor r2, r2, r5, ror #4
    ldr r5, [sp, #216]
    ldr r4, [lr, #188]
    eor r3, r3, r5, ror #8
    ldr r5, [sp, #228]
    bic r6, r2, r1, ror #31
    eor r4, r4, r5
    eor r7, r0, r6, ror #12
    str r7, [sp, #124]
    eor r8, r8, r7, ror #11
    bic r6, r3, r2, ror #6
    eor r7, r1, r6, ror #27
    str r7, [sp, #132]
    eor r9, r9, r7, ror #20
    bic r6, r4, r3, ror #15
    eor r7, r2, r6, ror #11
    str r7, [sp, #140]
    eor r10, r10, r7, ror #29
    bic r6, r0, r4, ror #23
    eor r7, r3, r6, ror #26
    str r7, [sp, #148]
    eor r11, r11, r7, ror #8
    bic r6, r1, r0, ror #21
    eor r7, r4, r6, ror #20
    str r7, [sp, #156]
    eor r12, r12, r7, ror #5
    ldr r0, [lr, #20]
    ldr r5, [sp, #220]
    ldr r1, [lr, #64]
    eor r0, r0, r5, ror #2
    ldr r5, [sp, #224]
    ldr r2, [lr, #112]
    eor r1, r1, r5, ror #7
    ldr r5, [sp, #232]
    ldr r3, [lr, #120]
    eor r2, r2, r5, ror #22
    ldr r5, [sp, #200]
    ldr r4, [lr, #172]
    eor r3, r3, r5, ror #13
    ldr r5, [sp, #212]
    bic r6, r2, r1, ror #23
    eor r4, r4, r5, ror #18
    eor r7, r0, r6, ror #6
    str r7, [sp, #164]
    eor r8, r8, r7, ror #31
    bic r6, r3, r2, ror #14
    eor r7, r1, r6, ror #27
    str r7, [sp, #172]
    eor r9, r9, r7, ror #26
    bic r6, r4, r3, ror #10
    eor r7, r2, r6, ror #8
    str r7, [sp, #180]
    eor r10, r10, r7, ror #11
    bic r6, r0, r4, ror #14
    eor r7, r3, r6, ror #8
    str r7, [sp, #188]
    eor r11, r11, r7, ror #14
    bic r6, r1, r0, ror #3
    eor r7, r4, r6, ror #15
    str r7, [sp, #196]
    eor r12, r12, r7, ror #16
    ldr r4, [sp, #256]
    ldr r1, [sp, #244]
    ldr r0, [sp, #240]
    ldr r2, [sp, #248]
    ldr r3, [sp, #252]
    eor r5, r4, r9, ror #5
    str r5, [sp, #200]
    eor r6, r12, r1, ror #4
    str r6, [sp, #204]
    eor r5, r0, r10, ror #25
    str r5, [sp, #208]
    eor r6, r8, r2, ror #26
    str r6, [sp, #212]
    eor r5, r1, r11, ror #7
    str r5, [sp, #216]
    eor r6, r9, r3, ror #7
    str r6, [sp, #220]
    eor r5, r2, r12, ror #2
    str r5, [sp, #224]
    eor r6, r10, r4, ror #2
    str r6, [sp, #228]
    eor r5, r3, r8, ror #22
    str r5, [sp, #232]
    eor r6, r11, r0, ror #23
    str r6, [sp, #236]
    // round 23: whole, or lanes 0-4 only
    ldr r0, [sp, #268]
    cmp r0, #0
    bne.w short
    ldr r0, [sp, #0]
    ldr r5, [sp, #200]
    ldr r1, [sp, #48]
    eor r0, r0, r5, ror #28
    ldr r5, [sp, #208]
    ldr r2, [sp, #100]
    eor r1, r1, r5, ror #28
    ldr r5, [sp, #220]
    ldr r3, [sp, #148]
    eor r2, r2, r5, ror #14
    ldr r5, [sp, #228]
    ldr r4, [sp, #192]
    eor r3, r3, r5, ror #9
    ldr r5, [sp, #232]
    bic r6, r2, r1, ror #16
    eor r4, r4, r5, ror #28
    ldr r5, [sp, #260]
    ldr r5, [r5, #24]
    eor r7, r0, r6, ror #30
    eor r7, r7, r5
    str r7, [lr, #0]
    bic r6, r3, r2, ror #24
    eor r7, r1, r6, ror #24
    ror r7, r7, #14
    str r7, [lr, #8]
    bic r6, r4, r3
    eor r7, r2, r6, ror #8
    ror r7, r7, #30
    str r7, [lr, #16]
    bic r6, r0, r4, ror #6
    eor r7, r6, r3, ror #6
    str r7, [lr, #24]
    bic r6, r1, r0, ror #18
    eor r7, r4, r6, ror #8
    ror r7, r7, #6
    str r7, [lr, #32]
    ldr r0, [sp, #24]
    ldr r5, [sp, #224]
    ldr r1, [sp, #72]
    eor r0, r0, r5, ror #17
    ldr r5, [sp, #232]
    ldr r2, [sp, #84]
    eor r1, r1, r5, ror #4
    ldr r5, [sp, #204]
    ldr r3, [sp, #132]
    eor r2, r2, r5, ror #29
    ldr r5, [sp, #212]
    ldr r4, [sp, #180]
    eor r3, r3, r5, ror #10
    ldr r5, [sp, #220]
    bic r6, r2, r1, ror #29
    eor r4, r4, r5, ror #29
    eor r7, r0, r6, ror #3
    ror r7, r7, #27
    str r7, [lr, #40]
    bic r6, r3, r2, ror #31
    eor r7, r1, r6, ror #4
    ror r7, r7, #27
    str r7, [lr, #48]
    bic r6, r4, r3, ror #25
    eor r7, r2, r6, ror #8
    ror r7, r7, #30
    str r7, [lr, #56]
    bic r6, r0, r4, ror #11
    eor r7, r3, r6, ror #28
    ror r7, r7, #31
    str r7, [lr, #64]
    bic r6, r1, r0
    eor r7, r4, r6, ror #21
    ror r7, r7, #6
    str r7, [lr, #72]
    ldr r0, [sp, #12]
    ldr r5, [sp, #212]
    ldr r1, [sp, #56]
    eor r0, r0, r5, ror #30
    ldr r5, [sp, #216]
    ldr r2, [sp, #108]
    eor r1, r1, r5, ror #25
    ldr r5, [sp, #228]
    ldr r3, [sp, #152]
    eor r2, r2, r5, ror #14
    ldr r5, [sp, #232]
    ldr r4, [sp, #160]
    eor r3, r3, r5, ror #7
    ldr r5, [sp, #200]
    bic r6, r2, r1, ror #6
    eor r4, r4, r5, ror #29
    eor r7, r0, r6, ror #30
    ror r7, r7, #1
    str r7, [lr, #80]
    bic r6, r3, r2, ror #1
    eor r7, r1, r6, ror #25
    ror r7, r7, #5
    str r7, [lr, #88]
    bic r6, r4, r3, ror #8
    eor r7, r2, r6, ror #23
    ror r7, r7, #31
    str r7, [lr, #96]
    bic r6, r0, r4, ror #21
    eor r7, r3, r6, ror #3
    ror r7, r7, #30
    str r7, [lr, #104]
    bic r6, r1, r0, ror #28
    eor r7, r4, r6, ror #15
    ror r7, r7, #22
    str r7, [lr, #112]
    ldr r0, [sp, #36]
    ldr r5, [sp, #236]
    ldr r1, [sp, #40]
    eor r0, r0, r5, ror #12
    ldr r5, [sp, #200]
    ldr r2, [sp, #88]
    eor r1, r1, r5, ror #28
    ldr r5, [sp, #208]
    ldr r3, [sp, #140]
    eor r2, r2, r5, ror #5
    ldr r5, [sp, #220]
    ldr r4, [sp, #184]
    eor r3, r3, r5, ror #11
    ldr r5, [sp, #224]
    bic r6, r2, r1, ror #24
    eor r4, r4, r5, ror #3
    eor r7, r0, r6, ror #7
    ror r7, r7, #15
    str r7, [lr, #120]
    bic r6, r3, r2, ror #7
    eor r7, r1, r6, ror #1
    ror r7, r7, #14
    str r7, [lr, #128]
    bic r6, r4, r3, ror #20
    eor r7, r2, r6, ror #5
    ror r7, r7, #22
    str r7, [lr, #136]
    bic r6, r0, r4, ror #12
    eor r7, r3, r6
    ror r7, r7, #15
    str r7, [lr, #144]
    bic r6, r1, r0, ror #1
    eor r7, r4, r6, ror #19
    ror r7, r7, #27
    str r7, [lr, #152]
    ldr r0, [sp, #16]
    ldr r5, [sp, #216]
    ldr r1, [sp, #68]
    eor r0, r0, r5, ror #7
    ldr r5, [sp, #228]
    ldr r2, [sp, #116]
    eor r1, r1, r5, ror #16
    ldr r5, [sp, #236]
    ldr r3, [sp, #124]
    eor r2, r2, r5, ror #6
    ldr r5, [sp, #204]
    ldr r4, [sp, #168]
    eor r3, r3, r5, ror #18
    ldr r5, [sp, #208]
    bic r6, r2, r1, ror #31
    eor r4, r4, r5, ror #4
    eor r7, r0, r6, ror #20
    ror r7, r7, #27
    str r7, [lr, #160]
    bic r6, r3, r2, ror #25
    eor r7, r1, r6, ror #8
    ror r7, r7, #14
    str r7, [lr, #168]
    bic r6, r4, r3, ror #27
    eor r7, r2, r6, ror #12
    ror r7, r7, #15
    str r7, [lr, #176]
    bic r6, r0, r4
    eor r7, r3, r6, ror #5
    ror r7, r7, #22
    str r7, [lr, #184]
    bic r6, r1, r0, ror #13
    eor r7, r4, r6, ror #19
    ror r7, r7, #27
    str r7, [lr, #192]
    ldr r0, [sp, #4]
    ldr r5, [sp, #204]
    ldr r1, [sp, #52]
    eor r0, r0, r5, ror #29
    ldr r5, [sp, #212]
    ldr r2, [sp, #96]
    eor r1, r1, r5, ror #28
    ldr r5, [sp, #216]
    ldr r3, [sp, #144]
    eor r2, r2, r5, ror #14
    ldr r5, [sp, #224]
    ldr r4, [sp, #196]
    eor r3, r3, r5, ror #10
    ldr r5, [sp, #236]
    bic r6, r2, r1, ror #16
    eor r4, r4, r5, ror #28
    ldr r5, [sp, #260]
    ldr r5, [r5, #28]
    eor r7, r0, r6, ror #30
    eor r7, r7, r5
    str r7, [lr, #4]
    bic r6, r3, r2, ror #24
    eor r7, r1, r6, ror #24
    ror r7, r7, #14
    str r7, [lr, #12]
    bic r6, r4, r3
    eor r7, r2, r6, ror #8
    ror r7, r7, #30
    str r7, [lr, #20]
    bic r6, r0, r4, ror #6
    eor r7, r6, r3, ror #6
    str r7, [lr, #28]
    bic r6, r1, r0, ror #18
    eor r7, r4, r6, ror #8
    ror r7, r7, #6
    str r7, [lr, #36]
    ldr r0, [sp, #28]
    ldr r5, [sp, #228]
    ldr r1, [sp, #76]
    eor r0, r0, r5, ror #17
    ldr r5, [sp, #236]
    ldr r2, [sp, #80]
    eor r1, r1, r5, ror #4
    ldr r5, [sp, #200]
    ldr r3, [sp, #128]
    eor r2, r2, r5, ror #29
    ldr r5, [sp, #208]
    ldr r4, [sp, #176]
    eor r3, r3, r5, ror #11
    ldr r5, [sp, #216]
    bic r6, r2, r1, ror #29
    eor r4, r4, r5, ror #29
    eor r7, r0, r6, ror #3
    ror r7, r7, #27
    str r7, [lr, #44]
    bic r6, r3, r2, ror #31
    eor r7, r1, r6, ror #4
    ror r7, r7, #27
    str r7, [lr, #52]
    bic r6, r4, r3, ror #25
    eor r7, r2, r6, ror #8
    ror r7, r7, #30
    str r7, [lr, #60]
    bic r6, r0, r4, ror #11
    eor r7, r3, r6, ror #28
    ror r7, r7, #31
    str r7, [lr, #68]
    bic r6, r1, r0
    eor r7, r4, r6, ror #21
    ror r7, r7, #6
    str r7, [lr, #76]
    ldr r0, [sp, #8]
    ldr r5, [sp, #208]
    ldr r1, [sp, #60]
    eor r0, r0, r5, ror #31
    ldr r5, [sp, #220]
    ldr r2, [sp, #104]
    eor r1, r1, r5, ror #26
    ldr r5, [sp, #224]
    ldr r3, [sp, #156]
    eor r2, r2, r5, ror #15
    ldr r5, [sp, #236]
    ldr r4, [sp, #164]
    eor r3, r3, r5, ror #7
    ldr r5, [sp, #204]
    bic r6, r2, r1, ror #6
    eor r4, r4, r5, ror #30
    eor r7, r0, r6, ror #30
    ror r7, r7, #1
    str r7, [lr, #84]
    bic r6, r3, r2, ror #1
    eor r7, r1, r6, ror #25
    ror r7, r7, #5
    str r7, [lr, #92]
    bic r6, r4, r3, ror #8
    eor r7, r2, r6, ror #23
    ror r7, r7, #31
    str r7, [lr, #100]
    bic r6, r0, r4, ror #21
    eor r7, r3, r6, ror #3
    ror r7, r7, #30
    str r7, [lr, #108]
    bic r6, r1, r0, ror #28
    eor r7, r4, r6, ror #15
    ror r7, r7, #22
    str r7, [lr, #116]
    ldr r0, [sp, #32]
    ldr r5, [sp, #232]
    ldr r1, [sp, #44]
    eor r0, r0, r5, ror #13
    ldr r5, [sp, #204]
    ldr r2, [sp, #92]
    eor r1, r1, r5, ror #29
    ldr r5, [sp, #212]
    ldr r3, [sp, #136]
    eor r2, r2, r5, ror #5
    ldr r5, [sp, #216]
    ldr r4, [sp, #188]
    eor r3, r3, r5, ror #11
    ldr r5, [sp, #228]
    bic r6, r2, r1, ror #24
    eor r4, r4, r5, ror #3
    eor r7, r0, r6, ror #7
    ror r7, r7, #15
    str r7, [lr, #124]
    bic r6, r3, r2, ror #7
    eor r7, r1, r6, ror #1
    ror r7, r7, #14
    str r7, [lr, #132]
    bic r6, r4, r3, ror #20
    eor r7, r2, r6, ror #5
    ror r7, r7, #22
    str r7, [lr, #140]
    bic r6, r0, r4, ror #12
    eor r7, r3, r6
    ror r7, r7, #15
    str r7, [lr, #148]
    bic r6, r1, r0, ror #1
    eor r7, r4, r6, ror #19
    ror r7, r7, #27
    str r7, [lr, #156]
    ldr r0, [sp, #20]
    ldr r5, [sp, #220]
    ldr r1, [sp, #64]
    eor r0, r0, r5, ror #8
    ldr r5, [sp, #224]
    ldr r2, [sp, #112]
    eor r1, r1, r5, ror #17
    ldr r5, [sp, #232]
    ldr r3, [sp, #120]
    eor r2, r2, r5, ror #7
    ldr r5, [sp, #200]
    ldr r4, [sp, #172]
    eor r3, r3, r5, ror #18
    ldr r5, [sp, #212]
    bic r6, r2, r1, ror #31
    eor r4, r4, r5, ror #4
    eor r7, r0, r6, ror #20
    ror r7, r7, #27
    str r7, [lr, #164]
    bic r6, r3, r2, ror #25
    eor r7, r1, r6, ror #8
    ror r7, r7, #14
    str r7, [lr, #172]
    bic r6, r4, r3, ror #27
    eor r7, r2, r6, ror #12
    ror r7, r7, #15
    str r7, [lr, #180]
    bic r6, r0, r4
    eor r7, r3, r6, ror #5
    ror r7, r7, #22
    str r7, [lr, #188]
    bic r6, r1, r0, ror #13
    eor r7, r4, r6, ror #19
    ror r7, r7, #27
    str r7, [lr, #196]
    b.w done
short:
    ldr r0, [sp, #0]
    ldr r5, [sp, #200]
    ldr r1, [sp, #48]
    eor r0, r0, r5, ror #28
    ldr r5, [sp, #208]
    ldr r2, [sp, #100]
    eor r1, r1, r5, ror #28
    ldr r5, [sp, #220]
    ldr r3, [sp, #148]
    eor r2, r2, r5, ror #14
    ldr r5, [sp, #228]
    ldr r4, [sp, #192]
    eor r3, r3, r5, ror #9
    ldr r5, [sp, #232]
    bic r6, r2, r1, ror #16
    eor r4, r4, r5, ror #28
    ldr r5, [sp, #260]
    ldr r5, [r5, #24]
    eor r7, r0, r6, ror #30
    eor r7, r7, r5
    str r7, [lr, #0]
    bic r6, r3, r2, ror #24
    eor r7, r1, r6, ror #24
    ror r7, r7, #14
    str r7, [lr, #8]
    bic r6, r4, r3
    eor r7, r2, r6, ror #8
    ror r7, r7, #30
    str r7, [lr, #16]
    bic r6, r0, r4, ror #6
    eor r7, r6, r3, ror #6
    str r7, [lr, #24]
    bic r6, r1, r0, ror #18
    eor r7, r4, r6, ror #8
    ror r7, r7, #6
    str r7, [lr, #32]
    ldr r0, [sp, #4]
    ldr r5, [sp, #204]
    ldr r1, [sp, #52]
    eor r0, r0, r5, ror #29
    ldr r5, [sp, #212]
    ldr r2, [sp, #96]
    eor r1, r1, r5, ror #28
    ldr r5, [sp, #216]
    ldr r3, [sp, #144]
    eor r2, r2, r5, ror #14
    ldr r5, [sp, #224]
    ldr r4, [sp, #196]
    eor r3, r3, r5, ror #10
    ldr r5, [sp, #236]
    bic r6, r2, r1, ror #16
    eor r4, r4, r5, ror #28
    ldr r5, [sp, #260]
    ldr r5, [r5, #28]
    eor r7, r0, r6, ror #30
    eor r7, r7, r5
    str r7, [lr, #4]
    bic r6, r3, r2, ror #24
    eor r7, r1, r6, ror #24
    ror r7, r7, #14
    str r7, [lr, #12]
    bic r6, r4, r3
    eor r7, r2, r6, ror #8
    ror r7, r7, #30
    str r7, [lr, #20]
    bic r6, r0, r4, ror #6
    eor r7, r6, r3, ror #6
    str r7, [lr, #28]
    bic r6, r1, r0, ror #18
    eor r7, r4, r6, ror #8
    ror r7, r7, #6
    str r7, [lr, #36]
done:
    add sp, #272
    pop {r4-r11, pc}
    .size kc_perm_asm, . - kc_perm_asm

