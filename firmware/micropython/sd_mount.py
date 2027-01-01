"""Montage carte SD FNK0085 (SDMMC 1-bit : CMD=38, CLK=39, D0=40)."""
import machine
import vfs

_SD_MOUNTED = False


def mount_sd(force: bool = False) -> None:
    global _SD_MOUNTED
    if _SD_MOUNTED and not force:
        return
    import os

    try:
        os.listdir("/sd")
        _SD_MOUNTED = True
        return
    except OSError:
        pass

    sd = machine.SDCard(
        slot=1,
        width=1,
        sck=machine.Pin(39),
        cmd=machine.Pin(38),
        data=(machine.Pin(40),),
    )
    vfs.mount(sd, "/sd")
    _SD_MOUNTED = True