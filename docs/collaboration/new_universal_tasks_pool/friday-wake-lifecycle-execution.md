# FRIDAY voice wake lifecycle execution

[Review-branch implementation and tests](https://github.com/surendra2304/FRIDAY-Universe/commit/9f6bdf9372993b0c90b06bc69179c5a9b4f29e23). Related to UTP-202 wake disarm and UTP-023 voice reliability; this is not full voice acceptance.

The actual UI component ran under a local React effect and browser recognizer fixture. Before the patch, three cases failed: interim and final recognizer results could open the voice path twice; callbacks after denied permission could report denial twice and still open voice; and callbacks queued before unmount could open voice after cleanup. After the patch all three passed, including the control that normal no-speech still restarts. The four existing wake phrase/preference test entries also passed. No microphone, actual browser recognition, LiveKit session, or deployment was used.
