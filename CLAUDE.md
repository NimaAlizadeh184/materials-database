# Materials Database

## Keeping phone and laptop in sync

The owner works from a phone (cloud chats) and a MacBook Pro (this folder), one at a time. GitHub is the shared copy.

- When a chat opens, and when the owner comes back to an open chat, `.claude/sync.sh` brings the folder up to date and prints the result. In one plain sentence, tell the owner what it said if anything needs attention: unsaved changes, a branch that could not be updated, or a recent chat branch that is not in `main`.
- If the MacBook has edits made outside Claude, save them without asking: look through them, commit them on a branch (never `main`), push it, and tell the owner in one sentence. The repo is public, so leave out anything private, such as passwords, keys, personal documents, or photos of people or the home, and ask about it instead.
- Never overwrite, stash or discard unsaved changes without asking.
- Make changes on a branch, never directly on `main`. After each finished change, commit it and push that branch without being asked, so the other device has it.
- `main` is live. Merge into it only when the owner asks, for example "merge it".

## Naming chats

If you can rename the chat, name it `Materials Database (phone): topic` in a cloud chat and `Materials Database (MacBook Pro): topic` on the MacBook. Keep the topic to a few words.
