# Privacy

A lost and found website collects photos of wallets, phones and ID cards. This page says what Prapti keeps, who can see it, and what is still missing.

## What happens to a photo

1. The server checks the file: is it a real photo, and is it under 5 MB?
2. It looks for faces and text. On ID cards it also looks for barcodes and QR codes.
3. It covers them with large squares and then a blur. A light blur alone can sometimes be undone.
4. It saves two files: the safe photo, which other people can see, and the original, which is locked.

If step 2 or 3 fails, the report stops and nothing is published.

Every face is hidden. Text is hidden on cards, wallets, phones and notebooks, and on every photo with a lot of text. The brand name on a bottle stays, because it helps the owner.

**It can make mistakes.** A face from the side, or very small text, can be missed. If you find an ID card, the campus desk is still the best place for it.

## Who can see what

| | Other students | The owner | The finder | Campus desk |
|---|---|---|---|---|
| Safe photo, description, place, time | when it matches their report | yes | yes | yes |
| Original photo | no | no | no | for 60 seconds, for a dispute |
| The finder's question | no | after they start a claim | yes | no |
| The secret answer | no | no | they wrote it | no |
| The handover code | no | yes | only from the owner, in person | no |
| Names and email addresses | no | no | no | no |

A browser can't read the tables at all, except your own profile. Everything goes through the server, which checks who is asking. The database rules are in [supabase/rls.sql](../supabase/rls.sql).

## Fair use

- A match is only a suggestion. A computer never decides who the owner is.
- The question must be about something that the photo does not show.
- After three wrong answers, a person at the campus desk decides.
- The accuracy numbers on the website come from a test that everybody can repeat. Its limits are written next to it.

## Still missing

- Reports and photos are not deleted automatically. Before real use, the college should choose a time limit, for example 90 days after the return.
- There is no button to delete your own account or report.
- Secret answers are saved as plain text in a table that only the server can read.
- There is no log of who opened an original photo.

These should be finished before students use Prapti with real ID cards.
