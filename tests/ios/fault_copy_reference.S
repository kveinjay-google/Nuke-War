#if defined(__APPLE__)
#define RF_SYMBOL(name) _##name
#else
#define RF_SYMBOL(name) name
#endif
// Darwin arm64 faultable memcpy boundary, deliberately opaque to LLVM.
// No noexcept/nounwind declaration: callers need EH edges for GuestResume.
// Non-overlapping regions only, matching memcpy. No atomic semantics.
.text
.p2align 2
.globl RF_SYMBOL(rf_faultable_copy_reference)
RF_SYMBOL(rf_faultable_copy_reference):
.cfi_startproc
stp x29,x30,[sp,#-16]!
.cfi_def_cfa_offset 16
.cfi_offset x29,-16
.cfi_offset x30,-8
mov x29,sp
cbz x2,2f
1:
ldrb w3,[x1],#1
strb w3,[x0],#1
subs x2,x2,#1
b.ne 1b
2:
ldp x29,x30,[sp],#16
.cfi_def_cfa_offset 0
ret
.cfi_endproc

#if defined(__ELF__)
.section .note.GNU-stack,"",%progbits
#endif
