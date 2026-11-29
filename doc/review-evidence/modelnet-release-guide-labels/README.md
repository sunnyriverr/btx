# ModelNet guide release-label verification

At `d442b682`, the ModelNet index, first-run guide, agent recipes and RPC reference contained current-tree declarations from the 0.35 candidate. This patch centralizes the release status in the ModelNet index. The other three guides link there for the build version, downloads and evidence scope.

- The pinned CMake constants build **0.34.17** with RC 0. The annotated **v0.34.17** tag points to `d442b682` and GitHub marks its release as a prerelease. GitHub lists **v0.34.16** as the latest stable release. [Numair’s release identification](https://github.com/btxchain/btx/pull/714#issuecomment-7239853086) · [Prerelease](https://github.com/btxchain/btx/releases/tag/v0.34.17) · [Stable](https://github.com/btxchain/btx/releases/tag/v0.34.16)
- Verified six release-related relative links, including the new index anchor, plus both links from Download-and-Go to the release pages.
- The patch applied to the pinned base and produced the expected bytes. All 56 fenced blocks, 380 table rows and inline commands were preserved. Existing `NOT_RUN`, GUI-build and qualification limits were retained.

The result is a static documentation check. No binaries were built or run and no archive was downloaded or installed. [Hashes, release targets and link checks](result.json)
