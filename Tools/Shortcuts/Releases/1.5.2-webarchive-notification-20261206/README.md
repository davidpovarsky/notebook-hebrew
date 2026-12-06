# Notebook Notes Sync with a notification trigger

Install this version of **Notebook Notes Sync** on iOS or iPadOS 27. Replace the existing shortcut with the same name. In Shortcuts, confirm that the Notebook notification automation is enabled for the imported shortcut. Apple controls permission and automation enablement on each device.

The trigger selects notifications from Notebook. The shortcut checks the English and Hebrew sync titles before it receives or removes any notification. It passes Notification → Associated Content to the app's **iTorah Bridge** Receive request action. The shortcut removes the consumed notification through the bridge and uses the request's JSON with the existing sync session, lease and checkpoint. The WebArchive conversion, commit and continuation remain in the existing flow. Running the shortcut manually and invoking it with an explicit resume input are also supported.

This release is compatible with Notebook 1.5.2 build 2026120401 and later. The paired Notebook Notes Resume shortcut is unchanged.
