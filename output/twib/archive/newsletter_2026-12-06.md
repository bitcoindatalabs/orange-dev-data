# 📰 This Week in Bitcoin (2026-11-30 to 2026-12-06)

## 📌 The TL;DR
- Focused heavily on engineering robustness across the codebase, including thread-safety improvements via `GUARDED_BY` annotations, expanded fuzz-target safeguards, dead code removal, and comprehensive test suite additions for edge cases like transaction validation and Miniscript bounds.
- Engaged in critical high-level protocol discussions regarding long-term post-quantum cryptography roadmaps—specifically focusing on post-quantum signature prioritization, stack handling, stealth addresses (NAEST), and mitigation strategies for early P2PK coin lifecycles.

## 🚢 Core Code (Merged This Week)
The most critical pull requests merged into Bitcoin Core, ordered by community review activity.

#### [#36759: torcontrol: Improve connection logging](https://github.com/bitcoin/bitcoin/pull/36759)
**Author:** [@ViniciusCestarii](https://github.com/ViniciusCestarii) | **[Network & Privacy]** *(Activity: 30 review events)*
> This PR enhances the logging for Tor control connections, making it easier to diagnose and understand connection issues. This improves the reliability and debuggability of Bitcoin Core's Tor integration.

**Technical Details:** The changes introduce more granular and informative log messages within the `torcontrol` module. Specifically, it adds details about connection attempts, successes, and failures, including error codes and connection states. This allows developers and node operators to better trace the lifecycle of Tor control connections and pinpoint root causes for connectivity problems without needing deeper debugging tools.

#### [#36740: test: SRD tie-break test](https://github.com/bitcoin/bitcoin/pull/36740)
**Author:** [@Zeegaths](https://github.com/Zeegaths) | **[Maintenance & Tech Debt]** *(Activity: 23 review events)*
> This PR adds a new test case for the SRD (Self-Referential Dependency) tie-breaking logic in the mempool. This ensures the correct behavior of transaction ordering under specific dependency scenarios, improving the robustness of the mempool.

**Technical Details:** The PR introduces a unit test specifically designed to validate the tie-breaking rules for transactions exhibiting self-referential dependencies within the mempool's package evaluation. It constructs a scenario where multiple transactions could potentially satisfy the SRD condition, then asserts that the mempool's internal logic correctly resolves the tie based on predefined criteria, likely fee-rate or transaction ID, ensuring deterministic package selection.

#### [#36696: CTransaction: Add constructor taking inputs and outputs](https://github.com/bitcoin/bitcoin/pull/36696)
**Author:** [@purpleKarrot](https://github.com/purpleKarrot) | **[Maintenance & Tech Debt]** *(Activity: 21 review events)*
> This PR adds a convenient constructor to the `CTransaction` class that accepts inputs and outputs directly. It simplifies transaction instantiation across the codebase.

**Technical Details:** The patch introduces an overloaded constructor for `CTransaction` taking `std::vector<CTxIn>` and `std::vector<CTxOut>` parameters (along with optional nVersion and nLockTime arguments). This eliminates the verbose boilerplate of constructing an empty mutable transaction (`CMutableTransaction`), populating its fields, and converting it via `CTransaction(tx)` everywhere raw immutable transactions need to be instantiated in tests and utilities. The implementation preserves POD characteristics and avoids any consensus or memory layout modifications.

#### [#36758: rpc: handle malformed jsonrpc 2.0 requests correctly](https://github.com/bitcoin/bitcoin/pull/36758)
**Author:** [@pinheadmz](https://github.com/pinheadmz) | **[Wallet & User Tools]** *(Activity: 18 review events)*
> This update improves JSON-RPC 2.0 error handling by strictly validating and properly responding to malformed requests. It ensures compliance with RPC specification standards.

**Technical Details:** The RPC server parsing logic is refactored to catch and handle malformed JSON-RPC 2.0 payloads in strict accordance with the protocol specification. Instead of returning generic or unformatted error structures, the server now maps structural syntax violations and invalid object types to precise JSON-RPC error codes (e.g., Parse Error -32700, Invalid Request -32600). This hardens the RPC interface against ill-formed inputs and improves client-side interoperability.

#### [#36940: mining: handle negative and NaN wait timeouts](https://github.com/bitcoin/bitcoin/pull/36940)
**Author:** [@enochaz](https://github.com/enochaz) | **[Security & Consensus]** *(Activity: 13 review events)*
> This PR improves the mining subsystem's robustness by properly handling invalid negative and NaN wait timeouts. This prevents potential edge-case failures or unexpected behaviors during block template assembly.

**Technical Details:** The changes add defensive checks around timeout values passed to mining wait routines. By explicitly catching negative numbers and Not-a-Number (NaN) inputs, the code avoids undefined behavior or infinite blocking loops. This hardens the block template generation pipeline against malformed internal inputs and configuration errors.

#### [#36876: GUARDED_BY annotations for nTx, m_chain_tx_count](https://github.com/bitcoin/bitcoin/pull/36876)
**Author:** [@Crypt-iQ](https://github.com/Crypt-iQ) | **[Maintenance & Tech Debt]** *(Activity: 13 review events)*
> This PR adds Thread Safety Analysis GUARDED_BY annotations to transaction counter fields. It helps static analysis tools catch concurrency bugs and data races.

**Technical Details:** Clang Thread Safety Analysis annotations (`GUARDED_BY`) are applied to the `nTx` and `m_chain_tx_count` state variables within the validation and mempool subsystems. These annotations explicitly document which mutexes must be held prior to accessing or modifying the protected fields. This enables compile-time verification of thread synchronization rules, significantly reducing the risk of multi-threaded data races.

#### [#36831: test: split `test_IsStandard` into independent test cases](https://github.com/bitcoin/bitcoin/pull/36831)
**Author:** [@yuvicc](https://github.com/yuvicc) | **[Maintenance & Tech Debt]** *(Activity: 12 review events)*
> This PR refactors `test_IsStandard` by breaking a monolithic test function into independent, self-contained test cases. This improves test isolation and readability.

**Technical Details:** The monolithic `test_IsStandard` function previously evaluated multiple policy rules sequentially within a single scope. By splitting it, each standardness check (such as OP_RETURN limits, script types, and dust thresholds) now runs as its own distinct test case using the modern Boost test framework. This prevents cascading test failures and provides clearer diagnostics when a specific policy rule changes or breaks.

#### [#36853: test: Add test for CompactSize larger than MAX_SIZE value](https://github.com/bitcoin/bitcoin/pull/36853)
**Author:** [@maflcko](https://github.com/maflcko) | **[Maintenance & Tech Debt]** *(Activity: 11 review events)*
> This PR adds a unit test to verify the handling of CompactSize integers that exceed the maximum allowed size. It ensures robust error handling and prevents potential edge-case parsing vulnerabilities.

**Technical Details:** The test exercises the deserialization path for `CompactSize` integers when values surpass `MAX_SIZE`. By explicitly feeding out-of-bounds integer encodings into the stream parser, it validates that the decoding logic correctly throws an exception rather than failing silently or causing undefined behavior. This improves test coverage for basic serialization primitives used throughout Bitcoin Core.

#### [#36988: guix: replace search-our-patches with local-file](https://github.com/bitcoin/bitcoin/pull/36988)
**Author:** [@Sjors](https://github.com/Sjors) | **[Maintenance & Tech Debt]** *(Activity: 11 review events)*
> This PR updates the Guix packaging configuration to replace the deprecated `search-our-patches` mechanism with `local-file`. It modernizes the build system definitions for upcoming releases.

**Technical Details:** Guix definitions are updated to utilize standard `local-file` expressions instead of custom patch-searching functions. This aligns the repository with modern Guix idioms and avoids deprecation warnings during the build environment setup. The underlying patch application logic remains functionally identical for reproducible builds.

#### [#36838: guix: backport oscrypto PBKDF2 timing fix](https://github.com/bitcoin/bitcoin/pull/36838)
**Author:** [@Sjors](https://github.com/Sjors) | **[Security & Consensus]** *(Activity: 10 review events)*
> This pull request backports an oscrypto PBKDF2 timing attack fix into the Guix build system dependencies. It secures cryptographic operations used during the deterministic build process.

**Technical Details:** The Guix build recipe is patched to incorporate upstream timing attack remediations for the PBKDF2 key derivation implementation in oscrypto. This ensures that secret-dependent execution paths are properly mitigated against side-channel analysis during reproducible builds. The update maintains strict build determinism while improving the security posture of release engineering toolchains.

#### [#36855: rpc: Deprecate watchonly wallet no-op named options](https://github.com/bitcoin/bitcoin/pull/36855)
**Author:** [@maflcko](https://github.com/maflcko) | **[Wallet & User Tools]** *(Activity: 10 review events)*
> This PR deprecates no-op named options for watch-only wallets in the RPC interface. It helps clean up the API surface by removing obsolete parameters.

**Technical Details:** RPC methods interacting with watch-only wallets are updated to emit deprecation warnings when specific legacy, non-functional named options are passed. The parameter parsing logic continues to accept these inputs temporarily for backwards compatibility while signaling users to update their integrations. Ultimately, this paves the way for clean removal in a future release.

#### [#37047: fuzz: unpoison argc/argv in LLVMFuzzerInitialize under MSan](https://github.com/bitcoin/bitcoin/pull/37047)
**Author:** [@fanquake](https://github.com/fanquake) | **[Maintenance & Tech Debt]** *(Activity: 10 review events)*
> This PR fixes a memory sanitizer (MSan) compatibility issue in the fuzzing harness initialization code. It ensures fuzzing infrastructure compiles and runs cleanly under MSan.

**Technical Details:** Under MemorySanitizer (MSan), passing uninitialized `argc` and `argv` parameters to certain initialization routines triggers false-positive diagnostic reports. This PR uses appropriate MSan unpoisoning annotations (`__msan_unpoison`) on `argc` and `argv` within `LLVMFuzzerInitialize`. This allows the fuzzing harness to execute safely without triggering sanitizer assertions during environment startup.

#### [#36832: test: speed up wallet unit test](https://github.com/bitcoin/bitcoin/pull/36832)
**Author:** [@ViniciusCestarii](https://github.com/ViniciusCestarii) | **[Maintenance & Tech Debt]** *(Activity: 9 review events)*
> This PR optimizes the execution time of wallet unit tests to improve developer feedback loops. It reduces CI pipeline latency by streamlining redundant test operations.

**Technical Details:** The optimization avoids unnecessary disk I/O, redundant database flushing, or heavy key generation steps inside specific wallet test cases. By mocking or bypassing heavy cryptographic and storage initialization sequences where they are not strictly required, the wall-clock time for executing the test binary is significantly decreased. This directly improves developer workflow efficiency without altering production wallet behavior.

#### [#36931: test: cover negative output after positive in CheckTransaction](https://github.com/bitcoin/bitcoin/pull/36931)
**Author:** [@ViniciusCestarii](https://github.com/ViniciusCestarii) | **[Maintenance & Tech Debt]** *(Activity: 9 review events)*
> This PR adds test coverage for transaction validity checks involving negative outputs placed after positive outputs. It ensures strict adherence to transaction validation rules.

**Technical Details:** The test case explicitly feeds a malformed transaction containing a positive output followed by a negative output into `CheckTransaction`. It verifies that the validation engine correctly rejects the transaction under all ordering scenarios. This prevents potential edge-case oversights where validation logic might assume malicious ordering properties.

#### [#36734: net: Do not add transaction reported as TX_CONSENSUS to the extrapool](https://github.com/bitcoin/bitcoin/pull/36734)
**Author:** [@polespinasa](https://github.com/polespinasa) | **[Security & Consensus]** *(Activity: 8 review events)*
> This PR prevents transactions reported as consensus-invalid (`TX_CONSENSUS`) from being added to the orphan or extra transaction pools. It optimizes resource usage and hardens the node against spam.

**Technical Details:** When a peer relays a transaction that fails strict consensus validation (`TX_CONSENSUS`), the node previously ran the risk of processing it through auxiliary tracking structures like the extrapool under certain conditions. This patch adds an explicit guard condition to drop consensus-invalid transactions immediately upon receipt, short-circuiting any further handling. This protects the node from memory exhaustion attacks via invalid transaction spam.

#### [#36800: net: parse NAT-PMP result code as 16-bit BE in PCP fallback](https://github.com/bitcoin/bitcoin/pull/36800)
**Author:** [@rahadbhuiya](https://github.com/rahadbhuiya) | **[Network & Privacy]** *(Activity: 8 review events)*
> This patch fixes parsing for NAT-PMP result codes by correctly reading them as 16-bit big-endian integers during the Port Control Protocol (PCP) fallback. It ensures proper interpretation of network responses from routers.

**Technical Details:** When falling back to PCP, the NAT-PMP mapping logic previously misread or improperly cast the result code bytes from the router's response payload. This commit updates the deserialization to explicitly parse the result code as a 16-bit big-endian value to align with the relevant networking specifications. Avoiding endianness mismatches prevents misinterpretation of error codes returned by gateway devices during port mapping requests. This enhances the reliability of automatic inbound port configuration behind compatible routers.

#### [#37098: chainparams: Replace achownodes.xyz with achownodes.org](https://github.com/bitcoin/bitcoin/pull/37098)
**Author:** [@achow101](https://github.com/achow101) | **[Network & Privacy]** *(Activity: 8 review events)*
> This update replaces an outdated seed node or resource domain in the chainparams configuration with an active one. It ensures proper network bootstrap connectivity.

**Technical Details:** The hardcoded domain string pointing to `achownodes.xyz` within the chain parameters initialization code was updated to `achownodes.org`. This domain is utilized for DNS seed discovery or auxiliary infrastructure lookup during network initialization. Updating the domain prevents connectivity issues arising from expired or dropped domain registrations. The change touches only configuration data structures for network parameters.

#### [#36827: test: Kill validation mutants](https://github.com/bitcoin/bitcoin/pull/36827)
**Author:** [@Zeegaths](https://github.com/Zeegaths) | **[Maintenance & Tech Debt]** *(Activity: 8 review events)*
> This PR targets the mutation testing suite within the validation subsystem to ensure existing tests effectively catch code modifications. It increases overall validation test rigor and reliability.

**Technical Details:** Using mutation testing tools, the author identified fragile or unasserted lines of code within validation logic and introduced stricter test assertions. These changes modify existing test cases to ensure that changing relational operators, return values, or conditional branches within validation functions causes explicit test failures. As a result, the test suite's ability to catch subtle regression bugs is enhanced.

#### [#36998: fuzz: DisableNextWrite in mempool targets](https://github.com/bitcoin/bitcoin/pull/36998)
**Author:** [@erickcestari](https://github.com/erickcestari) | **[Maintenance & Tech Debt]** *(Activity: 6 review events)*
> Disables the NextWrite function within specific memory pool fuzzing targets. This prevents potential write operations during fuzz testing, increasing stability and reliability.

**Technical Details:** The PR modifies the mempool fuzz targets to explicitly call DisableNextWrite, ensuring that state transitions during fuzzing do not trigger unintended disk writes or file I/O operations. This isolates the fuzz test execution environment, removing nondeterministic side effects related to storage persistence. Consequently, the fuzz harness runs faster and avoids filling test runners' disks with ephemeral fuzz data.

#### [#36981: depends: disable unused IPC accept filters in zeromq](https://github.com/bitcoin/bitcoin/pull/36981)
**Author:** [@fanquake](https://github.com/fanquake) | **[Maintenance & Tech Debt]** *(Activity: 6 review events)*
> Disables unused IPC accept filters in ZeroMQ dependencies during cross-compilation builds. This reduces unnecessary attack surface and build complexity.

**Technical Details:** The dependency build configurations for ZeroMQ are updated to disable extraneous Inter-Process Communication (IPC) accept filters that are unneeded by Bitcoin Core's notification system. Stripping out these unused features streamlines the compiled dependency footprint and avoids potential portability issues on specialized target platforms. It reflects best practices for minimizing embedded dependency complexity in the depends system.

#### [#37033: rpc: remove duplicate `avgfeerate` key in `getblockstats`](https://github.com/bitcoin/bitcoin/pull/37033)
**Author:** [@fanquake](https://github.com/fanquake) | **[Wallet & User Tools]** *(Activity: 5 review events)*
> Removes a duplicate `avgfeerate` key from the `getblockstats` RPC output. This cleans up JSON response structures to prevent consumer confusion.

**Technical Details:** The `getblockstats` RPC command previously included a redundant serialization of the average fee rate under overlapping or duplicate keys in the returned JSON object. This commit removes the duplicate entry from the internal stats calculation and serialization mapping. API consumers can now parse the block statistics without encountering redundant key-value pairs, maintaining a cleaner interface.

#### [#37074: doc: Clarify that scripted-diffs should be reviewed](https://github.com/bitcoin/bitcoin/pull/37074)
**Author:** [@maflcko](https://github.com/maflcko) | **[Maintenance & Tech Debt]** *(Activity: 5 review events)*
> This documentation update explicitly clarifies that scripted-diffs require thorough review. It reinforces best practices for code contribution and review standards.

**Technical Details:** The documentation files governing the pull request review process and contributor guidelines were updated to highlight the necessity of carefully auditing scripted diffs. While scripted diffs automate large-scale text transformations, they can obscure subtle semantic changes if not scrutinized properly. This doc change provides clearer expectations for maintainers and reviewers evaluating such automated patches. It adds no functional code changes to Bitcoin Core binaries.

#### [#37008: cmake: Always disable `install_name_tool` search in macOS cross-builds](https://github.com/bitcoin/bitcoin/pull/37008)
**Author:** [@hebasto](https://github.com/hebasto) | **[Maintenance & Tech Debt]** *(Activity: 5 review events)*
> Ensures the macOS cross-build configuration always disables searches for `install_name_tool`. This prevents build system contamination from host tools during compilation.

**Technical Details:** The CMake configuration files are updated to explicitly bypass looking up the macOS `install_name_tool` when cross-compiling from non-macOS host environments. Previously, improper detection could cause the build system to attempt linking against or invoking host-specific utilities, breaking determinism. This change enforces a cleaner separation of build tools, ensuring robust cross-platform compilation for macOS targets.

#### [#37007: refactor: Add missing explicit instantiations of function templates](https://github.com/bitcoin/bitcoin/pull/37007)
**Author:** [@hebasto](https://github.com/hebasto) | **[Maintenance & Tech Debt]** *(Activity: 5 review events)*
> This refactoring PR adds missing explicit instantiations of function templates to ensure consistent compilation across different toolchains. It prevents potential linker errors.

**Technical Details:** Certain function templates lacked explicit instantiation declarations, relying instead on implicit instantiation which can occasionally lead to missing symbols depending on compiler optimization flags and translation unit combinations. By explicitly declaring these instantiations in the source files, the compiler guarantees the symbols are emitted. This improves build reliability across diverse C++ compiler environments.

#### [#36978: rpc: require a hex string for OP_RETURN data](https://github.com/bitcoin/bitcoin/pull/36978)
**Author:** [@l0rinc](https://github.com/l0rinc) | **[Wallet & User Tools]** *(Activity: 4 review events)*
> This PR updates an RPC interface to strictly require a hex-encoded string for `OP_RETURN` data inputs. It improves input validation and prevents ambiguous payload interpretations.

**Technical Details:** The RPC parsing logic for script creation or transaction building previously permitted loose string interpretations for `OP_RETURN` parameters. This change enforces strict hexadecimal parsing, rejecting raw ASCII or malformed hex strings explicitly. This hardens the RPC boundary against user error and ensures consistent data encoding behavior.

#### [#37103: depends, qt: Add missing <stdlib.h> for `getenv`](https://github.com/bitcoin/bitcoin/pull/37103)
**Author:** [@hebasto](https://github.com/hebasto) | **[Maintenance & Tech Debt]** *(Activity: 4 review events)*
> This PR adds a missing `<stdlib.h>` include to ensure the `getenv` function is properly declared. It fixes compilation errors on specific dependency and Qt toolchain configurations.

**Technical Details:** Certain build configurations and target platforms failed to compile because the `getenv` standard library function was used without an explicit inclusion of `<stdlib.h>`. This omission caused implicit function declaration warnings or hard errors depending on the strictness of the compiler toolchain. The patch explicitly injects the required header include into the affected source files within the dependency and Qt build trees. This ensures cross-platform compilation compatibility.

#### [#37022: test: cover batched NOTFOUND fallback in p2p_tx_download.py](https://github.com/bitcoin/bitcoin/pull/37022)
**Author:** [@brunoerg](https://github.com/brunoerg) | **[Maintenance & Tech Debt]** *(Activity: 4 review events)*
> Adds test coverage for the batched NOTFOUND fallback mechanism in transaction downloading. This ensures nodes correctly handle peer responses when requested transactions are missing.

**Technical Details:** The Python functional test `p2p_tx_download.py` is updated to include a scenario verifying the fallback behavior when a batch of transaction announcements results in a NOTFOUND response. It forces the node under test to request the missing transactions through alternative logic paths rather than stalling or disconnecting. This improves the robustness of the transaction download pipeline under adversarial or high-latency network conditions.

#### [#36952: doc: AssertUnreachable and NONFATAL_UNREACHABLE](https://github.com/bitcoin/bitcoin/pull/36952)
**Author:** [@maflcko](https://github.com/maflcko) | **[Maintenance & Tech Debt]** *(Activity: 4 review events)*
> Adds developer documentation regarding `AssertUnreachable` and `NONFATAL_UNREACHABLE` macros. This guides contributors on proper error handling and panic paths in the codebase.

**Technical Details:** This documentation update details the intended usage semantics, safety guarantees, and runtime implications of using `AssertUnreachable` versus `NONFATAL_UNREACHABLE`. It clarifies when it is appropriate to crash the node via fatal assertions versus handling unexpected control flow gracefully in production builds. This promotes consistent codebase idioms across future pull requests.

#### [#36923: test: construct `miniminer_tests` inputs/outputs declaratively](https://github.com/bitcoin/bitcoin/pull/36923)
**Author:** [@yuvicc](https://github.com/yuvicc) | **[Maintenance & Tech Debt]** *(Activity: 4 review events)*
> This PR refactors `miniminer_tests` to construct inputs and outputs declaratively, improving test readability and maintenance. It has no impact on production consensus or node operation.

**Technical Details:** The test suite setup code for `miniminer` is restructured to use declarative data structures rather than imperative procedural initialization. This reduces boilerplate code and makes test scenarios easier to reason about and extend. By cleanly separating test case definitions from execution logic, future test additions become less error-prone.

#### [#37011: test: fix input check of bumped tx in wallet_spend_unconfirmed.py](https://github.com/bitcoin/bitcoin/pull/37011)
**Author:** [@theStack](https://github.com/theStack) | **[Maintenance & Tech Debt]** *(Activity: 4 review events)*
> This PR fixes an input validation check within a wallet test concerning transactions that have been "bumped" or replaced by a higher-fee version. By correcting this test, it ensures the wallet's handling of RBF transactions is accurately verified, enhancing the reliability of Bitcoin Core's wallet features.

**Technical Details:** This change addresses an inaccuracy in the `wallet_spend_unconfirmed.py` functional test, specifically regarding the validation of inputs for a transaction that has undergone a fee bump (RBF). The fix involves adjusting the test's expectations or the way the bumped transaction's inputs are verified, ensuring the test correctly reflects the wallet's behavior. This prevents false test failures and guarantees the robust testing of wallet RBF logic.

#### [#37110: test: fix ineffective checks in rpc_psbt.py](https://github.com/bitcoin/bitcoin/pull/37110)
**Author:** [@theStack](https://github.com/theStack) | **[Maintenance & Tech Debt]** *(Activity: 3 review events)*
> This test fix resolves ineffective assertions within the PSBT RPC functional tests. It ensures the test suite reliably validates Partially Signed Bitcoin Transactions.

**Technical Details:** The Python-based functional test `rpc_psbt.py` contained assertions or conditional checks that were inadvertently ineffective due to syntax or logic flaws, potentially masking regressions. This patch refactors the test code to properly assert expected outputs and error states during PSBT manipulation operations. Improving test assertions guarantees that future modifications to the PSBT workflow will be accurately intercepted by the test runner. It has no effect on production code behavior.

#### [#36972: doc: clarify that `backupwallet` requires a filename](https://github.com/bitcoin/bitcoin/pull/36972)
**Author:** [@l0rinc](https://github.com/l0rinc) | **[Maintenance & Tech Debt]** *(Activity: 3 review events)*
> This documentation update clarifies that the `backupwallet` RPC command explicitly requires a filename argument. It helps prevent user error when executing wallet backups.

**Technical Details:** The inline help documentation and reference text for the `backupwallet` JSON-RPC method were enhanced to explicitly state that the destination filename parameter is mandatory. Previously, users might have inferred optional behavior, leading to runtime errors or ambiguous execution when omitting the argument. This change updates the RPC description strings returned by `help` and general documentation pages. It introduces no logical changes to the RPC execution handler itself.

#### [#37045: lint: Fix check-doc.py with spaces in paths](https://github.com/bitcoin/bitcoin/pull/37045)
**Author:** [@hamdyaea](https://github.com/hamdyaea) | **[Maintenance & Tech Debt]** *(Activity: 3 review events)*
> This PR fixes a bug in the documentation checking script (`check-doc.py`) when paths contain spaces. It ensures CI scripts run reliably across different host environments.

**Technical Details:** The Python-based lint script `check-doc.py` previously failed to properly quote or handle file paths containing whitespace characters during directory traversal and command execution. This fix updates the path handling and string formatting logic to safely parse paths with spaces. Consequently, developer environments or CI nodes operating in custom directories do not experience spurious lint failures.

#### [#37051: test: fix block file integrity check in feature_blocksxor.py](https://github.com/bitcoin/bitcoin/pull/37051)
**Author:** [@theStack](https://github.com/theStack) | **[Maintenance & Tech Debt]** *(Activity: 3 review events)*
> Fixes a block file integrity check within the `feature_blocksxor.py` functional test. This prevents flaky or false-negative test results during regression testing.

**Technical Details:** The functional test verifying XOR-obfuscated block files contained an erroneous integrity check that could sporadically fail depending on file timing or layout expectations. The assertion logic has been corrected to properly validate the expected byte transformations of the block data on disk. This ensures deterministic execution of the test suite in continuous integration environments.

#### [#36996: fuzz: fix timelock range in miniscript_smart](https://github.com/bitcoin/bitcoin/pull/36996)
**Author:** [@erickcestari](https://github.com/erickcestari) | **[Maintenance & Tech Debt]** *(Activity: 3 review events)*
> Fixes an invalid timelock range within the miniscript smart contract fuzzing target. This ensures fuzz inputs remain within valid consensus boundaries.

**Technical Details:** The miniscript fuzz harness `miniscript_smart` was generating or validating absolute and relative timelocks using an incorrect boundary constraint. This commit updates the valid range parameters to align with Bitcoin's strict protocol limits for locktimes and sequence numbers. Preventing out-of-bounds timelocks avoids masking deeper evaluation bugs or triggering unintended assertion failures during fuzzing campaigns.

#### [#37010: test: fix no-immediate-response check in p2p_orphan_handling.py](https://github.com/bitcoin/bitcoin/pull/37010)
**Author:** [@theStack](https://github.com/theStack) | **[Maintenance & Tech Debt]** *(Activity: 3 review events)*
> This PR fixes a check within a P2P test that verifies the node's response behavior when handling orphan transactions. By correcting this test, it ensures that Bitcoin Core's P2P logic for orphan transactions is accurately validated, improving the overall robustness of the network layer.

**Technical Details:** This PR addresses an issue in the `p2p_orphan_handling.py` functional test where the `no-immediate-response` check was incorrectly implemented or triggered. The fix involves refining the test's assertion logic or timing parameters to accurately reflect the expected asynchronous behavior of the node when processing orphan transactions. This ensures the test reliably verifies the P2P layer's handling of unconfirmed transactions without introducing false positives or negatives.

#### [#37020: rpc: fix `getmempoolfeeratediagram` result description](https://github.com/bitcoin/bitcoin/pull/37020)
**Author:** [@nervana21](https://github.com/nervana21) | **[Wallet & User Tools]** *(Activity: 2 review events)*
> This PR fixes an inaccuracy in the description of the `getmempoolfeeratediagram` RPC command's output. It improves the clarity and correctness of the documentation, making it easier for users and developers to understand the returned data.

**Technical Details:** This change specifically updates the help text and result description for the `getmempoolfeeratediagram` RPC. It corrects misleading or inaccurate explanations of the fields returned by the RPC, ensuring that the documented behavior aligns precisely with the actual data structure and meaning. No functional changes to the RPC's data generation or underlying mempool logic are introduced.

#### [#36820: refactor: remove more dead code](https://github.com/bitcoin/bitcoin/pull/36820)
**Author:** [@fanquake](https://github.com/fanquake) | **[Maintenance & Tech Debt]** *(Activity: 2 review events)*
> This PR cleans up the codebase by removing additional blocks of dead, unreferenced code. It reduces binary bloat and simplifies future maintenance.

**Technical Details:** Using static analysis and internal code auditing, this patch identifies and excises unused functions, unreferenced helper structs, and orphaned constants across various source files. Removing dead code reduces the cognitive load on reviewers and prevents obsolete paths from lingering during major refactors. No active execution paths or consensus-critical logic are altered by this change. It is a routine codebase hygiene improvement.

#### [#37075: test: fix port collision in feature_torcontrol.py](https://github.com/bitcoin/bitcoin/pull/37075)
**Author:** [@ViniciusCestarii](https://github.com/ViniciusCestarii) | **[Maintenance & Tech Debt]** *(Activity: 2 review events)*
> Resolves a port collision issue in the `feature_torcontrol.py` functional test. This eliminates intermittent test failures caused by simultaneous socket bindings.

**Technical Details:** The Tor control functional test was occasionally failing due to race conditions or hardcoded port allocations conflicting with concurrent tests running on the same host. The fix dynamically allocates or better manages the local port used for the mock Tor control connection. This hardens the test suite against environmental resource contention in parallel CI pipelines.

#### [#36984: [32.x] Backports](https://github.com/bitcoin/bitcoin/pull/36984)
**Author:** [@fanquake](https://github.com/fanquake) | **[Maintenance & Tech Debt]** *(Activity: 2 review events)*
> This PR applies routine backports for the 32.x release branch, incorporating necessary bug fixes and maintenance patches. It keeps the release branch stable.

**Technical Details:** A collection of vetted bug fixes and non-controversial maintenance commits are cherry-picked into the 32.x release branch. The changes involve standard backporting protocols to maintain stability without altering major functionality or consensus rules. CI checks validate that the branch remains clean and ready for release tagging.

#### [#36961: ci: enable `readability-redundant-access-specifiers`](https://github.com/bitcoin/bitcoin/pull/36961)
**Author:** [@fanquake](https://github.com/fanquake) | **[Maintenance & Tech Debt]** *(Activity: 2 review events)*
> This CI update enables the `readability-redundant-access-specifiers` clang-tidy check across the codebase. It helps maintain cleaner, more idiomatic C++ class definitions.

**Technical Details:** The continuous integration pipeline is updated to enforce the `readability-redundant-access-specifiers` lint rule, catching unnecessary repeated `public:`, `private:`, or `protected:` specifiers within class declarations. This static analysis enforcement prevents style regressions and ensures uniform code formatting. The changes are purely stylistic and introduce no runtime modifications.

#### [#37122: doc: remove reference to deleted callback.h](https://github.com/bitcoin/bitcoin/pull/37122)
**Author:** [@EkoEdyP](https://github.com/EkoEdyP) | **[Maintenance & Tech Debt]** *(Activity: 1 review events)*
> This documentation fix removes an outdated reference to a deleted header file, `callback.h`. It keeps developer documentation accurate and up-to-date.

**Technical Details:** Following previous refactoring efforts that removed `callback.h`, markdown and comment references pointing to this obsolete header persisted in the documentation. This PR scrubs those remaining references to prevent confusion for developers navigating the internal APIs. It is a purely documentation-focused maintenance task.

#### [#37040: test: fix private key check in wallet_listdescriptors.py](https://github.com/bitcoin/bitcoin/pull/37040)
**Author:** [@theStack](https://github.com/theStack) | **[Maintenance & Tech Debt]** *(Activity: 1 review events)*
> Fixes an incorrect private key check within the `wallet_listdescriptors.py` functional test. This ensures wallet descriptor tests accurately validate key ownership logic.

**Technical Details:** The wallet descriptor functional test contained a flawed assertion regarding private key presence or derivation paths when listing descriptors. The test logic has been corrected to properly inspect the wallet's internal structures against the expected descriptor states. This guarantees that wallet APIs maintain strict correctness guarantees regarding private key exposure and descriptor categorization.

## 🔍 Under Review (Hot PRs)
The most actively discussed and reviewed open pull requests right now.

#### [#36318: validation: Ensure Invalid ValidationState has result](https://github.com/bitcoin/bitcoin/pull/36318)
**Author:** [@optout21](https://github.com/optout21) | **[Maintenance & Tech Debt]** *(Activity: 13 review events this week)*
> This PR ensures that any `ValidationState` marked as invalid always contains a specific error result. This improves the robustness and clarity of error reporting within the validation subsystem.

#### [#36598: [Demo] validation: remove AssumeUTXO](https://github.com/bitcoin/bitcoin/pull/36598)
**Author:** [@l0rinc](https://github.com/l0rinc) | **[Strategic Initiatives]** *(Activity: 12 review events this week)*
> This demonstration PR removes the AssumeUTXO feature entirely from the validation logic. It serves as an exploratory step to evaluate codebase state without the AssumeUTXO subsystem.

#### [#37005: net: Preserve HTTP and P2P socket errors before unlocking](https://github.com/bitcoin/bitcoin/pull/37005)
**Author:** [@natanleung](https://github.com/natanleung) | **[Network & Privacy]** *(Activity: 11 review events this week)*
> This PR ensures that HTTP and P2P socket error codes are correctly preserved prior to unlocking mechanisms. It prevents error state overwrites, improving diagnostic reliability and network error handling.

#### [#36068: fuzz: reuse one fuzzed wallet across inputs](https://github.com/bitcoin/bitcoin/pull/36068)
**Author:** [@brunoerg](https://github.com/brunoerg) | **[Maintenance & Tech Debt]** *(Activity: 10 review events this week)*
> This PR optimizes the fuzzer for wallet-related code by reusing a single fuzzed wallet instance across multiple test inputs. This significantly improves the efficiency and speed of wallet fuzz testing.

#### [#37047: fuzz: unpoison argc/argv in LLVMFuzzerInitialize under MSan](https://github.com/bitcoin/bitcoin/pull/37047)
**Author:** [@fanquake](https://github.com/fanquake) | **[Maintenance & Tech Debt]** *(Activity: 10 review events this week)*
> This PR fixes a memory sanitizer (MSan) compatibility issue in the fuzzing harness initialization code. It ensures fuzzing infrastructure compiles and runs cleanly under MSan.

## 🗓️ Dev Meeting
Summary of the core dev IRC meeting on 2026-12-03 with 23 participants.

- Kernel WG Update: sedited presented an alternative validation architecture in benchcoin PR 201 and documented in a blog post, achieving reindex-chainstate in 6 to 11 minutes by removing UTXO set manipulation bottlenecks.
- addr-relay WG Update: stratospher discussed addrman data analysis using the isTerrible logic branch under stress, noting resistance to recent spam waves and noting b10c's upcoming writeup on home-node IP rotation spam.
- AssumeUTXO and Validation Refactoring: fanquake and l0rinc highlighted ongoing conceptual debates in PR 36598 regarding removing AssumeUTXO versus fjahr's single-chainstate alternative in PR 37094.
- Seed Nodes and DNS Infrastructure: fanquake noted the removal of 21.ninja from makeseeds in PR 36818, willcl-ark's proposal to add fish.foo in PR 36997, and achow101's DNS seed suspension issue 37041.
- Build Systems and Tooling: darosior raised default ASmap activation for v33 in issue 37095, while fanquake highlighted the secp256k1 Autotools to CMake deprecation and an LLVM MSan false positive workaround in PR 37047.

**Action Items:**
- Review benchcoin PR 201 and sedited's alternative validation architecture design notes.
- Provide feedback on AssumeUTXO removal PR 36598 and fjahr's single-chainstate alternative PR 37094.
- Review seed node PR 36997 to add fish.foo as a makeseeds source.
- Review issue 37095 regarding enabling -asmap by default for the v33 release milestone.

## 🗣️ Research & Governance
Top active threads across mailing lists and research forums.

### [Introducing NAEST: Watch-Only Wallets and Stealth Addresses for Post-Quantum Bitcoin](https://delvingbitcoin.org/t/introducing-naest-watch-only-wallets-and-stealth-addresses-for-post-quantum-bitcoin/3139/1)
**Source:** Delving | **Started By:** {'username': 'nazirk', 'uuid': 'auto_nazirk'} | **Messages:** 7
> Bitcoin developers are evaluating new, highly secure signature schemes to protect the network against future quantum computing threats. This proactive research ensures Bitcoin remains resilient and secure for generations to come.

**Technical Details:** The discussion focuses on preparing Bitcoin for Cryptographically Relevant Quantum Computers (CRQCs) by researching cryptographically conservative signature schemes like FAEST. Recent developments address verification edge cases, specifically confirming that the verifier properly enforces the full nested relation to reject invalid plain FAEST signatures. Contributors are analyzing these cryptographic constraints to ensure seamless integration without compromising Bitcoin's strict verification standards. Next steps involve further protocol scrutiny and vetting implementation details of these quantum-resistant alternatives.

### [2009. a 5 year exit for the early P2PK coins instead of a freeze, and P2PK spend stats 2018-2026](https://delvingbitcoin.org/t/2009-a-5-year-exit-for-the-early-p2pk-coins-instead-of-a-freeze-and-p2pk-spend-stats-2018-2026/3199/1)
**Source:** Delving | **Started By:** {'username': 'Shridlock', 'uuid': 'auto_shridlock'} | **Messages:** 7
> Developers are proactively planning solutions to secure early Bitcoin funds in case older cryptographic signatures ever become vulnerable. This ensures foundational coins remain protected without requiring complex new signature systems.

**Technical Details:** The discussion outlines a three-part strategy focused on addressing early P2PK coins if legacy signature schemes are broken, with this first part representing the most urgent phase. Crucially, this initial mitigation requires no new signature scheme implementation. The debate bridges perspectives from both the original coin owners possessing their seeds and external observers. Real-world testing has validated the approach, confirming its viability for securing vulnerable early outputs. Architectural focus remains on practical, backward-compatible safeguards against potential cryptographic failures.

### [Exnode: a Bitcoin Full Node in Elixir/OTP](https://delvingbitcoin.org/t/exnode-a-bitcoin-full-node-in-elixir-otp/3144/1)
**Source:** Delving | **Started By:** {'username': 'Bruno Garcia', 'uuid': 'can_bruno_garcia'} | **Messages:** 7
> Developers are discussing progress on exnode, an experimental Bitcoin full node built in Elixir. This alternative implementation helps explore new software architectures for the Bitcoin network.

**Technical Details:** The discussion focuses on the shadow monitor integration within the experimental Elixir-based Bitcoin full node, exnode. Bruno Garcia clarifies that the shadow monitor operates as an optional, asynchronous, and post-commit oracle entirely decoupled from exnode's state transition boundary. It features its own dedicated startup catch-up and ahead-reconciliation mechanisms to ensure robust observability without impacting core node consensus performance. Further work involves refining this decoupled architecture to safely handle asynchronous state verification.

### [Joint statement on post-quantum signature prioritization](https://delvingbitcoin.org/t/joint-statement-on-post-quantum-signature-prioritization/3166/1)
**Source:** Delving | **Started By:** {'username': 'Pieter Wuille', 'uuid': 'can_pieter_wuille'} | **Messages:** 7
> Bitcoin developers are making the integration of post-quantum cryptography their top priority. This upgrade path protects your digital assets against future threats from quantum computers.

**Technical Details:** The discussion focuses on prioritizing post-quantum signature schemes to future-proof Bitcoin against quantum computing threats. Developers are evaluating draft BIPs that outline concrete upgrade paths for integrating these advanced cryptographic primitives. Architectural debates center on balancing signature size, verification performance, and backward compatibility during the transition. The immediate roadmap requires finalizing the draft BIPs, building consensus on the specific signature algorithms to adopt, and establishing secure migration paths for existing users.

### [Handling PQ signatures on the stack](https://delvingbitcoin.org/t/handling-pq-signatures-on-the-stack/3128/7)
**Source:** Delving | **Started By:** {'username': 'conduition', 'uuid': 'auto_conduition'} | **Messages:** 7
> Bitcoin developers are discussing ways to optimize the network for handling larger data files safely. This update aims to improve overall performance without compromising the security of the blockchain.

**Technical Details:** The discussion revolves around optimizing Bitcoin's script interpreter by storing stack elements as reference-counted objects to handle data larger than the traditional 520-byte limit. This has sparked architectural debates regarding opcode behavior, specifically whether opcodes like DUP, 2DUP, and PICK should fail when attempting to copy elements exceeding 520 bytes. Proposals include enforcing strict rules where oversized elements can only originate directly from the witness stack, preventing internal duplication and equality comparisons. Developers are weighing the performance gains of refactoring stack memory against the consensus and security implications of altering legacy opcode semantics for large data.

## 🏆 Contributor Shoutouts
### 🎉 First-Time Merges
Welcome to the codebase: [@EkoEdyP](https://github.com/EkoEdyP), [@Zeegaths](https://github.com/Zeegaths), [@enochaz](https://github.com/enochaz), [@erickcestari](https://github.com/erickcestari), [@hamdyaea](https://github.com/hamdyaea), [@rahadbhuiya](https://github.com/rahadbhuiya)

### ✍️ Top Authors
The most active PR authors this week: [@fanquake](https://github.com/fanquake), [@theStack](https://github.com/theStack), [@maflcko](https://github.com/maflcko), [@ViniciusCestarii](https://github.com/ViniciusCestarii), [@hebasto](https://github.com/hebasto)

### 🕵️ Top Reviewers
Providing critical review and testing: [@fanquake](https://github.com/fanquake), [@maflcko](https://github.com/maflcko), [@l0rinc](https://github.com/l0rinc), [@sedited](https://github.com/sedited), [@optout21](https://github.com/optout21)
