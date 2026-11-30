# 📰 This Week in Bitcoin (2026-11-23 to 2026-11-29)

## 📌 The TL;DR
- Significant technical discussions are advancing on the integration of post-quantum cryptography, exploring how to handle PQ signatures within the script stack and evaluating specific proposals like SHRINCS for future-proofing Bitcoin's security.
- Core architectural improvements continue, notably with the modularization of the wallet by extracting legacy migration logic and a fundamental change to how witness stacks are stored in `CScriptWitness`, enhancing maintainability and preparing for future protocol extensions.

## 🚢 Core Code (Merged This Week)
The most critical pull requests merged into Bitcoin Core, ordered by community review activity.

#### [#36716: net: only monitor select exceptions while connecting](https://github.com/bitcoin/bitcoin/pull/36716)
**Author:** [@Sjors](https://github.com/Sjors) | **[Network & Privacy]** *(Activity: 45 review events)*
> This PR refines the networking code to only monitor specific, expected exceptions during the peer connection process. This improves the robustness of the connection logic by preventing the masking of unexpected errors.

**Technical Details:** The modification targets the exception handling blocks within the peer connection establishment routines in the networking layer. Instead of a broad `catch(...)` or similar, the code is updated to specifically catch and handle only known and anticipated exceptions (e.g., `std::system_error` with specific error codes related to network issues). This ensures that truly unexpected errors are not silently caught and ignored, allowing for better debugging and more resilient error recovery.

#### [#34909: wallet, refactor: modularise wallet by extracting out legacy wallet migration](https://github.com/bitcoin/bitcoin/pull/34909)
**Author:** [@rkrux](https://github.com/rkrux) | **[Maintenance & Tech Debt]** *(Activity: 33 review events)*
> This PR refactors the wallet codebase by extracting legacy wallet migration functionality into a separate module, improving modularity and maintainability. This separation of concerns makes the wallet code cleaner and easier to develop future features upon.

**Technical Details:** This PR implements a significant refactoring within the `wallet` module by identifying and isolating all code related to legacy wallet migration. This involves creating new files or namespaces specifically for these legacy operations and abstracting them away from the core wallet logic. The goal is to reduce interdependencies, improve the overall architectural clarity, and pave the way for easier development of new wallet features and potentially a future default wallet format.

#### [#36895: Keep witness stacks in serialized form in CScriptWitness](https://github.com/bitcoin/bitcoin/pull/36895)
**Author:** [@sipa](https://github.com/sipa) | **[Performance & Optimization]** *(Activity: 29 review events)*
> This PR optimizes the storage of witness stacks within `CScriptWitness` by keeping them in their serialized form. This reduces redundant serialization/deserialization operations, leading to performance improvements and potentially lower memory overhead.

**Technical Details:** `CScriptWitness` stores the witness data for a transaction input. Previously, this data might have been stored in a parsed form, requiring re-serialization for hashing or network transmission. By storing it directly in its serialized byte-array form, this change avoids unnecessary parsing and re-serialization, improving efficiency for operations that frequently access witness data.

#### [#34193: wallet: make migration more robust against failures](https://github.com/bitcoin/bitcoin/pull/34193)
**Author:** [@furszy](https://github.com/furszy) | **[Wallet & User Tools]** *(Activity: 22 review events)*
> This PR improves the reliability of wallet migrations, making them more robust against unexpected failures. This ensures users' wallets are safer and less prone to data loss or corruption during upgrades.

**Technical Details:** The change likely enhances the existing wallet migration process by implementing more resilient mechanisms, possibly involving atomic updates or a robust recovery strategy. This minimizes the risk of leaving the wallet in an inconsistent or corrupt state if an error occurs mid-migration, by either completing the migration successfully or reverting cleanly.

#### [#35474: node: move index ownership to NodeContext](https://github.com/bitcoin/bitcoin/pull/35474)
**Author:** [@w0xlt](https://github.com/w0xlt) | **[Maintenance & Tech Debt]** *(Activity: 17 review events)*
> This PR moves index ownership into the central NodeContext structure, improving architectural modularity. It decouples index lifecycle management from global variables.

**Technical Details:** The patch transitions the ownership and initialization lifecycle of chainstate indexes from disparate global scopes into the NodeContext container. This architectural refactoring makes the node components more testable and modular by encapsulating state within the primary context object passed across subsystems. Initialization and shutdown sequences are updated to properly allocate and destroy indexes via the context lifecycle.

#### [#36293: contrib: exclude inactive keys from the binary quorum by default](https://github.com/bitcoin/bitcoin/pull/36293)
**Author:** [@l0rinc](https://github.com/l0rinc) | **[Maintenance & Tech Debt]** *(Activity: 14 review events)*
> Excludes inactive keys from binary quorums by default in contrib scripts. This hardens operational tooling and reduces unnecessary attack surfaces.

**Technical Details:** Updates contributor scripts to filter out inactive public keys when generating binary quorums. By default, keys that are marked inactive or retired are omitted from the quorum participation list. This prevents stale keys from being inadvertently included in administrative multisig or threshold operations.

#### [#35756: cmake: De-duplicate libraries where possible](https://github.com/bitcoin/bitcoin/pull/35756)
**Author:** [@hebasto](https://github.com/hebasto) | **[Maintenance & Tech Debt]** *(Activity: 13 review events)*
> This PR de-duplicates library dependencies within the CMake build system to clean up configuration overhead. It helps streamline the compilation process for developers building Bitcoin Core from source.

**Technical Details:** The CMake configuration files were audited to identify and eliminate redundant library inclusions and repeated link targets. By optimizing target link lists, the build system avoids passing identical libraries multiple times to the linker. This reduces unnecessary build system complexity and slightly improves CMake generation performance.

#### [#35765: depends: keep local source archives in WORK_PATH](https://github.com/bitcoin/bitcoin/pull/35765)
**Author:** [@willcl-ark](https://github.com/willcl-ark) | **[Maintenance & Tech Debt]** *(Activity: 12 review events)*
> This PR modifies the `depends` system to retain local source archives of external dependencies within the `WORK_PATH` directory. This improves the build process by enabling offline builds and speeding up subsequent dependency compilations.

**Technical Details:** The change alters the behavior of the `depends` build system, specifically how it handles downloaded source tarballs for external libraries. Previously, these archives might have been removed after extraction or stored in a temporary location. This PR ensures they are persistently stored within the `WORK_PATH` directory, allowing the `depends` system to reuse them for future builds without re-downloading, which is particularly beneficial for developers working offline or needing to rebuild frequently.

#### [#36109: test: fix coinbases built on arbitrary parents](https://github.com/bitcoin/bitcoin/pull/36109)
**Author:** [@l0rinc](https://github.com/l0rinc) | **[Maintenance & Tech Debt]** *(Activity: 11 review events)*
> Fixes coinbases constructed on arbitrary parents in test frameworks. This ensures test scenarios accurately reflect consensus constraints.

**Technical Details:** Corrects the construction logic for coinbase transactions built on top of non-standard or arbitrary parent blocks within the testing framework. Previously, assumptions about parent block topology could lead to invalid test blocks or unintended validation failures. This fix allows tests to cleanly exercise edge cases involving unconventional block trees.

#### [#36818: seeds: drop 21.ninja as a makeseeds source](https://github.com/bitcoin/bitcoin/pull/36818)
**Author:** [@0xB10C](https://github.com/0xB10C) | **[Network & Privacy]** *(Activity: 10 review events)*
> This PR removes `21.ninja` from the list of sources used to generate DNS seeds for Bitcoin Core. This ensures that the project relies on active and reliable seed providers for initial peer discovery.

**Technical Details:** The modification involves removing the `21.ninja` domain from the `makeseeds` script or configuration files. This script is responsible for querying various DNS seed providers to generate the hardcoded seed nodes included in Bitcoin Core releases. By dropping this source, the project avoids relying on potentially defunct or unreliable seed providers, improving the robustness of initial peer discovery.

#### [#36773: doc: fix up some release notes](https://github.com/bitcoin/bitcoin/pull/36773)
**Author:** [@fanquake](https://github.com/fanquake) | **[Maintenance & Tech Debt]** *(Activity: 10 review events)*
> This PR fixes formatting and errors in the release notes documentation. It ensures accurate documentation for users and developers tracking the release cycle.

**Technical Details:** The pull request modifies text files under the documentation directory to correct typos, formatting, and outdated descriptions. No codebase files, build flags, or operational logic are altered in this patch. Reviewers verified the text adjustments against the actual changes included in the release cycle.

#### [#36958: test: drop `jinja2` dependency from `combine_logs.py`](https://github.com/bitcoin/bitcoin/pull/36958)
**Author:** [@fanquake](https://github.com/fanquake) | **[Maintenance & Tech Debt]** *(Activity: 8 review events)*
> Drops the jinja2 dependency from the combine_logs.py test utility. This simplifies the test environment requirements by removing an external Python package.

**Technical Details:** The PR refactors combine_logs.py to eliminate its reliance on the jinja2 template engine. String formatting or native Python constructs are likely used instead to generate log outputs. This reduces the number of external Python dependencies required to run the Bitcoin Core test suite, easing developer onboarding and CI environment setup.

#### [#36709: guix: compute --build triplet when lowering, not at load time](https://github.com/bitcoin/bitcoin/pull/36709)
**Author:** [@jespada](https://github.com/jespada) | **[Maintenance & Tech Debt]** *(Activity: 8 review events)*
> Fixes Guix build triplet computation timing to happen during lowering rather than at load time. This improves the robustness of the reproducible build system.

**Technical Details:** The Guix build script evaluation order was adjusted so that target triplets are computed lazily or at the lowering phase rather than eagerly when files are initially loaded. This prevents premature evaluation issues where environment variables or build configurations might not be fully populated. It ensures deterministic and correct cross-compilation target identification across different host architectures.

#### [#36908: mining: avoid checkBlock crash when chain has no tip](https://github.com/bitcoin/bitcoin/pull/36908)
**Author:** [@danielabrozzoni](https://github.com/danielabrozzoni) | **[Security & Consensus]** *(Activity: 7 review events)*
> This PR prevents a node crash when processing block checks while the chain lacks an active tip. It improves the robustness of block validation handling during unusual startup or synchronization states.

**Technical Details:** The checkBlock routine is updated to explicitly check whether the active chain state contains a valid tip before performing dependent operations. Previously, missing tip states could lead to null pointer dereferences or unhandled assertion failures during validation. By introducing a guard clause, the mining subsystem safely aborts or handles the edge case without terminating the process.

#### [#36916: test: avoid BSD ephemeral-port collisions in HTTP clients](https://github.com/bitcoin/bitcoin/pull/36916)
**Author:** [@willcl-ark](https://github.com/willcl-ark) | **[Maintenance & Tech Debt]** *(Activity: 7 review events)*
> This PR fixes a testing issue on BSD-based systems by preventing ephemeral-port collisions in HTTP client tests. This improves the reliability and stability of the test suite on these platforms.

**Technical Details:** The modification addresses a specific issue where rapid creation and destruction of HTTP client connections in tests on BSD systems could lead to ephemeral port reuse before the OS fully releases them, causing test failures. The fix likely involves introducing delays, retries, or using specific socket options to mitigate these collisions, ensuring tests pass consistently across different operating systems.

#### [#36982: test: handle mainnet logs in `combine_logs.py`](https://github.com/bitcoin/bitcoin/pull/36982)
**Author:** [@l0rinc](https://github.com/l0rinc) | **[Maintenance & Tech Debt]** *(Activity: 7 review events)*
> Enhances combine_logs.py to properly handle mainnet logs. This improves the diagnostic utility of log combination tools for production network scenarios.

**Technical Details:** The combine_logs.py script was updated to parse, sort, and interleave mainnet log formats correctly alongside existing regression and testnet log handling. This involves adjusting timestamp parsing regexes and node directory structures expected by the script. Consequently, developers can more easily analyze complex multi-node integration test failures running on mainnet-like parameter sets.

#### [#36966: bench: fix `InputType` ODR violation](https://github.com/bitcoin/bitcoin/pull/36966)
**Author:** [@fanquake](https://github.com/fanquake) | **[Maintenance & Tech Debt]** *(Activity: 7 review events)*
> Fixes a One Definition Rule (ODR) violation in the benchmarking harness. This prevents potential undefined behavior during linking.

**Technical Details:** Resolves an ODR violation related to the `InputType` symbol within the benchmark binaries. The fix typically involves properly scoping, internalizing, or correctly declaring symbols shared across translation units to adhere to the C++ One Definition Rule. This ensures cross-platform compilation stability and avoids silent linker bugs.

#### [#36921: test: fix `mining_prioritisetransaction` check that always passes](https://github.com/bitcoin/bitcoin/pull/36921)
**Author:** [@w0xlt](https://github.com/w0xlt) | **[Maintenance & Tech Debt]** *(Activity: 6 review events)*
> This PR corrects a flaw in a test for `mining_prioritisetransaction` where the check always passed, rendering it ineffective. The fix ensures the test accurately verifies the intended behavior of transaction prioritization for mining.

**Technical Details:** The change targets a specific assertion or condition within a test case for the `prioritisetransaction` RPC. The original check was incorrectly formulated or lacked the necessary conditions to actually fail when the `prioritisetransaction` logic was not working as expected. The fix involves refining the test's assertion logic to correctly validate the impact of `prioritisetransaction` on transaction selection for block templates, ensuring the test provides meaningful coverage.

#### [#36967: lint: check copyright headers](https://github.com/bitcoin/bitcoin/pull/36967)
**Author:** [@fanquake](https://github.com/fanquake) | **[Maintenance & Tech Debt]** *(Activity: 6 review events)*
> This PR introduces a new linting check to ensure all source files have correct and consistent copyright headers. This helps maintain code ownership clarity and project standards.

**Technical Details:** The change involves modifying the project's linting configuration or adding a new script to the CI pipeline. This new check will scan source code files to verify the presence and correctness of copyright headers, typically looking for specific patterns or dates. Files failing this check will now trigger a linting error, enforcing a consistent code style and legal attribution.

#### [#36950: test, bench: construct inputs/outputs declaratively in descriptor, bip352, group_outputs and ephemeral spends](https://github.com/bitcoin/bitcoin/pull/36950)
**Author:** [@yuvicc](https://github.com/yuvicc) | **[Maintenance & Tech Debt]** *(Activity: 6 review events)*
> Improves test and benchmark code by constructing inputs and outputs declaratively across multiple modules. This makes test setup cleaner and more readable.

**Technical Details:** Refactors test and benchmark suites—specifically targeting descriptor, bip352, group_outputs, and ephemeral spends modules—to use declarative data structures for transaction input and output generation. By replacing imperative setup boilerplate with declarative initializers, the code becomes less error-prone and easier to extend. This standardizes how test vectors and mock transactions are instantiated.

#### [#36957: doc: add 389 (multipath) and 394 (rawtr) to bips.md](https://github.com/bitcoin/bitcoin/pull/36957)
**Author:** [@jeanpablojp](https://github.com/jeanpablojp) | **[Maintenance & Tech Debt]** *(Activity: 4 review events)*
> This PR updates the `bips.md` documentation file to include references to BIP 389 (Multipath Payments) and BIP 394 (rawtr). This keeps the project's BIP documentation current and comprehensive.

**Technical Details:** The change involves editing the `bips.md` markdown file to add entries for BIP 389 and BIP 394. This typically includes the BIP number, title, and potentially a link to the official BIP specification. This ensures that the project's internal documentation accurately reflects relevant Bitcoin Improvement Proposals.

#### [#36830: test: make `tx_mempool_block_doublespend` cases independent](https://github.com/bitcoin/bitcoin/pull/36830)
**Author:** [@alexanderwiederin](https://github.com/alexanderwiederin) | **[Maintenance & Tech Debt]** *(Activity: 4 review events)*
> Refactors tx_mempool_block_doublespend integration test cases to be completely independent. This reduces flaky test behavior.

**Technical Details:** The python functional test `tx_mempool_block_doublespend.py` was updated to isolate test scenarios so they no longer share mutable node state across sub-tests. Each test case now initializes or resets its mempool and blockchain state independently. This eliminates ordering dependencies and makes CI test runs significantly more reliable.

#### [#36782: doc: fix comments referring to nonexistent functions](https://github.com/bitcoin/bitcoin/pull/36782)
**Author:** [@fanquake](https://github.com/fanquake) | **[Maintenance & Tech Debt]** *(Activity: 4 review events)*
> Fixes code comments that reference nonexistent functions. This improves codebase documentation clarity for developers.

**Technical Details:** Scans and corrects stale docstrings and inline source code comments that point to legacy or renamed functions which no longer exist in the codebase. Removing these phantom references reduces confusion during code reviews and architectural audits. It is a purely documentation-focused maintenance task.

#### [#36936: ci: add `CMAKE_LINK_WARNING_AS_ERROR` to macOS jobs](https://github.com/bitcoin/bitcoin/pull/36936)
**Author:** [@fanquake](https://github.com/fanquake) | **[Maintenance & Tech Debt]** *(Activity: 3 review events)*
> Enables strict warning-to-error compilation flags for macOS CI jobs. This prevents new compiler warnings from creeping into Apple builds.

**Technical Details:** Adds the `CMAKE_LINK_WARNING_AS_ERROR` flag to the CI configuration pipelines targeting macOS. This ensures that any linker warnings generated during the build process are treated as fatal errors, forcing developers to address deprecations and misconfigurations immediately. It improves overall code health across different operating systems.

#### [#37000: docs: update asmap-data URL with new github org](https://github.com/bitcoin/bitcoin/pull/37000)
**Author:** [@jurraca](https://github.com/jurraca) | **[Maintenance & Tech Debt]** *(Activity: 2 review events)*
> This PR updates the documentation to reflect a new GitHub organization for the `asmap-data` repository. This ensures users can find the correct source for `asmap` data.

**Technical Details:** The change involves modifying the `asmap-data` URL within the project's documentation files, specifically updating the GitHub organization hosting the repository. This is a straightforward text change in relevant markdown or configuration files to point to the new location, ensuring documentation accuracy.

#### [#36863: test: fix wallet tests that check the wrong wallet](https://github.com/bitcoin/bitcoin/pull/36863)
**Author:** [@w0xlt](https://github.com/w0xlt) | **[Maintenance & Tech Debt]** *(Activity: 2 review events)*
> This PR fixes a bug in the wallet test suite where tests inadvertently checked assertions against the incorrect wallet instance. It ensures test reliability and prevents false positives or negatives during CI runs.

**Technical Details:** The python-based functional tests for the wallet were refactored to correctly scope wallet handles when querying balances or transaction histories. Prior to this fix, tests could query a default or previously loaded wallet instead of the newly instantiated test wallet, masking potential regression bugs. The updated assertions explicitly target the intended wallet context for accurate verification.

## 🔍 Under Review (Hot PRs)
The most actively discussed and reviewed open pull requests right now.

#### [#36716: net: only monitor select exceptions while connecting](https://github.com/bitcoin/bitcoin/pull/36716)
**Author:** [@Sjors](https://github.com/Sjors) | **[Network & Privacy]** *(Activity: 29 review events this week)*
> This PR refines the networking code to only monitor specific, expected exceptions during the peer connection process. This improves the robustness of the connection logic by preventing the masking of unexpected errors.

#### [#36895: Keep witness stacks in serialized form in CScriptWitness](https://github.com/bitcoin/bitcoin/pull/36895)
**Author:** [@sipa](https://github.com/sipa) | **[Performance & Optimization]** *(Activity: 16 review events this week)*
> This PR optimizes the storage of witness stacks within `CScriptWitness` by keeping them in their serialized form. This reduces redundant serialization/deserialization operations, leading to performance improvements and potentially lower memory overhead.

#### [#36318: validation: Ensure Invalid ValidationState has result](https://github.com/bitcoin/bitcoin/pull/36318)
**Author:** [@optout21](https://github.com/optout21) | **[Maintenance & Tech Debt]** *(Activity: 10 review events this week)*
> This PR ensures that any `ValidationState` marked as invalid always contains a specific error result. This improves the robustness and clarity of error reporting within the validation subsystem.

#### [#36870: mining: use steady clock for waitNext timeout](https://github.com/bitcoin/bitcoin/pull/36870)
**Author:** [@ViniciusCestarii](https://github.com/ViniciusCestarii) | **[Performance & Optimization]** *(Activity: 9 review events this week)*
> This PR improves the reliability of the mining process by using a steady clock for internal timeouts. This ensures that block template updates and transaction processing are not negatively affected by system clock adjustments.

#### [#34534: rpc: Manual prune lock management (Take 2)](https://github.com/bitcoin/bitcoin/pull/34534)
**Author:** [@fjahr](https://github.com/fjahr) | **[Wallet & User Tools]** *(Activity: 8 review events this week)*
> This PR introduces new RPC commands for manual management of the prune lock, allowing advanced users to control when blocks can be pruned. This provides greater flexibility for node operators in managing disk space and data retention policies.

## 🗓️ Dev Meeting
Summary of the core dev IRC meeting on 2026-11-26 with 19 participants.

- Kernel WG Update & Formal Verification (sedited): Test improvements still being worked on (PR 36692). sedited is designing a new validation engine. Also, sedited has been using clankers to write TLA+ specifications for code review and writing, which uncovered bugs. Shared Antithesis blog post on verifying formal models.
- QA WG Update (brunoerg): `bcore-mutation-rag` (historical-bug-based mutation testing using LLMs, RAG, embedding) is being developed. `bcore-mutation-plan` (automating mutation testing for PRs) is being worked on with viniciuscestarii. Ephyra (agentic property-based testing) is being tried on the codebase, finding interesting bugs, with initial use for cluster mempool and TxGraph.
- BIP Editors Discussion (fanquake): 2 new BIP editors have been proposed (Edil & Daniela). Discussion is open on the `bitcoindev` mailing list.
- BIP 54 Implementation (fanquake): Increased activity in PR 35793 (Implement BIP 54 (Consensus Cleanup) without mainnet activation by darosior). Code appears stable, with nits/changes punted to followups. Call for review and testing on Testnet 5.
- Mainnet Seeds (fanquake): PR 36818 (seeds: drop 21.ninja as a makeseeds source by 0xB10C) pointed out a potential single current source of mainnet seeds. If Virtu doesn't return, a new seed will be needed for v33 and backported to release branches. willcl-ark was mentioned as running infra; call for other volunteers.
- Anthropics OSS Scanner (fanquake): Bitcoin Core is enrolled in Anthropics oss-scanner. An initial report has been received, detailing 10 medium and 23 low-severity findings (mixture of new and known issues). Developers are working through the report, which is considered high quality.

**Action Items:**
- Review/weigh in on BIP editor proposals (Edil & Daniela) on the `bitcoindev` mailing list.
- Review/test PR 35793 (BIP 54 implementation) on Testnet 5.
- Volunteer to run a mainnet seed in PR 36818 if running infra.
- Work through Anthropics OSS scanner report findings.

## 🗣️ Research & Governance
Top active threads across mailing lists and research forums.

### [Handling PQ signatures on the stack](https://delvingbitcoin.org/t/handling-pq-signatures-on-the-stack/3128/1)
**Source:** Delving | **Started By:** {'username': 'conduition', 'uuid': 'auto_conduition'} | **Messages:** 6
> This initiative seeks to enhance Bitcoin's scripting capabilities, making it more efficient and flexible for handling larger data elements. This could unlock new possibilities for complex transactions and applications on the network.

**Technical Details:** The initial PR proposes refactoring the script interpreter to store stack elements as reference-counted objects, a foundational step for optimizing large stack element handling. The latest discussion introduces a debate on opcode blacklisting, specifically for `OP_DUP`. An alternative is suggested for duplicating elements larger than 520 bytes: requiring the witness to contain the element twice, then using `OP_ROLL 1 OP_SWAP` as a workaround, rather than relying on an unrestricted `OP_DUP` for large data.

### [Exploiting Wallet Rebroadcast to Link Addresses to Node IPs and More](https://delvingbitcoin.org/t/exploiting-wallet-rebroadcast-to-link-addresses-to-node-ips-and-more/3123/1)
**Source:** Delving | **Started By:** {'username': 'Abubakar Sadiq Ismail', 'uuid': 'can_abubakar_sadiq_ismail'} | **Messages:** 4
> Bitcoin Core developers are discussing ways to protect user transaction privacy from active network spying. The goal is to make it harder for malicious observers to figure out where a transaction originally came from.

**Technical Details:** The discussion evaluates PR 36482 and its effectiveness against transaction source deanonymization attacks, such as those inspired by LinkingLion. Abubakar Sadiq Ismail and mzumsande analyze an adaptive variant of the attack, concluding that the current pull request only marginally increases the attacker's cost rather than preventing the exploit. The participants are weighing whether this minor cost increase is sufficient or if a more robust architectural defense is required to mitigate probabilistic source-linking.

### [Re: [bitcoindev] RFC: Two years of BIP Editing, time for some new faces?](https://gnusha.org/pi/bitcoindev/76a6341d-c327-4dec-b4b6-991c6c9551a9n@googlegroups.com)
**Source:** Mailing List | **Started By:** {'username': 'Jean Pablo', 'uuid': 'auto_jean_pablo'} | **Messages:** 2
> The Bitcoin community is actively strengthening the team responsible for reviewing and documenting future improvements, ensuring high standards for new features. This proactive effort helps maintain the quality and reliability of Bitcoin's development process.

**Technical Details:** The Bitcoin community is addressing the need for additional BIP editors to maintain the quality and consistency of Bitcoin Improvement Proposals. Jean Pablo, author of BIP 394 (rawtr() descriptor) and contributor to BIP 360, has volunteered for the role. The ongoing discussion, previously highlighted by Murch, emphasizes 'refreshing the team' rather than lowering expectations, signaling a commitment to rigorous standards for BIP documentation and review. This initiative aims to streamline the BIP process and ensure timely, high-quality updates to Bitcoin's protocol specifications.

### [SHRINCS: 324-byte stateful post-quantum signatures with static backups](https://delvingbitcoin.org/t/shrincs-324-byte-stateful-post-quantum-signatures-with-static-backups/2158/23)
**Source:** Delving | **Started By:** {'username': 'Jonas Nick', 'uuid': 'can_jonas_nick'} | **Messages:** 2
> Developers are exploring stateful hash-based signature schemes to make certain types of cryptographic signatures much more efficient. This could improve overall wallet and transaction efficiency for specific use cases.

**Technical Details:** The discussion focuses on integrating stateful hash-based signature schemes, which offer high efficiency when public key signature volume remains restricted. The primary architectural challenge centers on safe state management to prevent catastrophic key reuse vulnerabilities. Developers are analyzing how to safely track and persist state across restarts without introducing consensus risks or severe user friction. The path forward requires establishing robust state synchronization and update mechanisms tailored to Bitcoin's trustless environment.

### [Re: [bitcoindev] RFC: Two years of BIP Editing, time for some new faces?](https://gnusha.org/pi/bitcoindev/3509edd4-e522-44f0-9a6e-f6f44d66bd55n@googlegroups.com)
**Source:** Mailing List | **Started By:** {'username': 'plebhash', 'uuid': 'auto_plebhash'} | **Messages:** 2
> The project is seeing strong contributions in documentation and code review, with community members highlighting individuals who are enhancing the clarity and quality of Bitcoin Core's resources.

**Technical Details:** The latest updates feature community endorsements for key contributors. Plebhash highlights Prof Edil's proven ability to curate technical documentation, citing successful refinement during the Vinteum Mining Deep Dive. Concurrently, Olaoluwa Osuntokun vouches for Daniela as a consistent and emerging code reviewer, based on recent activity snapshots. While no specific technical arguments or architectural debates are presented, these contributions are vital for maintaining the project's technical clarity and code quality.

## 🏆 Contributor Shoutouts
### 🎉 First-Time Merges
Welcome to the codebase: [@jespada](https://github.com/jespada)

### ✍️ Top Authors
The most active PR authors this week: [@fanquake](https://github.com/fanquake), [@l0rinc](https://github.com/l0rinc), [@w0xlt](https://github.com/w0xlt), [@willcl-ark](https://github.com/willcl-ark), [@danielabrozzoni](https://github.com/danielabrozzoni)

### 🕵️ Top Reviewers
Providing critical review and testing: [@fanquake](https://github.com/fanquake), [@maflcko](https://github.com/maflcko), [@l0rinc](https://github.com/l0rinc), [@Sjors](https://github.com/Sjors), [@hebasto](https://github.com/hebasto)
