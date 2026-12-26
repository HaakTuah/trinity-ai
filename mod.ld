/* Keep hook and import names intact. RecompModTool uses the section suffixes. */
MEMORY {
    mod (rwx) : ORIGIN = 0x81000000, LENGTH = 64M
}
SECTIONS {
    /DISCARD/ : { *(.comment .reginfo .pdr .MIPS.abiflags .got) }
}
