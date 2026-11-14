# sourcedata

Raw source files of this dataset as received from the repository (added 2026-11-14).

- `mostwiedzy/<record>/ieeg.zip`: the published archive of each mostwiedzy.pl ("Bridge of Data", Gdansk University of
  Technology) record MC_002 ... MC_0024 (17 records, license CC BY), byte for byte as downloaded on 6 Oct 2026.
- `mostwiedzy/<record>/ieeg.zip.receipt.json`: the download receipt (source URL, size, md5, sha256, S3 multipart ETag check).
- `mostwiedzy/MC_004_vjt9-vk46/ieeg.zip` is truncated at the source (see "Excluded source records" in the top-level README);
  it is kept as received. `mostwiedzy-redownload-20261007/MC_004_vjt9-vk46/` holds the second, independent download of
  7 Oct 2026 (plan, result and receipt); its `ieeg.zip` is byte-identical to the first one (same sha256, same git-annex key).
- `SHA256SUMS`: sha256 of every archive and receipt in this folder.

The BIDS part of this dataset was converted from the MEF3 files inside these archives.
