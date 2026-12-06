# swapnet: bound hello reminders until peer traffic arrives

Base `6cec29758fc9388515a1fa90d6c9cd4992d5aae9`. Candidate `147f4d613804d5500af7ab4a049411042b0e2614`.

macOS ARM64 with the release transport component and a deterministic C++ scheduling fixture. Stock missed the reminder. The candidate passed timing, finite retry, progress, duplicate rejection and live disconnect cleanup. Separately, a combined native build with provider reply pacing admitted the ordinary regtest peers and delivered both signed provider adverts with matching CLI and RPC results. All five daemons shut down cleanly.

In the checkout apply the new maintained test to stock and use the linked component fixture runner, which compiles just production transport.cpp and that fixture. On the candidate the same fixture checks ordinary scheduling with a controlled clock. The combined native receipt identifies the separately built revision.

Guaranteed mutual admission, native lost-reply fault injection, full C++ test binary and other platforms.

- [before.log](before.log)
- [after.log](after.log)
- [cpp-fixture-runner.py](cpp-fixture-runner.py)
- [native-combined.json](native-combined.json)
- [native-combined-build.json](native-combined-build.json)
