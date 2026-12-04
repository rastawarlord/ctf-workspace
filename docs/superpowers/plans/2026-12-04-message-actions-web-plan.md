# Message actions, web page: Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Let the web page (si.ackbase.com) select one or many messages and act on them: Acknowledge, Clear (to Archive), Archive, Pin, Share, Copy, Delete (to Trash), with Trash restore and delete-forever.

**Architecture:** The server already has the routes these actions need (acknowledge, pin, archive, archive restore and delete, trash list, restore, delete). The page gets selection state, a bottom action bar, and Messages / Archive / Trash tabs, all in the existing single `public/index.html`. Labels go in `public/words.js`. Share and Copy use one pure text-formatting function that is tested with node.

**Tech Stack:** Node.js (server, already running), vanilla JavaScript and HTML in `public/`, Python `unittest` for server tests (`sender/`), node for the page's pure functions.

**Spec:** `/Users/rasta/Documents/CTF/docs/superpowers/specs/2026-12-04-message-actions-design.md`

## Global Constraints

- Tap targets are at least 44 by 44 points.
- Labels come only from the shared table in `public/words.js`, in English and Simplified Chinese. No label is written in HTML.
- Delete goes to Trash for 30 days (`TRASH_DAYS = 30` in `server.js`). Delete forever asks first: "Delete N messages forever? This cannot be undone."
- Clear is only for acknowledged messages. Unacknowledged ones are skipped with "N not acknowledged yet, not cleared."
- Share and Copy use the same text format (one message after another, a blank line between).
- The web page is served from `si-notify-server`. The native app is out of scope here.

## Review Focus

- Long-press on iPhone Safari opens the text callout and selects text unless it is suppressed. Expected: long-press selects the row and nothing else.
- Select all with a list longer than the visible rows selects every message, not just the rendered ones. Expected: the count shown is the full number.
- Share on a browser without `navigator.share`, or with an empty selection. Expected: falls back to Copy, or does nothing with a clear note.
- A message list that refreshes while messages are selected. Expected: selection keeps messages that are still listed and drops ones that are gone, without an error.
- A selection that mixes acknowledged and unacknowledged messages, sent to Clear. Expected: only the acknowledged ones move, and the note says how many were skipped.

Each line above gets its test in the task that owns it: Tasks 3, 4, 5 and 6 below.

---

### Task 1: Confirm the server routes and cover them with tests

**Files:**
- Test: `sender/test_organise.py` (add cases to `ArchiveTest` and `PinTest`)

**Interfaces:**
- Consumes: existing routes `POST /api/messages/ack` (`ids`), `POST /api/messages/pin` (`ids`, `pinned`), `POST /api/messages/archive` (`ids`), `POST /api/archive/restore` (`ids`), `POST /api/archive/delete` (`ids`), `POST /api/trash/restore` (`ids`), `POST /api/trash/delete` (`ids`), all requiring `pairCode`.
- Produces: no new routes. Each route acts only on the `ids` it is sent.

- [ ] **Step 1: Write the failing test for acknowledge by id**

Add to `PinTest` in `sender/test_organise.py`. Use the existing `self.ok(...)` helper and the existing `self.inbox()` helper:

```python
def test_ack_only_marks_the_named_messages(self):
    # Two messages in; acknowledge one by id; the other stays unacknowledged.
    ...
    self.assertEqual(reply["unacked"], 1)
```

Use the same message-posting helper that `test_pin_and_unpin` uses to create the messages.

- [ ] **Step 2: Run it to see whether the route behaves**

Run: `cd ~/Documents/si-notify-server && python3 -m unittest sender.test_organise.PinTest -v` (or `npm test` for the whole suite)
Expected: PASS if the route already behaves as above. If it FAILS, fix `handleMessagesAck` in `server.js` so that it marks only the named ids, then rerun.

- [ ] **Step 3: Add the archive and trash cases**

Add one case to `ArchiveTest` that archives two of three messages by id and checks that the third is still in the inbox, and one case that restores only the named trashed messages. Use the existing helpers.

- [ ] **Step 4: Run the full server suite**

Run: `cd ~/Documents/si-notify-server && npm test`
Expected: all tests pass (the count rises by the number of cases added).

- [ ] **Step 5: Commit**

```bash
git add sender/test_organise.py
git commit -m "Test that acknowledge, archive and trash act only on the ids sent"
```

Note: commit only after the other session confirms it is not editing `si-notify-server` (see the coordination note in the spec). If it is, hand the commit to that session.

---

### Task 2: Add the shared labels to words.js

**Files:**
- Modify: `public/words.js` (add keys to the English and Chinese tables)
- Test: `sender/test_language.py` (add one case that loads `words.js` in node and checks both languages have the same keys)

**Interfaces:**
- Consumes: the existing `t(key, ...args)` function in `public/words.js`.
- Produces: these keys, each with an English and a Chinese string: `selectMode`, `selectAll`, `cancel`, `selectedCount` (takes n), `archive`, `clear`, `acknowledge`, `pin`, `unpin`, `share`, `copy`, `delete`, `restore`, `deleteForever`, `confirmDeleteForever` (takes n), `movedToTrash` (takes n), `undo`, `copied` (takes n), `notAcked` (takes n), `tabMessages`, `tabArchive`, `tabTrash`, `daysLeft` (takes n), `emptyArchive`, `emptyTrash`.

- [ ] **Step 1: Write the failing test**

A case in `sender/test_language.py` that runs `node -e` on `public/words.js` and asserts that the English and Chinese key sets are equal and that every key in the list above exists.

- [ ] **Step 2: Run it to see it fail**

Run: `cd ~/Documents/si-notify-server && python3 -m unittest sender.test_language -v`
Expected: FAIL, the keys are missing.

- [ ] **Step 3: Add the keys**

Add each key to both tables in `public/words.js`, using the labels from the spec. The Chinese strings are written to match the existing Chinese table's style.

- [ ] **Step 4: Run the test to see it pass**

Run: `cd ~/Documents/si-notify-server && python3 -m unittest sender.test_language -v`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add public/words.js sender/test_language.py
git commit -m "Add the message action labels in English and Chinese"
```

---

### Task 3: Share and Copy text format (pure function)

**Files:**
- Create: `public/messageText.js` (one exported function, `formatMessages(list)`, that works in the browser and in node)
- Test: `sender/test_message_text.py` (runs node on the file, checks the output)

**Interfaces:**
- Produces: `formatMessages(messages: Array<{title: string, body: string, createdAt: string}>) -> string`. Each message is `title`, newline, `body`, newline, the time from `createdAt`; messages are separated by a blank line. Empty input returns the empty string.
- Consumes: nothing else.

Review Focus items covered here: Share on empty selection returns the empty string, and the page does nothing with it (test: empty input gives `""`).

- [ ] **Step 1: Write the failing tests**

Cases: two messages give two blocks separated by a blank line; empty list gives `""`; a message with no body gives only its title and time.

- [ ] **Step 2: Run to see them fail**

Run: `python3 -m unittest sender.test_message_text -v`
Expected: FAIL, the file does not exist.

- [ ] **Step 3: Implement `formatMessages` in `public/messageText.js`**

Export it as a function and as a CommonJS `module.exports` so node can load it.

- [ ] **Step 4: Run to see them pass**

Run: `python3 -m unittest sender.test_message_text -v`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add public/messageText.js sender/test_message_text.py
git commit -m "Add the text format used by Share and Copy"
```

---

### Task 4: Selection on the Messages list

**Files:**
- Modify: `public/index.html` (the `renderMessages` function and the list markup)
- Test: manual check with the `playwright-runner` skill on a 393x852 viewport (see Verification below)

**Interfaces:**
- Consumes: `t(...)` labels from Task 2; `messages` returned by `GET /api/messages` (each has `id`, `title`, `body`, `createdAt`, `acked`, `pinned`).
- Produces: a `selection` Set of message ids, `enterSelect(id)`, `toggleSelect(id)`, `selectAll()`, `clearSelection()`, and a `renderMessages(list)` that draws a checkbox on every row.

Review Focus items covered here: long-press does not open the text callout (CSS `-webkit-touch-callout: none; user-select: none;` on rows); Select all counts the full list; a refresh drops selected ids that are gone.

- [ ] **Step 1: Write the failing check**

Write the check as a Playwright script in the `playwright-runner` format: open the page at 393x852, long-press the first row for 600 ms, and assert that the row is selected, the top bar shows "1 selected", and no text is selected.

- [ ] **Step 2: Run it to see it fail**

Expected: FAIL, there is no selection yet.

- [ ] **Step 3: Implement the selection state and checkboxes**

Add the checkbox, the long-press timer (about 500 ms), tap-to-toggle while in select mode, the top bar with "N selected", "Select all", and "Cancel". On each refresh, remove selected ids that are no longer in the list.

- [ ] **Step 4: Run the check to see it pass**

Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add public/index.html
git commit -m "Select messages by tap, checkbox, Select all and long-press"
```

---

### Task 5: Action bar and the actions

**Files:**
- Modify: `public/index.html` (action bar markup and handlers)
- Test: manual Playwright check (see Verification below)

**Interfaces:**
- Consumes: the `selection` Set and helpers from Task 4; routes `POST /api/messages/ack` (`ids`), `POST /api/messages/pin` (`ids`, `pinned`), `POST /api/messages/archive` (`ids`), and `POST /api/messages/clear` (`ids`), which moves the named messages to Trash; the `formatMessages` function from Task 3.
- Produces: `actOn(action, ids)`, which calls the route for that action and then refreshes the list.

Review Focus items covered here: Share on a browser without `navigator.share` falls back to Copy; Clear skips unacknowledged messages and shows the note; Delete shows "Moved N to Trash" with Undo for a few seconds.

- [ ] **Step 1: Write the failing checks**

One Playwright case per action: select two messages, tap Acknowledge, check the unacknowledged count drops; tap Clear with one unacknowledged message in the selection and check the note "1 not acknowledged yet, not cleared."

- [ ] **Step 2: Run them to see them fail**

Expected: FAIL, no action bar yet.

- [ ] **Step 3: Implement the action bar**

Buttons: Acknowledge, Clear (calls `POST /api/messages/archive` with only the acknowledged ids), Pin/Unpin (`POST /api/messages/pin`), Share (calls `navigator.share` with `formatMessages(...)` when available, otherwise Copy), Copy (writes `formatMessages(...)` to the clipboard), Delete (`POST /api/messages/clear` with `ids`, which moves messages to Trash, and shows the Undo toast).

- [ ] **Step 4: Run the checks to see them pass**

Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add public/index.html
git commit -m "Add the action bar: acknowledge, clear, pin, share, copy, delete"
```

---

### Task 6: Archive and Trash tabs

**Files:**
- Modify: `public/index.html` (three tabs and their lists)
- Test: manual Playwright check (see Verification below)

**Interfaces:**
- Consumes: `GET /api/archive` (returns `messages`), `POST /api/archive/restore` and `POST /api/archive/delete` (`ids`), `GET /api/trash` (returns `messages` and `keepDays`), `POST /api/trash/restore` and `POST /api/trash/delete` (`ids`).
- Produces: `showTab(name)` with names `messages`, `archive`, `trash`; `confirmDeleteForever(ids)` that asks before `POST /api/trash/delete`.

Review Focus items covered here: switching tabs clears the selection; delete forever cannot run without the confirmation.

- [ ] **Step 1: Write the failing checks**

Playwright cases: tap the Archive tab and see the cleared messages; tap Trash, select one, tap Delete forever, and check that the confirmation text appears and that nothing is deleted until confirmed.

- [ ] **Step 2: Run them to see them fail**

Expected: FAIL.

- [ ] **Step 3: Implement the tabs**

Three tabs at the top. Archive shows Restore and Delete (which moves to Trash). Trash shows Restore and Delete forever, with "N days left" on each row from `keepDays`. Empty lists show `emptyArchive` or `emptyTrash`.

- [ ] **Step 4: Run the checks to see them pass**

Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add public/index.html
git commit -m "Add Archive and Trash tabs with restore and delete forever"
```

---

## Verification (all tasks)

- [ ] Run `npm test` in `si-notify-server`. Expected: all server and sender tests pass.
- [ ] Open the page at 393x852 with the `playwright-runner` skill, and walk through each action on a real message the server holds. Expected: each action changes the list as the spec says, and Trash keeps items for 30 days.
- [ ] Check the page on the iPhone, from the Home Screen icon, once the other session confirms the server is running the new code.

## Open items

- Native app: not in this plan. It follows the same spec, in the `SI Notify` repo, after the other session agrees on the split.
- Automatic clear on acknowledge: a later version (feature request in the spec).
