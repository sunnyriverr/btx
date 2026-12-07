# ModelNet CLI composition correction

The initial 31-case result included both CLI changes. Git skipped the optional #1179 patch because the saved composition folder inherited the surrounding workspace Git root.

On Mac ARM64 and Python 3.9.6, a new isolated Git root applied #1179 at 2a985532c134d3408deca6906ca5fdb4beef512c alongside #1256 and #1257 on release commit 1ad5770a6ad1002077295622e8663552e76e2d19. All 40 CLI tests passed, including the expanded export cases. The focused results and tested commits on the original PRs are unchanged. Tests used controlled helpers.

[Corrected combined run](pytest.log)
