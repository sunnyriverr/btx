# atlas: show when the local node is unavailable

Same three app-DOM cases from 2/3 to 3/3. The outage observation changed from green Live Local to the Node Unavailable warning, and the next successful read returned it to Live Local. Disconnected and browser demo label controls passed on both.

Apply the same tested regression file to stock and candidate. In each Atlas directory run `node --test tests/mempool-history.test.mjs`. The demo control can be run with `node /path/to/demo-control.mjs /path/to/gui/atlas` on stock and candidate. The composed release-branch Atlas trees passed all 341 JavaScript tests.

Controlled DOM and native-invoke replies. This run used no packaged installer, new native candidate build, real funds, or other OS. The previously captured native outage in #1148 is evidence for the stock symptom.

[Source](source.txt) · [Before](stock.txt) · [After](candidate.txt) · [Combined suite](composition.txt) · [Stock demo](demo-stock.txt) · [Candidate demo](demo-candidate.txt)
