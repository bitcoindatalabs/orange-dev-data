# 📰 This Week in Bitcoin (2026-12-07 to 2026-12-13)

## 📌 The TL;DR
- Enhanced wallet flexibility and transaction management by deprecating legacy replacement arguments and introducing manual transaction rebroadcasting capabilities.
- Initiated critical technical discussions surrounding future cryptography upgrades, focusing on transitioning away from secp256k1 and adapting output types for post-quantum cryptography (PQC) readiness.

## 🚢 Core Code (Merged This Week)
The most critical pull requests merged into Bitcoin Core, ordered by community review activity.

#### [#35433: wallet: deprecate replaceable argument from transaction (and psbt) creation (and modification) RPCs](https://github.com/bitcoin/bitcoin/pull/35433)
**Author:** [@rkrux](https://github.com/rkrux) | **[Wallet & User Tools]** *(Activity: 33 review events)*
> This PR deprecates the `replaceable` argument in several wallet RPCs related to transaction and PSBT creation. This streamlines RPC usage and removes an argument that has become less relevant with current RBF policies.

**Technical Details:** The `replaceable` boolean argument in RPCs such as `createrawtransaction`, `fundrawtransaction`, `walletcreatefundedpsbt`, and `bumpfee` is being deprecated. While it historically provided explicit control over RBF signaling, modern RBF policies are more nuanced and often rely on default wallet behavior. This deprecation simplifies the RPC surface and guides users towards more appropriate RBF control mechanisms, indicating the argument's eventual removal.

#### [#36481: wallet, rpc, gui: Allow users to manually rebroadcast a wallet transaction](https://github.com/bitcoin/bitcoin/pull/36481)
**Author:** [@achow101](https://github.com/achow101) | **[Wallet & User Tools]** *(Activity: 22 review events)*
> This PR introduces functionality allowing users to manually rebroadcast specific wallet transactions via RPC, GUI, and wallet interfaces. It helps users push stuck or unconfirmed transactions back into the peer-to-peer network.

**Technical Details:** The implementation adds new interfaces across the wallet, RPC, and GUI layers to trigger transaction rebroadcasting outside the automatic background mechanisms. It interacts with the mempool and P2P layers to re-submit the selected transaction payload to connected peers. This gives operators manual control over transaction propagation during network congestion or dropped connections.

#### [#35911: Warn on and add missing `[[noreturn]]`](https://github.com/bitcoin/bitcoin/pull/35911)
**Author:** [@fanquake](https://github.com/fanquake) | **[Maintenance & Tech Debt]** *(Activity: 22 review events)*
> This PR adds missing `[[noreturn]]` attributes to functions that never return and configures compiler warnings to catch future omissions. This helps the compiler optimize control flow and alerts developers to dead-end functions.

**Technical Details:** The `[[noreturn]]` attribute informs the compiler that a function will not return control to its caller (such as functions throwing fatal errors or terminating the process), allowing for better dead-code elimination and suppressing spurious uninitialized variable warnings. This PR identifies functions missing the specifier across various subsystems and updates build configurations to treat future lapses as compiler warnings. It improves code correctness and static analysis precision.

#### [#35918: descriptor: Expose key expression parsing](https://github.com/bitcoin/bitcoin/pull/35918)
**Author:** [@pseudoramdom](https://github.com/pseudoramdom) | **[Wallet & User Tools]** *(Activity: 21 review events)*
> This PR exposes key expression parsing functionality within the descriptor subsystem. It allows external components and tooling to inspect and parse key expressions more easily.

**Technical Details:** The descriptor parsing module is refactored to make key expression parsing routines publicly accessible through internal APIs. This reduces code duplication for tools and wallet subsystems that need to validate or analyze output descriptor components. It improves the modularity of the descriptor library.

#### [#36753: rpc: Report -rpcwhitelist denials as JSON-RPC errors](https://github.com/bitcoin/bitcoin/pull/36753)
**Author:** [@ryanofsky](https://github.com/ryanofsky) | **[Wallet & User Tools]** *(Activity: 19 review events)*
> Changes JSON-RPC behavior to explicitly report whitelist denials as JSON-RPC errors rather than generic drops. This improves diagnostic feedback for API clients interacting with restricted nodes.

**Technical Details:** Previously, requests denied by `-rpcwhitelist` might be handled opaquely or dropped at the transport/protocol layer without a structured JSON-RPC response. This PR ensures that restricted endpoints return a standardized JSON-RPC error object containing appropriate error codes and descriptive messages. This programmatic clarity assists external client applications in cleanly handling permission failures.

#### [#36997: seeds: add fish.foo as a makeseeds source](https://github.com/bitcoin/bitcoin/pull/36997)
**Author:** [@willcl-ark](https://github.com/willcl-ark) | **[Network & Privacy]** *(Activity: 17 review events)*
> This PR adds fish.foo as a new makeseeds source for bootstrapping node discovery. It helps improve network resilience and seed redundancy.

**Technical Details:** The `makeseeds` script configuration is updated to include an additional domain source for harvesting potential Bitcoin network nodes. This expands the ecosystem of DNS seed providers used to generate hardcoded seed lists for software releases. Diversifying seed sources enhances network partition resistance for newly initialized nodes.

#### [#35774: ci: test cross-built macos arm64 binaries](https://github.com/bitcoin/bitcoin/pull/35774)
**Author:** [@willcl-ark](https://github.com/willcl-ark) | **[Maintenance & Tech Debt]** *(Activity: 17 review events)*
> Adds continuous integration testing for cross-built macOS ARM64 binaries. This improves release engineering coverage for Apple Silicon hardware architectures.

**Technical Details:** The CI pipeline is expanded to include target compilation and validation jobs for macOS running on ARM64 (Apple Silicon) via cross-compilation toolchains. This ensures that build system modifications, dependency updates, and platform-specific compiler flags do not break native support for Apple Silicon targets. It enhances release reliability and catches platform-specific compilation errors early.

#### [#36797: test: construct fee estimator test transactions declaratively](https://github.com/bitcoin/bitcoin/pull/36797)
**Author:** [@yuvicc](https://github.com/yuvicc) | **[Maintenance & Tech Debt]** *(Activity: 15 review events)*
> This PR refactors fee estimator test transactions to use a declarative construction pattern. This makes test scenarios easier to read, maintain, and expand.

**Technical Details:** The test suite for the fee estimation logic previously built transactions via imperative, highly verbose boilerplate code. This change introduces a declarative helper framework that specifies transaction properties through concise data structures. Consequently, test readability is significantly enhanced, reducing the friction of adding new test vectors for advanced fee estimation edge cases.

#### [#36870: mining: use steady clock for waitNext timeout](https://github.com/bitcoin/bitcoin/pull/36870)
**Author:** [@ViniciusCestarii](https://github.com/ViniciusCestarii) | **[Performance & Optimization]** *(Activity: 14 review events)*
> This PR improves the reliability of the mining process by using a steady clock for internal timeouts. This ensures that block template updates and transaction processing are not negatively affected by system clock adjustments.

**Technical Details:** The change modifies the `waitNext` function within the mining component to utilize `std::chrono::steady_clock` instead of `std::chrono::system_clock` for calculating timeout durations. This prevents issues where system clock changes (e.g., due to NTP synchronization) could lead to incorrect timeout calculations, potentially causing premature wake-ups or excessive delays in block template generation and transaction selection, thereby improving mining efficiency.

#### [#36506: p2p: plug "tier 1" 1p1c liveness holes](https://github.com/bitcoin/bitcoin/pull/36506)
**Author:** [@instagibbs](https://github.com/instagibbs) | **[Network & Privacy]** *(Activity: 13 review events)*
> This PR plugs liveness holes in 'tier 1' one-peer-one-connection (1p1c) relay logic to improve P2P network resilience. It protects the network against certain transaction propagation stalling attacks.

**Technical Details:** The P2P networking layer is updated to tighten transaction announcement and inventory relay handling among tightly connected peers. By addressing edge cases where transactions could be delayed or withheld without triggering standard timeouts, the patch ensures more deterministic liveness. This mitigates vector paths where malicious peers could degrade transaction propagation efficiency across high-priority links.

#### [#34879: wallet, test: remove unnecessary node restart from wallet_reindex](https://github.com/bitcoin/bitcoin/pull/34879)
**Author:** [@rkrux](https://github.com/rkrux) | **[Maintenance & Tech Debt]** *(Activity: 12 review events)*
> This PR refines the wallet reindexing test suite, improving the accuracy and robustness of tests related to wallet recovery and transaction scanning based on birthtime. It ensures the wallet's ability to correctly find past transactions during a rescan is thoroughly validated.

**Technical Details:** This overhaul migrates the `wallet_reindex` test infrastructure to leverage `wallet_birthtime` for more precise testing of wallet synchronization. It likely involves simulating various wallet creation scenarios and ensuring the reindex process accurately identifies transactions within the expected block range, enhancing test coverage for edge cases in wallet recovery and scanning logic.

#### [#36948: indexes: Save progress on early flushes](https://github.com/bitcoin/bitcoin/pull/36948)
**Author:** [@LakshyaBagani](https://github.com/LakshyaBagani) | **[Performance & Optimization]** *(Activity: 10 review events)*
> This PR ensures that index progress is safely saved during early database flushes. It prevents redundant re-indexing work after abrupt node shutdowns.

**Technical Details:** Historically, database flushes triggered during early startup or shutdown phases might not persist the current synchronization progress of auxiliary block indexes (like `coinstatsindex` or `txindex`). This optimization hooks into the early flush routine to serialize the block chain height progress of these indexes to disk. Consequently, upon restart, the node can resume index population precisely where it left off rather than rescanning from a stale checkpoint.

#### [#36962: wallet/feebumper: reject an `original_change_index` output without a destination](https://github.com/bitcoin/bitcoin/pull/36962)
**Author:** [@Eunovo](https://github.com/Eunovo) | **[Wallet & User Tools]** *(Activity: 10 review events)*
> Updates the wallet feebumper to reject invalid change configurations lacking a valid destination. This prevents malformed transaction construction during fee bumping.

**Technical Details:** In `wallet/feebumper`, when processing an `original_change_index` output, the code now strictly validates that a corresponding valid destination is present. If the change output lacks a proper destination mapping, the fee-bumping operation is safely aborted with an error. This avoids downstream transaction creation failures or generation of invalid outputs.

#### [#37187: [32.x] v32.2rc1](https://github.com/bitcoin/bitcoin/pull/37187)
**Author:** [@fanquake](https://github.com/fanquake) | **[Maintenance & Tech Debt]** *(Activity: 9 review events)*
> Performs release-related administrative updates for version 32.2 release candidate 1. This is a routine bookkeeping PR managed by release maintainers.

**Technical Details:** This administrative commit updates version strings, tags, and internal configuration markers for the 32.2 release candidate 1 (`v32.2rc1`) release cycle. It carries no functional code or consensus changes, serving strictly as part of the software distribution pipeline.

#### [#37168: Update libmultiprocess subtree to fix IPC server crashes and disconnect races](https://github.com/bitcoin/bitcoin/pull/37168)
**Author:** [@ryanofsky](https://github.com/ryanofsky) | **[Maintenance & Tech Debt]** *(Activity: 7 review events)*
> This PR updates the libmultiprocess subtree to resolve IPC server crashes and disconnect races. It improves overall stability in multi-process configurations of Bitcoin Core.

**Technical Details:** The patch pulls in upstream updates to the libmultiprocess dependency, specifically targeting synchronization issues and race conditions in the Inter-Process Communication layer. By addressing these low-level disconnect and message handling bugs, it prevents unexpected daemon terminations when running with isolated processes like the wallet or GUI. This ensures robust process lifecycle management and cleaner error recovery during unexpected network or process teardowns.

#### [#37135: bench: construct transactions declaratively](https://github.com/bitcoin/bitcoin/pull/37135)
**Author:** [@yuvicc](https://github.com/yuvicc) | **[Maintenance & Tech Debt]** *(Activity: 6 review events)*
> This PR refactors the benchmark suite to construct transactions using declarative patterns. It improves benchmark readability and flexibility for performance testing.

**Technical Details:** The benchmarking code is updated to replace imperative transaction construction logic with declarative data structures or builder patterns. This separation of test data setup from execution logic allows benchmarks to define complex transaction topologies more clearly. It aids developers in writing precise performance tests for transaction evaluation and processing.

#### [#37131: test: Add more FindAndDelete script tests](https://github.com/bitcoin/bitcoin/pull/37131)
**Author:** [@sedited](https://github.com/sedited) | **[Maintenance & Tech Debt]** *(Activity: 6 review events)*
> Adds additional unit tests for script evaluation involving the `FindAndDelete` function. This increases test robustness for core transaction parsing logic.

**Technical Details:** This PR expands the test suite for script parsing by introducing a wider variety of test vectors targeting `FindAndDelete`, which strips specific public keys or signatures from script code during signature hashing (SIGHASH). By testing edge cases and malformed script patterns, it guards against consensus bugs or unintended behavior in script interpretation.

#### [#37100: fuzz: skip oversized scripts and transactions in ipc target](https://github.com/bitcoin/bitcoin/pull/37100)
**Author:** [@enochaz](https://github.com/enochaz) | **[Security & Consensus]** *(Activity: 5 review events)*
> This PR adds checks to the IPC target fuzzing harness to skip oversized scripts and transactions. It prevents memory exhaustion and improves the efficiency of the fuzzer.

**Technical Details:** The fuzz test target interacting via Inter-Process Communication (IPC) is updated with early-exit bounds checking on input payload sizes. By rejecting transactions and scripts that exceed predefined size limits before passing them to heavy parsing logic, the fuzzer avoids deep recursion or out-of-memory crashes. This increases fuzzing throughput and uncovers deeper logic bugs without getting blocked by trivial resource exhaustion.

#### [#36328: p2p: Reconsider package transactions that are immediately trimmed](https://github.com/bitcoin/bitcoin/pull/36328)
**Author:** [@instagibbs](https://github.com/instagibbs) | **[Network & Privacy]** *(Activity: 5 review events)*
> This PR enhances the mempool's ability to process transaction packages by reconsidering child transactions that were initially trimmed. It ensures that if their parent transactions are later accepted, these children are given another chance for inclusion, improving package relay reliability.

**Technical Details:** The change modifies the mempool's package handling mechanism. When a transaction package is received, child transactions might be temporarily dropped if they exceed current mempool limits or policy rules. This PR introduces a reconsideration queue or logic that re-evaluates these trimmed child transactions if their parent transactions are successfully added to the mempool. This prevents valid child transactions from being permanently discarded simply due to transient mempool conditions or arrival order, thereby improving the overall success rate of package inclusion and relay.

#### [#37181: [31.x] v31.4rc1](https://github.com/bitcoin/bitcoin/pull/37181)
**Author:** [@fanquake](https://github.com/fanquake) | **[Maintenance & Tech Debt]** *(Activity: 5 review events)*
> This PR prepares and tags the v31.4 release candidate 1 (rc1). It initiates the release testing phase for the 31.4 minor version.

**Technical Details:** Release candidate tagging involves updating version strings across the codebase, generating release notes, and cutting a tag to trigger the deterministic build process. Contributors and testers use this artifact to run final regression tests and verify bug fixes before the official release goes live. It is a standard operational procedure in Bitcoin Core's release cycle.

#### [#37178: ci: macOS and Windows cross-test follow-ups](https://github.com/bitcoin/bitcoin/pull/37178)
**Author:** [@willcl-ark](https://github.com/willcl-ark) | **[Maintenance & Tech Debt]** *(Activity: 5 review events)*
> This PR implements follow-up improvements for macOS and Windows cross-testing in the CI pipeline. It ensures more reliable build and test verification across different host operating systems.

**Technical Details:** Cross-compilation and cross-testing scripts are adjusted to fix minor platform-specific bugs or flaky test behaviors discovered in previous CI runs. The changes tweak environment setups and dependency caching mechanisms for Windows and macOS targets. This enhances the overall robustness of the continuous integration system.

#### [#36928: [31.x] Backports](https://github.com/bitcoin/bitcoin/pull/36928)
**Author:** [@fanquake](https://github.com/fanquake) | **[Maintenance & Tech Debt]** *(Activity: 5 review events)*
> This PR handles routine backports for the 31.x release branch. It cherry-picks necessary fixes and maintenance patches to maintain branch stability.

**Technical Details:** The pull request is a maintenance vehicle that applies a curated list of bug fixes and non-consensus improvements from the master branch onto the 31.x release branch. It ensures that the upcoming release maintains parity with critical bug fixes without introducing destabilizing new features. The changes are systematically reviewed to ensure they apply cleanly and do not alter the established release semantics.

#### [#36929: [30.x] Backports](https://github.com/bitcoin/bitcoin/pull/36929)
**Author:** [@fanquake](https://github.com/fanquake) | **[Maintenance & Tech Debt]** *(Activity: 5 review events)*
> This PR handles routine backports for the 30.x release branch. It applies essential bug fixes and maintenance updates to the stable release stream.

**Technical Details:** This bookkeeping PR aggregates safe-for-release bug fixes and documentation updates from master and backports them to the 30.x maintenance branch. It involves applying patches that resolve minor issues, build warnings, or test failures without altering consensus-critical paths. This guarantees that maintained stable versions receive necessary support and quality-of-life improvements.

#### [#37160: [32.x] Backport #36895](https://github.com/bitcoin/bitcoin/pull/37160)
**Author:** [@fanquake](https://github.com/fanquake) | **[Maintenance & Tech Debt]** *(Activity: 4 review events)*
> This PR backports PR #36895 to the v32.x maintenance branch. It ensures a specific fix or improvement is included in the upcoming release.

**Technical Details:** This is a targeted backport of a specific commit from the master branch into the 32.x release branch. It requires applying the patch, resolving any minor merge conflicts unique to the older codebase, and ensuring all regression tests pass. This practice keeps release branches up to date with necessary non-consensus fixes.

#### [#37172: test: fix unloaded wallet check in -getinfo test](https://github.com/bitcoin/bitcoin/pull/37172)
**Author:** [@naturalflavo](https://github.com/naturalflavo) | **[Maintenance & Tech Debt]** *(Activity: 4 review events)*
> This pull request fixes an unloaded wallet check within the functional test suite's `-getinfo` test. It ensures test reliability and prevents false-positive test failures.

**Technical Details:** The test harness script was checking the status of a wallet using an outdated assertion or method after the wallet had been explicitly unloaded. The fix updates the assertion to correctly handle the expected RPC error code or state reflecting an unloaded wallet. This prevents flaky tests in the CI pipeline by aligning the test logic with current wallet state behaviors.

#### [#37096: fuzz: eliminate cross-input state drift in FuzzedWallet](https://github.com/bitcoin/bitcoin/pull/37096)
**Author:** [@brunoerg](https://github.com/brunoerg) | **[Maintenance & Tech Debt]** *(Activity: 4 review events)*
> This PR eliminates cross-input state drift in the `FuzzedWallet` component. It ensures that fuzzing inputs remain isolated and reproducible.

**Technical Details:** Previously, the `FuzzedWallet` implementation could retain mutable state across separate fuzzing test cases, leading to dependent test paths and non-deterministic bug reports. This patch resets or properly scopes the wallet's internal accounting, transaction history, and key states at the start of each new fuzzing iteration. As a result, libFuzzer can explore edge cases more effectively without interference from prior execution paths.

#### [#37130: refactor: drop redundant `get()` calls on smart pointers](https://github.com/bitcoin/bitcoin/pull/37130)
**Author:** [@fanquake](https://github.com/fanquake) | **[Maintenance & Tech Debt]** *(Activity: 4 review events)*
> This PR refactors C++ code by removing unnecessary `.get()` calls on smart pointers throughout the codebase. It cleans up syntax and improves modern C++ idiom usage without altering any underlying runtime logic.

**Technical Details:** Smart pointers like `std::unique_ptr` and `std::shared_ptr` overload the member-access operator (`->`), making explicit calls to the `.get()` method redundant when accessing underlying object members or passing raw pointers. This patch systematically strips away these superfluous method invocations to streamline code readability and enforce cleaner modern C++ practices. The compiled machine code remains functionally identical.

#### [#37184: refactor: Remove some redundant/outdated Python (2) code](https://github.com/bitcoin/bitcoin/pull/37184)
**Author:** [@fanquake](https://github.com/fanquake) | **[Maintenance & Tech Debt]** *(Activity: 3 review events)*
> This PR cleans up the codebase by removing obsolete Python 2 code and redundant scripts. It reduces technical debt and simplifies the test framework maintenance.

**Technical Details:** Python 2 reached end-of-life years ago, and Bitcoin Core has largely transitioned to modern Python 3 standards. This PR sweeps through auxiliary scripts and test utilities to delete legacy Python 2 compatibility layers and dead code paths. Doing so prevents future maintenance confusion and ensures all helper scripts adhere to modern syntax standards.

#### [#37039: test: restore OP_CSV coverage in feature_csv_activation.py](https://github.com/bitcoin/bitcoin/pull/37039)
**Author:** [@theStack](https://github.com/theStack) | **[Maintenance & Tech Debt]** *(Activity: 3 review events)*
> Restores missing OP_CSV (CHECKSEQUENCEVERIFY) test coverage in the feature CSV activation integration test. This ensures robust regression testing for relative timelock consensus rules.

**Technical Details:** The test suite in `feature_csv_activation.py` had a gap where specific branches of OP_CSV coverage were inadvertently dropped or bypassed. This PR restores the test assertions and transaction validation checks for those specific opcode execution paths. It strengthens the test suite's ability to catch consensus regressions related to relative locktimes.

#### [#37162: depends: don't use glibc FPE extensions in Boost.Test on RISC-V](https://github.com/bitcoin/bitcoin/pull/37162)
**Author:** [@fanquake](https://github.com/fanquake) | **[Maintenance & Tech Debt]** *(Activity: 3 review events)*
> This PR fixes a build issue on RISC-V architectures by avoiding glibc Floating-Point Environment (FPE) extensions in Boost.Test. It ensures successful compilation in cross-compilation environments.

**Technical Details:** Certain glibc FPE extensions utilized by Boost.Test are unavailable or behave differently on the RISC-V architecture, causing build failures in the dependency chain. The patch modifies the dependency configuration to conditionally exclude or bypass these extensions when targeting RISC-V. This improves cross-compilation robustness for alternative hardware platforms without affecting runtime node behavior.

#### [#37054: lint: more copyright lint](https://github.com/bitcoin/bitcoin/pull/37054)
**Author:** [@fanquake](https://github.com/fanquake) | **[Maintenance & Tech Debt]** *(Activity: 3 review events)*
> This PR expands copyright header checks across the codebase. It ensures consistent adherence to project licensing standards.

**Technical Details:** The pull request updates the repository's linting infrastructure to enforce copyright year ranges and notice text more thoroughly. It automatically flags or fixes source files missing updated copyright declarations. This is a purely administrative change to maintain legal compliance and repository hygiene.

#### [#37123: doc: fix pre-push-hook reference in verify-commits](https://github.com/bitcoin/bitcoin/pull/37123)
**Author:** [@EkoEdyP](https://github.com/EkoEdyP) | **[Maintenance & Tech Debt]** *(Activity: 3 review events)*
> This PR corrects a broken path reference for the pre-push hook in the `verify-commits` documentation. It helps developers set up commit verification correctly.

**Technical Details:** The developer documentation for setting up cryptographic commit verification via `verify-commits` pointed to an outdated location for the Git pre-push hook script. This patch updates the documentation path to match the current repository layout. It prevents developer onboarding friction when configuring local security hooks.

#### [#37032: wallet: don't document or accept `solving_data` in `sendall`](https://github.com/bitcoin/bitcoin/pull/37032)
**Author:** [@fanquake](https://github.com/fanquake) | **[Wallet & User Tools]** *(Activity: 2 review events)*
> Removes documentation and acceptance of the obsolete `solving_data` parameter in the `sendall` RPC command. This cleans up the API interface by removing unsupported features.

**Technical Details:** The `solving_data` argument in the `sendall` RPC method was previously deprecated or non-functional, but still present in documentation and parser logic. This change strips out the parsing logic, argument validation, and reference documentation for `solving_data`. It prevents developer confusion and strictly aligns the RPC implementation with current supported parameters.

#### [#37052: [32.x] Backports](https://github.com/bitcoin/bitcoin/pull/37052)
**Author:** [@fanquake](https://github.com/fanquake) | **[Maintenance & Tech Debt]** *(Activity: 2 review events)*
> This PR backports a collection of fixes and improvements to the v32.x maintenance branch. It ensures stability by cherry-picking essential bug fixes into the release branch.

**Technical Details:** Maintenance backports involve selecting bug fixes or minor enhancements from the main development branch and applying them to a specific release branch. This ensures that users running stable releases receive critical fixes without needing to upgrade to an entirely new version. It helps maintain stability and backward compatibility across release cycles.

#### [#37188: ci: runs-on: macos-26](https://github.com/bitcoin/bitcoin/pull/37188)
**Author:** [@maflcko](https://github.com/maflcko) | **[Maintenance & Tech Debt]** *(Activity: 2 review events)*
> This PR updates the continuous integration (CI) configuration to use macOS-26 runners. It helps keep the test infrastructure modern and aligned with available runner environments.

**Technical Details:** The CI pipeline is updated by modifying GitHub Actions YAML configurations to target the `macos-26` runner environment. This change ensures that pull requests continue to build and test successfully on up-to-date macOS infrastructure. It addresses deprecation timelines of older runner images provided by hosting platforms.

#### [#37154: ci: Alpine 3.25](https://github.com/bitcoin/bitcoin/pull/37154)
**Author:** [@fanquake](https://github.com/fanquake) | **[Maintenance & Tech Debt]** *(Activity: 1 review events)*
> This PR updates the Continuous Integration (CI) environment to Alpine 3.25. It keeps the build and test pipelines up to date with modern Linux distributions.

**Technical Details:** The container definitions and CI runner configurations are updated to pull Alpine Linux version 3.25 as a base image. This ensures that Bitcoin Core's compilation and functional test suites are validated against newer toolchains, system libraries, and kernel interfaces provided by the updated distribution. It has no impact on production runtime binaries.

#### [#37090: ci: Try apt Retries config](https://github.com/bitcoin/bitcoin/pull/37090)
**Author:** [@maflcko](https://github.com/maflcko) | **[Maintenance & Tech Debt]** *(Activity: 1 review events)*
> This PR updates the Continuous Integration (CI) configuration to retry apt package installation commands upon failure. This reduces transient build failures caused by temporary network glitches in our test infrastructure.

**Technical Details:** The change introduces retry flags and configurations directly into the apt-get execution steps within the GitHub Actions or CI pipeline scripts. By mitigating sporadic external mirror timeouts and DNS resolution errors, it improves the overall reliability and developer experience of the build system. This is a purely operational change with no impact on the Bitcoin Core runtime binaries.

## 🔍 Under Review (Hot PRs)
The most actively discussed and reviewed open pull requests right now.

#### [#37017: wallet: Use `util::Expected` for fee bumping methods](https://github.com/bitcoin/bitcoin/pull/37017)
**Author:** [@rustaceanrob](https://github.com/rustaceanrob) | **[Wallet & User Tools]** *(Activity: 13 review events this week)*
> Refactors wallet fee bumping methods to use `util::Expected` for improved error handling. This enhances code safety and provides clearer error propagation during fee adjustment operations.

#### [#37113: PoC: PQSB-segwit locks in the wallet](https://github.com/bitcoin/bitcoin/pull/37113)
**Author:** [@fjahr](https://github.com/fjahr) | **[Strategic Initiatives]** *(Activity: 10 review events this week)*
> Introduces a Proof-of-Concept for Post-Quantum Signature Scheme (PQSB) segwit locks within the wallet. This represents preliminary research into future-proofing Bitcoin against quantum computing threats.

#### [#37156: wallet: Unload already-reloaded wallet before deleting its files on failed migration](https://github.com/bitcoin/bitcoin/pull/37156)
**Author:** [@pappgergely012](https://github.com/pappgergely012) | **[Wallet & User Tools]** *(Activity: 9 review events this week)*
> Fixes a wallet cleanup bug during failed migrations by ensuring the wallet is unloaded beforehand. This prevents file locking or state corruption issues for users attempting wallet upgrades.

#### [#37187: [32.x] v32.2rc1](https://github.com/bitcoin/bitcoin/pull/37187)
**Author:** [@fanquake](https://github.com/fanquake) | **[Maintenance & Tech Debt]** *(Activity: 9 review events this week)*
> Performs release-related administrative updates for version 32.2 release candidate 1. This is a routine bookkeeping PR managed by release maintainers.

#### [#35774: ci: test cross-built macos arm64 binaries](https://github.com/bitcoin/bitcoin/pull/35774)
**Author:** [@willcl-ark](https://github.com/willcl-ark) | **[Maintenance & Tech Debt]** *(Activity: 9 review events this week)*
> Adds continuous integration testing for cross-built macOS ARM64 binaries. This improves release engineering coverage for Apple Silicon hardware architectures.

## 🗓️ Dev Meeting
Summary of the core dev IRC meeting on 2026-12-10 with 22 participants.

- Fuzzing WG Update: eugenesiegel reported experimenting with feeding fuzzamoto traces into TLA+ models. marcofleon is building a P2P workload for Antithesis under the oss-garage organization and exploring TLA+
- Kernel WG Update: sedited shared a tool (tlac) designed for faster TLA+ model checking to assist formal methods exploration in Bitcoin Core
- QML GUI WG Update: johnny9dev reported ongoing work integrating QML GUI changes into the staging branch
- Point Releases: fanquake proposed and initiated point releases for v32.2rc1 (PR 37187), v31.4rc1 (PR 37181), and v30.6rc1 (PR 37183) following ongoing backporting
- Automation and Contribution Policy: Discussion on DrahtBot (PR 94) aggressively closing PRs from first-time contributors and the resulting burden on maintainers to review contested claims

**Action Items:**
- Review point release candidates PR 37187 (v32.2rc1), PR 37181 (v31.4rc1), and PR 37183 (v30.6rc1) coordinated by fanquake
- Review ASMap PRs 37004 and 36994 opened by l0rinc
- Consider moving dormant work to draft status and address stale issue tracking to mitigate auto-close friction from DrahtBot

## 🗣️ Research & Governance
Top active threads across mailing lists and research forums.

### [Design for a Bitcoin cryptography upgrade](https://delvingbitcoin.org/t/design-for-a-bitcoin-cryptography-upgrade/3338/1)
**Source:** Delving | **Started By:** {'username': 'Antoine Poinsot', 'uuid': 'can_antoine_poinsot'} | **Messages:** 218
> Bitcoin developers are discussing how to safely adopt new cryptographic curves to future-proof the network against advanced threats. The goal is to protect user funds while avoiding critical security flaws from improper key reuse.

**Technical Details:** The thread evaluates proposals for integrating alternative curves like P-521 alongside secp256k1 for upcoming BIP drafts, while debating whether to adopt larger curves immediately or defer post-quantum solutions. Pieter Wuille strongly cautions against reusing private keys across disparate cryptographic schemes due to severe cross-protocol vulnerabilities and mismatched bit lengths. Developers are also weighing the feasibility of uncharted multi-curve implementations against existing consensus standards. The architectural challenge centers on establishing secure key-management paradigms before any code standardization can proceed.

### [The need for an expectation of ECC disabling in new output types](https://delvingbitcoin.org/t/the-need-for-an-expectation-of-ecc-disabling-in-new-output-types/3485/1)
**Source:** Delving | **Started By:** {'username': 'Pieter Wuille', 'uuid': 'can_pieter_wuille'} | **Messages:** 95
> Bitcoin developers are debating how to secure our digital money against future computer breakthroughs. The discussion focuses on creating safety mechanisms to protect users even if they aren't paying attention.

**Technical Details:** The debate centers on the necessity and architectural design of a 'Tripwire' mechanism within a proposed cryptography upgrade to transition away from secp256k1. Critics argue that safety thresholds are inherently arbitrary and fail to account for poor user key hygiene. Proponents emphasize that relying solely on proactive user migration is unrealistic due to widespread ecosystem denial and lax security habits. The core challenge is balancing automated protocol-level protections against the subjective and contentious nature of defining acceptable risk thresholds.

### [Why Bitcoin needs to move off secp256k1 quickly](https://delvingbitcoin.org/t/why-bitcoin-needs-to-move-off-secp256k1-quickly/3588/1)
**Source:** Delving | **Started By:** {'username': 'Tim Ruffing', 'uuid': 'can_tim_ruffing'} | **Messages:** 44
> Bitcoin developers are closely evaluating a newly discovered theoretical threat to the standard cryptographic curves securing digital wallets. The discussion focuses on whether recent outside research indicates an immediate risk to user funds and how proactively the network should respond.

**Technical Details:** The thread evaluates the practical feasibility of a newly surfaced cryptographic attack against elliptic curves like secp256k1 and ed25519. Participants debate whether recent results from AI labs and intelligence agency assessments imply imminent replication by other advanced threat actors. A central point of contention is how to interpret industry-wide deprecations and NSA phrasing regarding timeline horizons. Ultimately, developers are weighing whether current security assumptions remain sound or if contingency planning for curve migration needs to be accelerated.

### [Hashcover: safeguard ECC break with mimimal change](https://delvingbitcoin.org/t/hashcover-safeguard-ecc-break-with-mimimal-change/3559/1)
**Source:** Delving | **Started By:** {'username': "James O'Beirne", 'uuid': 'can_james_o_beirne'} | **Messages:** 33
> Developers are discussing Hashcover, a lightweight security upgrade designed to protect Bitcoin against potential future vulnerabilities in its underlying cryptography. The goal is to safeguard user funds proactively with minimal disruption to the network.

**Technical Details:** The thread evaluates the Hashcover proposal as a minimalist safeguard against hypothetical elliptic curve cryptography weaknesses. Recent debate focuses on whether to expand the proposal by including the P-521 curve, with contributors like jamesob warning against the added complexity and debate it would introduce. Meanwhile, participants like Khaled J and Kaixuan Zhang analyze the practical impact on exposed public keys and whether economic incentives would naturally drive users to migrate. Ultimately, the community is weighing the security benefits of curve diversification against the governance and architectural risks of expanding scope.

### [Separate leaf types for ECC and PQC scripts](https://delvingbitcoin.org/t/separate-leaf-types-for-ecc-and-pqc-scripts/3288/2)
**Source:** Delving | **Started By:** {'username': 'Pieter Wuille', 'uuid': 'can_pieter_wuille'} | **Messages:** 22
> Bitcoin developers are discussing how to secure Bitcoin against future quantum computers. They are weighing the benefits of combining current cryptography with new quantum-resistant methods to protect users' funds.

**Technical Details:** The debate centers on whether post-quantum upgrades should use pure post-quantum cryptography (PQC) or hybrid ECC+PQC schemes. Pieter Wuille highlights the inherent security trade-offs of continuing ECC usage, while Shinobi proposes implementing new ECC opcodes aliased with tripwire mechanisms. Adam Gibson questions the symmetry of this approach, specifically asking if a reverse tripwire is needed if the PQC scheme fails first. The architectural challenge requires deciding how wallets and consensus rules will handle multi-layered security dependencies and potential cryptographic failures.

## 🏆 Contributor Shoutouts
### 🎉 First-Time Merges
Welcome to the codebase: [@LakshyaBagani](https://github.com/LakshyaBagani), [@naturalflavo](https://github.com/naturalflavo)

### ✍️ Top Authors
The most active PR authors this week: [@fanquake](https://github.com/fanquake), [@willcl-ark](https://github.com/willcl-ark), [@rkrux](https://github.com/rkrux), [@yuvicc](https://github.com/yuvicc), [@maflcko](https://github.com/maflcko)

### 🕵️ Top Reviewers
Providing critical review and testing: [@maflcko](https://github.com/maflcko), [@hebasto](https://github.com/hebasto), [@fanquake](https://github.com/fanquake), [@willcl-ark](https://github.com/willcl-ark), [@achow101](https://github.com/achow101)
