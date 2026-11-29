# macOS OpenSSL header selection fixture

Stock and candidate use the tagged libevent finder, the same dependency order, the same C++ probe, Apple Clang 17 and CMake 3.31.6 on macOS arm64 (SDK 26.2). The competing include prefix contains checksum-verified OpenSSL 4.1.0 headers. Both layouts select the installed OpenSSL 3.6.3 archives. The candidate is the Apple-only ModelNet-enabled test target include rule from the PR.

| Case | Headers selected | Result |
| --- | --- | --- |
| Stock, competing OpenSSL 4 present | 4.1.0 | Same const X509_NAME compilation error as reported |
| Candidate, competing OpenSSL 4 present | 3.6.3 | Compiled, linked and ran against static 3.6.3 |
| Candidate, matching provider | 3.6.3 | Compiled, linked and ran against static 3.6.3 |

[Stock compiler evidence](before.txt) | [Candidate compiler and runtime evidence](after.txt) | [Static linkage](static-linking.txt) | [Input identities](MANIFEST.json) | [Probe source](provider_probe.cpp)

This is a native reduced CMake fixture. It used the same include-order mechanism as the reported build. It did not build the full BTX test target, run the full suite or create an archive. Local absolute paths in the transcribed commands are shortened to <fixture>. Credit repch1c for the original observation and control. [Original report](https://github.com/btxchain/btx/pull/714#issuecomment-7243552035)
