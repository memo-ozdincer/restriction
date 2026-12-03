
kernels.so:     file format elf64-x86-64


Disassembly of section .init:

Disassembly of section .plt:

Disassembly of section .plt.got:

Disassembly of section .text:

0000000000010050 <affine-0xc0>:
   10050:	lea    0x38bfb1(%rip),%rdi        # 39c008 <__TMC_END__>
   10057:	lea    0x38bfaa(%rip),%rax        # 39c008 <__TMC_END__>
   1005e:	cmp    %rdi,%rax
   10061:	je     10078 <__cxa_finalize@plt+0x38>
   10063:	mov    0x38bf76(%rip),%rax        # 39bfe0 <_ITM_deregisterTMCloneTable@Base>
   1006a:	test   %rax,%rax
   1006d:	je     10078 <__cxa_finalize@plt+0x38>
   1006f:	jmp    *%rax
   10071:	nopl   0x0(%rax)
   10078:	ret
   10079:	nopl   0x0(%rax)
   10080:	lea    0x38bf81(%rip),%rdi        # 39c008 <__TMC_END__>
   10087:	lea    0x38bf7a(%rip),%rsi        # 39c008 <__TMC_END__>
   1008e:	sub    %rdi,%rsi
   10091:	mov    %rsi,%rax
   10094:	shr    $0x3f,%rsi
   10098:	sar    $0x3,%rax
   1009c:	add    %rax,%rsi
   1009f:	sar    %rsi
   100a2:	je     100b8 <__cxa_finalize@plt+0x78>
   100a4:	mov    0x38bf45(%rip),%rax        # 39bff0 <_ITM_registerTMCloneTable@Base>
   100ab:	test   %rax,%rax
   100ae:	.byte 0x74

Disassembly of section .fini:
