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

## Working with the owner

- Before anything that could cost money (paid services, trials, paid API keys, hosting, usage charges), say what it is and how much, and wait for an OK. If you can't tell whether it costs money, say so.
- Cloud chats start from `main`, which may not have the newest work. Before changing anything, run `git fetch` and look for recent branches that are ahead of `main`. If there is one, tell the owner in one plain sentence and ask whether to continue from it.
- When you report what you did or found, end with a "Quick summary": short bullets in plain words for Done, Not done yet, Important, and You need to do. Leave out empty ones. Put any questions for the owner after it, as the very last thing, numbered if there is more than one. Skip the summary for one-line answers.
