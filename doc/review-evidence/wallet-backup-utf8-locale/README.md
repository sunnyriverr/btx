# wallet: preserve UTF-8 names in the backup utility

Release source `328acef6e3d9cfd8607e89fe70be5206a9720ee4`. Candidate `dee169a1694bc586ff235e6ba35fe94039afaf01`.

macOS ARM64, CPython 3.9.6, current wrapper and retained native wallet binaries at `6cec2975`. With an ASCII locale, stock exited 1 before writing a manifest. The same candidate backed up the Unicode-named disposable wallet and restored its original public descriptors. ASCII-name and UTF-8-locale controls also restored, and the loaded-wallet set was preserved. Maintained tests went from 8/9 to 9/9, including the ASCII stdin byte control.

Run `python3 test/util/wallet_secure_backup_test.py` in the source tree. The native test used the same [driver](native-wallet.py) with verified binaries and each wrapper revision, as `python3 native-wallet.py VERIFIED-INPUT WRAPPER`. The logs identify the exact inputs. The native driver uses only fresh regtest wallets with no funds.

Native encrypted export, Linux or Windows execution, funds and installed release packages were outside this check.

- [stock.log](stock.log)
- [candidate.log](candidate.log)
- [stock-unit.log](stock-unit.log)
- [candidate-unit.log](candidate-unit.log)
- [native-wallet.py](native-wallet.py)
