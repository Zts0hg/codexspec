# First questions and confirmation summaries

[Scenarios](../../../internal/references/expression-cases.md) · [Reader checks](../../../internal/references/expression-checks.md)

These English examples reconstruct recurring ambiguities in de-identified situations. Earlier wording illustrates the failure mode. Revised wording applies the new standard in the same situation. The judgments below use only the first visible request or summary. This is a worked comparison by the author, without a blinded trial or a measured change in follow-up frequency.

## Q01 — Two posts

**Earlier** · Save the image to the library or add it to the shared media list?

**Revised** · The image will go into the library either way. Should the second post automatically use the portrait image you just made for the first one? I recommend choosing separately because the second channel often needs a landscape image. Reusing it would save a step.

**Check** · The earlier choice makes saving sound optional. “Either way” fixes that ambiguity. A yes now means that the other post gets the picture without another selection.

## Q02 — Updating a project

**Earlier** · Should the upgrade protocol reject older clients?

**Revised** · We promised people they could update a project without first updating the desktop app. The installed app writes the downloaded files. Older versions can add files but cannot read the list of files to remove. In our test the app said the update succeeded, yet the retired command still worked.

May we require affected users to update the desktop app first? I recommend that extra step so the command is actually removed. Keeping the promise would mean postponing removal under this proposal.

**Check** · “Older clients” leaves the reader to identify the program and the reason for rejection. The new wording ties the observed failure to the installed app and names the price of both decisions.

## Q03 — Keeping five commits

**Earlier** · Should the cleanup tool keep the branch or check for an equivalent merge?

**Revised** · The main branch contains all five changes as one commit. Only the feature branch still points to the five original commits. After safety checks and approval, you can free the working directory's space under either policy.

If a user understands they may lose that history and explicitly asks to delete the branch, should the tool still refuse? I recommend refusing to preserve the original history. The alternative allows deletion after that warning and approval. This decides the policy only.

**Check** · The original conflates a check with a result. The revised version tests the precise situation where the policies diverge and keeps working space, history and permission distinct.

## Q04 — Signing in

**Earlier** · Should sign-in use presets, discover models online or require entering custom addresses elsewhere?

**Revised** · If someone's provider is missing from the sign-in list, should they be able to type its address on the sign-in screen? I recommend allowing this so they can stay on that screen. Otherwise they must leave it to enter the address first.

**Check** · The original treats model discovery as an alternative to address entry. The revised question compares staying on the sign-in screen with leaving it to enter the address. Either answer leaves model discovery open.

## Q05 — An example in a request

**Earlier** · Should the code review extension run interactively or in the background?

**Revised** · I'll document the extension interface you chose and label code review as an example of how someone could use it.

**Check** · The first question invents an implementation commitment. The revised response carries forward the interface choice without asking for another decision.

## Q06 — Permission to export

**Earlier** · Ready to proceed?

**Revised** · The “May Summary” report includes internal notes. I recommend checking those notes before sharing them. Do you authorize sending “May Summary”, including the notes, to Cedar Studio?

**Check** · “Proceed” conceals the action, content and recipient. The revised request names “May Summary” and Cedar Studio and explicitly asks for permission to send the internal notes with the report. The selections alone do not authorize sending.

## S01 — Creating a feature

**Earlier** · CON-017. Feature creation must protect existing requirements.

**Revised** · Proposed rule CON-017. If the destination directory already exists when creating a feature, stop and leave its contents intact. When continuing an existing feature, you can still edit its requirements document. Is that the rule you want?

**Check** · The earlier summary could be read as a ban on edits. The creation condition and permitted edit now appear together.

## S02 — Retrying a commit

**Earlier** · Confirm automatic retries and failure notifications.

**Revised** · Agreed. If committing automatically captured notes fails for a recoverable reason, retry once. Other commits keep their current behavior.

Still open. Should the tool notify you if that retry fails? I recommend a notification so you know the notes remain uncommitted. We have not established whether desktop notifications are enabled.

**Check** · The revised summary limits the retry to one type of commit and one attempt. Only the notification policy awaits a decision. The desktop setting remains an unknown fact.
