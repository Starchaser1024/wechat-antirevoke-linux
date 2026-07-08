# WeChat Linux 4.1.1 Anti-Revoke Patch

Experimental anti-revoke byte patch for the official Linux WeChat 4.1.1
AppImage on x86-64 Linux.

This repository does not contain WeChat binaries, AppImages, extracted
AppDirs, or patched executable files. It only contains scripts and notes
for applying a local byte patch to a user-provided binary.

## Tested Target

- Distribution: Arch Linux
- Package: `wechat-appimage 4.1.1-3`
- AppImage: `/opt/wechat-appimage/wechat-appimage.AppImage`
- Extracted AppDir: `/tmp/wechat-antirevoke-work/squashfs-root`
- Target ELF: `/tmp/wechat-antirevoke-work/squashfs-root/opt/wechat/wechat`

Expected original SHA256:

```text
e476a594325da076ea83432aa131695f7314b2d663f2035b8fab63261440da9b
```

## Patch Behavior

The patch changes the `revokemsg` dispatch branch so the dedicated revoke
handler is skipped.

Effect:

- revoked messages are preserved
- revoke notification/tip is not shown
- ordinary message send/receive remained stable in initial testing

Patch bytes:

```text
VA        0x4a6f4e3
file off  0x4a6e4e3
original  0f 84 dd 00 00 00
patched   e9 de 00 00 00 90
```

## Usage

Run from this repository directory:

```bash
./wechat_antirevoke.sh status
./wechat_antirevoke.sh backup
./wechat_antirevoke.sh patch
./wechat_antirevoke.sh verify
./wechat_antirevoke.sh run
```

One-command test start:

```bash
./wechat_antirevoke.sh start
```

Restore the full original binary from backup:

```bash
./wechat_antirevoke.sh restore
```

## Notes

The default target is:

```text
/tmp/wechat-antirevoke-work/squashfs-root/opt/wechat/wechat
```

The default backup is:

```text
/tmp/wechat-antirevoke-work/squashfs-root/opt/wechat/wechat.orig
```

Do not patch `/opt/wechat-appimage/wechat-appimage.AppImage` directly.
Test with an extracted AppDir first.

See `WECHAT_ANTIREVOKE_NOTES.md` for reverse-engineering notes and rejected
candidate details.

## Disclaimer

This is an experimental local binary patch for research purposes. It may
break WeChat, stop working after updates, or violate the application's terms.
Use at your own risk.
