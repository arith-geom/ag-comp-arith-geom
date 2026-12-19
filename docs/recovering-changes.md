# Recovering an accidental edit

**If you published private material**, contact a site maintainer immediately through a private channel. Give the page address, filename and approximate time. Avoid copying sensitive information into a public issue. Removing a link can leave the file accessible in the repository and its history.

## Find out what happened

1. Note the page address, entry name and time of your edit. Keep a separate copy of any unsaved text you want to retain.
2. Check the [deployment history](https://github.com/arith-geom/ag-comp-arith-geom/actions/workflows/pages.yml) for the matching change on `main`. A newer edit may already have replaced your run. If the deployment is pending, wait for it before deciding whether another save is needed.
3. If a check failed, open the failed step and read the first error. Follow the [troubleshooting guide](6-troubleshooting.md). Check the [live page](https://arith-geom.github.io/ag-comp-arith-geom/) as well, since some checks run after publishing.

## Correct a field or restore a missing item

1. Reopen the section in Pages CMS to load its latest contents. If someone else is editing the same section, coordinate with them before saving.
2. If you know the correct value, change only the affected field. To recover older wording, find the change in [GitHub's history for main](https://github.com/arith-geom/ag-comp-arith-geom/commits/main/). Open the change and look for the removed lines marked with a minus sign. If you cannot access the history, ask a maintainer to retrieve the text.
3. Copy the missing **content** into the current CMS form. Leave out the minus signs, field names and indentation shown by GitHub. For a deleted item, restore the original section, name or title and any [saved slug](README.md#rename-a-published-entry). For a paper, restore the complete author list with its member IDs.
4. Check that other entries and recent edits are still present. Save once. If the editor reports a conflict, keep your correction separately, reopen the latest version and reapply just that correction.
5. Check the new deployment, then open the original public address and test any affected links or downloads.

Several entries can share a single file. For example, restoring all of `_data/members.yml` to yesterday's version could erase a colleague's update from this morning.

## When to ask a maintainer

Ask for help if several items disappeared, a file was deleted, the CMS cannot open the section, or you cannot tell which version is correct. Include the affected page, the approximate save time and a link to the relevant change or failed run. Say which information should be restored and which later edits should remain.

The maintainer can compare the last good version with the current one, restore only the affected lines or file in a new change, and review the difference before publishing. For a replacement download, see [Uploading and replacing files](uploading-files.md).

[Editor guide](README.md) · [Repository backups for maintainers](developers/maintenance.md#back-up-and-recover-source-files)
