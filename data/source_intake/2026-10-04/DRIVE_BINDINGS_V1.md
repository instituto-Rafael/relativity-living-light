# RLL Source Intake — Drive Bindings V1

**Drive custody folder:** `13B9hxoGZB5P552fF6DsOVl3vbrsYVmeW`  
**Drive manifest file:** `1_N7I1M2FFuShSls5NIlD-CGbypq5ckKv`  
**Invariant:** `SOURCE != ARTIFACT != EXECUTION != EVIDENCE != CLAIM`.

## Custody bindings

### SRC-RLL-20261004-001

- name: `Manifesto-publico-main (1).zip`
- drive_file_id: `1swqfTf88AYI5Q5xyylz8awwx3Zq5fqie`
- size_bytes: `48785143`
- parent_folder_readback: `VERIFIED`
- sha256_declared: `bf30da9182ae2472b2d18158a6f9e3bc1a179b5a63b422d9683941499a094fb5`
- independent_byte_hash_readback: `TOKEN_VAZIO_HASH_READBACK`
- state: `SOURCE_BOUND / NOT_EVIDENCE`

### SRC-RLL-20261004-002

- name: `Matriz_Simbiotica_Aurora_Boreal_Plantas_RAFCODE_SIGMA.zip`
- drive_file_id: `1fmma2jAR0N1ZqIJMvOilW5t7OAAtO4nn`
- size_bytes: `10065647`
- parent_folder_readback: `VERIFIED`
- sha256_declared: `174b5db1a6698eb2fa8096572a4e9039b3fb6bed89822fbb7d0bf641f3a4aa30`
- independent_byte_hash_readback: `TOKEN_VAZIO_HASH_READBACK`
- state: `SOURCE_BOUND / VISUAL_CONCEPT / NOT_EVIDENCE`

### SRC-RLL-20261004-003

- name: `RAFAELIA_RUIDOukkk_VETORES_AMOR_CRUZADO.zip`
- drive_file_id: `1Vd6qmHf-ejKmY5HnCMjUB0MrtN2KjwUc`
- size_bytes: `8706240`
- parent_folder_readback: `VERIFIED`
- sha256_verified_local_readback: `a2f9632a9b538d609c4b6745f27725627a626246a770dd8a6881107c28fa1e5f`
- inner_object: `vetores_amor_cruzado.csv`
- inner_size_bytes: `18821256`
- observed_rows_including_header: `7778`
- observed_data_rows: `7777`
- observed_columns: `128`
- semantic_schema: `TOKEN_VAZIO`
- state: `SOURCE_BOUND / NUMERIC_MATRIX / SEMANTICS_PENDING`

## Manifest readback

- name: `RAFAELIA_RLL_SOURCE_INTAKE_20261004.md`
- drive_file_id: `1_N7I1M2FFuShSls5NIlD-CGbypq5ckKv`
- size_bytes: `1705`
- parent_folder_readback: `VERIFIED`

The Drive identifiers, names, sizes and parent folder are metadata-readback facts. Only source 003 received an independent byte hash and shape readback in this reconciliation. Sources 001 and 002 retain declared hashes with explicit `TOKEN_VAZIO_HASH_READBACK`.

All scientific promotion remains blocked pending an explicit parser, semantic schema, RLL mapping, reproducible execution, evidence test and receipt.

## Main-side source details retained in reconciliation

The following original main-side lines are retained verbatim as provenance notes. They do not supersede release-side custody readbacks.

- Drive custody folder: `13B9hxoGZB5P552fF6DsOVl3vbrsYVmeW`
- - `Manifesto-publico-main (1).zip`
-   - drive_file_id: `1swqfTf88AYI5Q5xyylz8awwx3Zq5fqie`
-   - size_bytes: `48785143`
-   - sha256: `bf30da9182ae2472b2d18158a6f9e3bc1a179b5a63b422d9683941499a094fb5`
-   - state: `SOURCE_BOUND / NOT_EVIDENCE`
- - `Matriz_Simbiotica_Aurora_Boreal_Plantas_RAFCODE_SIGMA.zip`
-   - drive_file_id: `1fmma2jAR0N1ZqIJMvOilW5t7OAAtO4nn`
-   - size_bytes: `10065647`
-   - sha256: `174b5db1a6698eb2fa8096572a4e9039b3fb6bed89822fbb7d0bf641f3a4aa30`
-   - state: `SOURCE_BOUND / VISUAL_CONCEPT / NOT_EVIDENCE`
- - `RAFAELIA_RUIDOukkk_VETORES_AMOR_CRUZADO.zip`
-   - drive_file_id: `1Vd6qmHf-ejKmY5HnCMjUB0MrtN2KjwUc`
-   - size_bytes: `8706240`
-   - sha256: `a2f9632a9b538d609c4b6745f27725627a626246a770dd8a6881107c28fa1e5f`
-   - observed_shape: `7777 x 128`
-   - semantic_schema: `TOKEN_VAZIO`
-   - state: `SOURCE_BOUND / NUMERIC_MATRIX / SEMANTICS_PENDING`
- Drive manifest file: `1_N7I1M2FFuShSls5NIlD-CGbypq5ckKv`.
- Invariant: `SOURCE != EVIDENCE != CLAIM`; all scientific promotion remains blocked pending explicit RLL validation and reproducible receipts.
