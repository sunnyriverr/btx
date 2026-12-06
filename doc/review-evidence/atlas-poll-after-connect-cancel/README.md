# atlas: resume polling after a declined node replacement

Same three app-DOM cases from 1/3 to 3/3. Stock stayed at height 101 after a canceled or refused replacement. The candidate advanced to 102 in both cases. Polling remains paused during approval, and successful replacement, hidden, and disconnected controls pass.

Apply the same tested regression file to stock and candidate. In each Atlas directory run `node --test tests/connection-switch.test.mjs`. The composed release-branch Atlas trees passed all 341 JavaScript tests.

Controlled DOM and native-invoke replies. This run used no packaged installer, new native candidate build, real funds, or other OS. The previously captured native outage in #1148 is evidence for the stock symptom.

[Source](source.txt) · [Before](stock.txt) · [After](candidate.txt) · [Combined suite](composition.txt)
