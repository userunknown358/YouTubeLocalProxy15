# PLS_READ

Read this first.

## Rules
1. **Always update `HANDOFF.md` whenever you update the source.** Any change to anything under `app/`,
   `tools/`, the build files or the scripts must be reflected in `HANDOFF.md` in the same delivery: what
   changed, why, what is untested/unverified, what is still open, and any new build or environment notes.
   Keep it a full handoff, not a diff: someone starting cold must be able to continue from it.
2. Also add an entry to `CHANGELOG.md` for every change.
3. Update the zip you deliver, including `HANDOFF.md`, `CHANGELOG.md` and this file.
4. Say plainly what was not run or verified on a device. Do not claim something works unless it was tested.
5. Hand-written protobuf classes in `app/src/main/java/com/viitube/proxy/proto/` are never regenerated
   wholesale (see `HANDOFF.md`).
