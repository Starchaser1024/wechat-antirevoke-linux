# WeChat 4.1.1 Linux Anti-Revoke Notes

Target:

- AppImage: `/opt/wechat-appimage/wechat-appimage.AppImage`
- Extracted test AppDir: `/tmp/wechat-antirevoke-work/squashfs-root`
- Patched test binary: `/tmp/wechat-antirevoke-work/squashfs-root/opt/wechat/wechat`
- Original backup in test AppDir: `/tmp/wechat-antirevoke-work/squashfs-root/opt/wechat/wechat.orig`

Verified original binary:

```text
sha256 e476a594325da076ea83432aa131695f7314b2d663f2035b8fab63261440da9b
```

Rejected candidate:

```text
VA        0x4cee8c6
file off  0x4ced8c6
original  0f 28 05 83 ad d0 fb
patched   e9 66 04 00 00 90 90
```

Rejected effect:

```asm
4cee8c6: jmp 4ceed31
```

This was intended to skip a suspected original-message handling block after `CoQueryMessageBySvrId`, while preserving the later revoke-notice construction path starting at `0x4ceed31`.

Result: rejected. It affects normal post-login message sync/send paths. The test client could send/receive at login, then later stopped receiving and sending messages. Do not use this patch.

Current candidate:

```text
VA        0x4a6f4e3
file off  0x4a6e4e3
original  0f 84 dd 00 00 00
patched   e9 de 00 00 00 90
```

Current effect:

```asm
4a6f4d9: mov    rdi,rsp
4a6f4dc: call   50b0f90          ; predicate for "revokemsg"
4a6f4e1: test   al,al
4a6f4e3: jmp    4a6f5c6          ; skip revoke handler 4d27780
```

Rationale: this is the narrow `revokemsg` dispatch branch in the XML/sysmsg handler chain. It avoids the dedicated revoke handler while leaving ordinary message sync/storage paths untouched.

Test result: accepted as a working legacy-style anti-revoke candidate. Revoked messages are preserved, but no revoke notification/tip is shown because the whole `revokemsg` handler is skipped.

Next target: inspect `4d27780` and its callees to find the specific delete-original-message operation and the revoke-tip insertion path. The BetterWX 4.x-style goal is to skip only deletion while preserving/inserting the revoke tip.

Commands:

```bash
./wechat_antirevoke.sh status
./wechat_antirevoke.sh backup
./wechat_antirevoke.sh patch
./wechat_antirevoke.sh verify
./wechat_antirevoke.sh run
./wechat_antirevoke.sh restore
```

One-command test start:

```bash
./wechat_antirevoke.sh start
```

`start` runs `patch`, `verify`, then starts the extracted AppDir.

Default target:

```text
/tmp/wechat-antirevoke-work/squashfs-root/opt/wechat/wechat
```

Default backup:

```text
/tmp/wechat-antirevoke-work/squashfs-root/opt/wechat/wechat.orig
```

`restore` copies the full original backup back over the patched ELF. `revert` is still available for byte-level rollback of this patch only.

Do not patch `/opt/wechat-appimage/wechat-appimage.AppImage` directly. Test the extracted AppDir first.
