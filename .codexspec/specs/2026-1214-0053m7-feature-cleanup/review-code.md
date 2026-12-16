# Code review record for feature cleanup

## Current review status

The [complete feature review](#round-15) returned **PASS**. The primary reviewer and three specialists
covered all 144 selected files. Two process records received a
[separate delivery check](implementation.md#event-30). No defect, decision or
maintenance item remains open.

The reviewed fingerprint is `sha256:728d7034533329d8cdc01aa0057d00a52c0da369ba29932ab3a5b84271f80856`.
The evidence store retains every round. Rounds 13 and 14 used the same
code state. Round 13 assessed the affected files and Round 14 covered the
entire selection. The Round 13 report cites the original evidence location.
Its preserved evidence is now under `attempts/round-13` inside the Round 14
result. The two reports and their receipts have independent digests.

## Review and verification index

Each row links the original verdict to its treatment and subsequent reviews. Open checks include earlier obligations still awaiting verification at the end of that round. The Round 2 count includes an installation timeout resolved in Round 3. Round 14 was the complete review required after the incremental pass in Round 13.

| Review | Verdict | Findings | Maintenance | Open checks | Treatment | Later reviews |
| --- | --- | ---: | ---: | ---: | --- | --- |
| [1](#round-1) complete | FAIL | 20 | 3 | 20 | [Event 1](implementation.md#event-1) | [2](#round-2), [3](#round-3), [4](#round-4), [5](#round-5) |
| [2](#round-2) incremental | FAIL | 11 | 1 | 20 | [Event 3](implementation.md#event-3) | [3](#round-3), [7](#round-7) |
| [3](#round-3) incremental | FAIL | 13 | 1 | 17 | [Event 5](implementation.md#event-5) | [4](#round-4), [5](#round-5), [7](#round-7) |
| [4](#round-4) incremental | FAIL | 11 | 1 | 20 | [Event 7](implementation.md#event-7) | [5](#round-5), [6](#round-6), [7](#round-7), [8](#round-8) |
| [5](#round-5) incremental | FAIL | 14 | 0 | 22 | [Event 9](implementation.md#event-9) | [6](#round-6), [7](#round-7), [8](#round-8), [9](#round-9), [11](#round-11) |
| [6](#round-6) incremental | FAIL | 19 | 2 | 34 | [Event 11](implementation.md#event-11) | [7](#round-7), [8](#round-8), [9](#round-9), [10](#round-10) |
| [7](#round-7) incremental | FAIL | 17 | 2 | 32 | [Event 13](implementation.md#event-13) | [8](#round-8), [9](#round-9), [10](#round-10), [11](#round-11) |
| [8](#round-8) incremental | FAIL | 17 | 2 | 28 | [Event 15](implementation.md#event-15) | [9](#round-9), [10](#round-10), [11](#round-11), [12](#round-12) |
| [9](#round-9) incremental | FAIL | 10 | 3 | 29 | [Event 17](implementation.md#event-17) | [10](#round-10), [11](#round-11), [12](#round-12) |
| [10](#round-10) incremental | FAIL | 8 | 3 | 22 | [Event 19](implementation.md#event-19) | [11](#round-11), [12](#round-12) |
| [11](#round-11) incremental | FAIL | 9 | 2 | 14 | [Event 21](implementation.md#event-21) | [12](#round-12), [13](#round-13) |
| [12](#round-12) incremental | FAIL | 3 | 0 | 6 | [Event 23](implementation.md#event-23) | [13](#round-13) |
| [13](#round-13) incremental | PASS | 0 | 0 | 0 | [Event 25](implementation.md#event-25) | [14](#round-14) |
| [14](#round-14) complete | FAIL | 2 | 1 | 2 | [Event 27](implementation.md#event-27) | [15](#round-15) |
| [15](#round-15) complete | PASS | 0 | 0 | 0 | [Event 29](implementation.md#event-29) | Final review |

## Priority guide

The formal finding labels link to their severity. The treatment index
also lists each priority with its original reviewer.

- <a id="priority-p1"></a> **P1** covers severe correctness, security, data loss and release risks.
- <a id="priority-p2"></a> **P2** covers material failures in behavior, reliability, performance or compatibility.
- <a id="priority-p3"></a> **P3** covers bounded defects that require repair before merge.

[P1]: #priority-p1 "P1"
[P2]: #priority-p2 "P2"
[P3]: #priority-p3 "P3"

## Review rounds

The formal reports below retain the original language, evidence and verdict of each round. The index above links the later dispositions.

<a id="round-1"></a>

### Round 1 — Complete feature review

The primary reviewer `complete_primary_1` and specialists `complete_lifetime_1`,
`complete_git_1` and `complete_distribution_1` used fresh isolated contexts.
The original report follows. It covers the initial implementation before repairs.

#### Verdict

**FAIL** — 清理和安装路径存在未经授权的文件或引用丢失风险，另有回收、重试、兼容性和发布校验缺陷。

#### Scope

- 默认选择器 `default`。工作区为 `/Users/xiaoming/code/codexspec-codexspec-worktrees/2026-1214-0053m7-feature-cleanup`，分支为 `2026-1214-0053m7-feature-cleanup`。HEAD 为 `8db6b364553cab45c1e9f445cb2a3fc11e175c52`，基线 `origin/main` 及合并基点为 `b5bd0e80a02458be1bf73f0a00608b3cbd66d25b`。没有单提交、父提交或额外关注项。
- 完整特性由 `--feature .codexspec/specs/2026-1214-0053m7-feature-cleanup` 指定。本轮为完整评审（complete）。决策模式为 `reviewer`。指纹为 `sha256:1492723390d169df7ffecf9437da677641a7967c6753ebe116e15441b54f1c22`。记录保存在 `/Users/xiaoming/.cache/codexspec/review/797fd308835574ea54a57974956066b8573c8b3d70922981ed7081842e60bc75/results/sha256-1492723390d169df7ffecf9437da677641a7967c6753ebe116e15441b54f1c22`。
- 共 115 项，含已提交 3 项、已暂存 0 项、未暂存 88 项和未跟踪 24 项。直接评审 99 项，工具或生成器验证 14 项。按 `codexspec-process-records-v1` 单独保留 `.codexspec/specs/2026-1214-0053m7-feature-cleanup/implementation.md` 和 `.codexspec/specs/2026-1214-0053m7-feature-cleanup/review-code.md` 的清单信息。内容交由实现方独立核验。
- 主评审员和生命周期、Git、分发三名专项评审员各自使用独立上下文，均完成五阶段检查。8 项契约和 5 个覆盖分区已检查，共 20 项缺陷，P0 为 0，P1 为 5，P2 为 12，P3 为 3。无传入义务。20 项复核义务待处理，另有 3 项维护建议。
- 授权和信任涉及交接凭据与人工选择。进程执行、敏感信息和注入涉及 Git 子进程与配置。文件系统、持久化、并发和生命周期涉及目录身份、锁和消费方。解析和配置涉及请求、清单和项目设置。网络边界涉及指定远端、默认分支和租约。接口兼容、构建和依赖涉及两个宿主、升级、打包和发布标签。
- 已应用 COMMON 和 CHANGE 的五步检查。LOG、BUS 核对状态、身份和授权。SEC、CON 核对参数、受保护目标和并发使用。ROB、PER 核对中断恢复、目录统计与反复扫描。MAI 检查多处说明及测试能否持续约束交接。Python 的值和异常语义以及 Shell 的参数和退出状态均已检查。七个维度都适用。已检查项和资源摘要见 `standards.json`。

#### Findings

- [F-001][P1] internal/command_templates/sources/cleanup.md:127 — 合入变更可能覆盖目标目录里的忽略文件。目标检出目录中有被忽略的独有文件，传入提交开始跟踪同一路径。默认快进和反向合并都允许覆盖它。工作区看似干净时也可能丢失没有授权舍弃的内容。实测两种合并都覆盖了忽略文件。Git 2.39.5 加上 `--no-overwrite-ignore` 后只有快进停止，分叉合并仍然写入。（RC-001）两个合并方向都受影响。已检查相邻的单文件保留流程和两种宿主入口。
- [F-002][P1] src/codexspec/cleanup_runtime.py:358 — 挂载重定向可能把其他仓库的评审结果当成本仓库的结果。仓库专属缓存根目录本身是 Linux 绑定挂载，指向另一仓库的空闲评审结果。针对当前仓库的授权可能删除另一个仓库的历史结果。该目录若指向工作区或 Git 存储，连新评审也会在那里写入锁和轮次数据。根目录按路径检查，子项以该根目录为设备基准，历史结果身份检查未能识别根目录上的挂载。（RC-002）子挂载和账本另有检查。核对了轮次、镜像、历史结果和两份安装副本。
- [F-003][P2] src/codexspec/cleanup_runtime.py:283 — 已完成评审留下的命名管道会阻止回收。专属测试目录保留了已关闭的 POSIX 命名管道。交接成功后仍无法释放副本，活跃状态还可能阻止历史结果清理。项目测试会创建命名管道。统计目录时直接拒绝特殊文件，导致 finish 无法记录交接，保留后手动释放也会被阻止。（RC-003）自动交接和经授权解除保留共用这一限制。未确认归属的对象仍需保护。
- [F-004][P2] src/codexspec/cleanup_runtime.py:700 — 中途失败可能让旧缓存失去可验证身份。清理旧结果或旧镜像时，身份文件先被删除，之后某个文件因占用未删掉。即使解除占用，重新检查也无法证明残余目录属于原目标，授权流程不能继续。通用目录删除没有保护结果的 report.md、envelope.json 或旧镜像的 .git/config。新轮次的标识有单独的保留顺序。（RC-004）历史结果和旧镜像共用路径。已检查专属轮次、单文件重试和现有故障测试。
- [F-005][P2] src/codexspec/commands/installer.py:403 — 非强制安装可能替换已有的自定义助手。直接调用 Claude 安装接口并保留默认的 force=False，目标已有同名且内容不同的助手文件。调用方要求保留现有文件，自定义工具仍可能被覆盖。安装器先无条件安装助手，再检查各命令文件的覆盖开关。初始化入口独有的预检没有覆盖直接调用。实测直接接口返回 28，原有文件内容已被替换。（RC-005）核对了直接安装、Claude 调用、初始化预检和空目录渲染。
- [F-006][P2] src/codexspec/installations/render.py:44 — 升级可能接管旧清单未管理的自定义文件。旧安装清单没有新助手路径，项目已提交同名自定义文件，工作区干净。升级会替换该文件，并把它登记为受管文件。规划器比较了期望内容和磁盘状态，预检核对了 Git 修改，均未证明新路径归安装器管理。项目脚本和插件两个目标都复现了覆盖并登记为受管文件。（RC-006）两个目标都受影响。已比较元数据、初始化和升级入口，并区分强制参数问题。
- [F-007][P1] src/codexspec/cleanup_runtime.py:1138 — 只读的远端观察可能执行仓库指定的程序。指定的 SSH 远端由项目配置的 core.sshCommand 包装程序处理。尚未获得执行授权时，项目程序就可能运行并改动本地状态。初次 ls-remote 仍读取本地配置。现有检查排除了部分传输覆盖项，未涵盖 SSH 命令。（RC-007）初查、删除前复查和后验查询都走相同传输路径。未连接真实远端。
- [F-008][P2] src/codexspec/cleanup_runtime.py:604 — 已完成的评审可能一直被当成在用。工作流按文档写入轮次和剩余义务，结束后未写入清理助手要求的顶层完成标记。调用方已归档并退出后，历史结果仍无法进入单独授权流程。implement-tasks.md 规定轮次、指纹和后续义务，未约定读者要求的完成状态。单独的评审结论不能代表使用结束。（RC-008）检查了两种指纹写法和发布的工作流。旧台账状态未知时需要继续保护。
- [F-009][P3] src/codexspec/cleanup_runtime.py:520 — 合法的绝对特性路径会被漏掉。完成的结果使用解析器提供的本仓库绝对路径标明特性。按特性检查时该结果消失，无法按计划处置。评审协议允许字符串，两种解析器输出绝对路径。助手只认裸名称和一种相对写法。（RC-009）复查和执行都走同一解析逻辑。仅按末级名称匹配无法证明归属。
- [F-010][P1] src/codexspec/cleanup_runtime.py:1199 — 删除远端分支可能连带删除无关本地分支。与远端特性对应的本地跟踪引用是指向另一分支的符号引用。即使远端租约完全匹配，Git 同步删除跟踪引用时也会删除本地目标分支。实测助手返回 removed，原本可解析的无关分支随后查询退出码为 128，符号引用仍在。（RC-010）本地删除显式使用 no-deref，不能保护按名称推送的附带更新。
- [F-011][P2] src/codexspec/cleanup_runtime.py:759 — 远端默认跟踪引用缺失时会误认本地默认分支。远端 HEAD 仍指向 trunk，跟踪目标已被清除，本地 main 和 trunk 都存在。当只有 main 包含特性时，助手会错误地报告已合并，进而绕过指定历史舍弃。实测 symbolic-ref 能读到 trunk，for-each-ref 未列出悬空引用。助手返回 main、已合并、无缺失提交。（RC-011）本地清点和删除共用这项判断，远端另有实时检查。
- [F-012][P2] src/codexspec/cleanup_runtime.py:880 — 清点拆分索引会改动 Git 元数据。候选工作树使用拆分索引，清点运行 ls-files。共享索引的修改时间被刷新，破坏只读约束，未做编辑的两次清点也生成不同授权快照。实测 GIT_OPTIONAL_LOCKS=0 下连续两次检查都更新了 sharedindex 文件时间。（RC-012）现有测试仅比较普通索引。缺失工作目录时也要保护其共享索引。
- [F-013][P2] src/codexspec/cleanup_runtime.py:905 — 合法的 CRLF 文本被标为未暂存修改。关闭 autocrlf，设置 core.eol=crlf，并用 text 属性检出文件。未修改的工作树被阻止清理。Git 状态干净，助手在隐藏编辑前后都将 line.txt 列入修改列表。（RC-013）已检查属性优先级、普通原始字节比较及其他检出策略。
- [F-014][P2] src/codexspec/cleanup_runtime.py:920 — 按配置检出的符号链接文本被标为修改。core.symlinks=false 时 Git 把链接目标作为普通文件检出。合法的干净工作树无法清理。实测 120000 索引条目对应普通文件，Git 状态干净，助手在修改前后均将其列为异常。（RC-014）核对了实际链接、普通文件和原始字节校验。不得读取链接指向的文件。
- [F-015][P1] src/codexspec/cleanup_runtime.py:1132 — 本地远端实际仓库切换后旧授权仍有效。本地远端外层目录不变，内部 .git 从仓库 A 改指具有相同提交的仓库 B。针对 A 的授权可能被用于删除 B 的分支。两个临时裸仓库的目录身份不同，地址、外层目录和提交相同，实测获得相同授权快照。（RC-015）本地工作树检查会核对管理目录，远端检查未建立等价的目标身份。
- [F-016][P2] internal/command_templates/sources/cleanup.md:123 — 提交交接可能丢失原始提交图保护。存在替换提交，替换树恰好与本次合并的暂存树相同，但原始父提交的树不同。实际包含内容的合并被当成仅连接历史，跳过应有的语义分析。实测设置原始图保护变量后，已有提交助手仍过滤它们，并返回了 default_message。（RC-016）清理助手自身的祖先判断已使用原始图。另核对了手动合并的钩子语义和仅连接历史的情形。
- [F-017][P3] src/codexspec/cleanup_runtime.py:1069 — 未测量的受保护工作树被报告为零字节。工作树已锁定或尚未准备完毕，检查在计量前结束。使用量被错误报告为零，用户无法区分未测量和实际零用量。临时工作树含 257 字节，清点返回 locked worktree 和 0 字节。（RC-017）仅有引用的分支可报告零目录字节。未测量的路径不得为统计而越过保护。
- [F-018][P2] src/codexspec/cleanup_runtime.py:1226 — 合法的上级相对路径会留下半安装状态。从子目录初始化 ../new-project。渲染成功后，真实安装路径保留了上级组件。助手拒绝路径前已写入脚手架。再次以绝对路径和强制参数初始化也因缺少清单而失败。三种宿主选择都返回 unsafe path，已有提交助手，缺少清理助手与安装清单。（RC-018）核对了绝对路径、普通子路径、真实安装与临时渲染的差别。
- [F-019][P2] src/codexspec/commands/installer.py:406 — 旧文件迁移可能让自定义助手避开预检。存在自定义的 .claude/commands/codexspec.cleanup-helper.py。初始化预检后旧结构迁移将它移到新的助手路径。安装器随即替换该文件并报告成功，用户内容丢失。临时项目返回成功且原文件消失。对照组在目标位置预先放入该文件时会拒绝并保留原文。（RC-019）迁移、非强制接口和批量升级有不同触发条件。共享脚本目录不经过 Claude 旧结构迁移。
- [F-020][P3] internal/release.py:236 — 离线校验可能接受与发布标签不同的菜单。缺少标签时，两个条目被换行拼接成一个字符串。无效的 28 项菜单通过了应当精确匹配的 29 项发布校验。实测两个不同列表拼接后得到同一字节序列，均通过 check_marketplace。（RC-020）完整标签与非固定版本的集合比较不受该拼接问题影响。

##### Maintenance Suggestions

- [M-001] docs/en/user-guide/commands.md:1066 — 合并八种语言命令参考中重复的清理说明。每个语种都在其他命令章节重复相同的清理概览和示例，还另设清理命令条目。将完整说明放到清理命令条目，需要提及时引用该条目。用户可在同一处核对自动回收、手动授权及示例，各语种也能减少重复维护。保留锚点、选项、前置条件、授权边界、其他命令内容和 README 及工作流概要，不改变行为。 涉及 `docs/en/user-guide/commands.md`、`docs/de/user-guide/commands.md`、`docs/es/user-guide/commands.md`、`docs/fr/user-guide/commands.md`、`docs/ja/user-guide/commands.md`、`docs/ko/user-guide/commands.md`、`docs/pt-BR/user-guide/commands.md`、`docs/zh/user-guide/commands.md`。依据为 English commands.md:1066,1169,1192，Chinese commands.md:987,1074，Equivalent passages in de:1083,1193, es:1052,1145, fr:1054,1147, ja:1027,1127, ko:1027,1127 and pt-BR:1076,1184。
- [M-002] tests/test_cleanup_workflow.py:33 — 让评审交接测试检查关键条件及顺序。全篇关键词检查无法识别交接步骤缺失。限定检查生命周期章节，比较两个调用方的契约及消费者退出、证据保存、独立交付和释放的顺序。删掉关键步骤时，维护者能在测试中发现。只加强测试，保留用户界面、协议和翻译。 涉及 `tests/test_cleanup_workflow.py`。依据为 tests/test_cleanup_workflow.py:37–50,57，移除退出、归档及独立交付语句后，关键词仍存在。删去 change-review 的预留段落也无法触发现有断言。。
- [M-003] tests/test_cleanup_workflow.py:160 — 同时核对仓库自用的两个助手副本。新建项目的测试与插件校验没有直接覆盖当前项目评审使用的脚本副本。将仓库的两份已安装助手与维护源码逐字节比较。可以在测试中发现自举遗漏。改动限于测试，保留现有安装布局和公开行为。 涉及 `tests/test_cleanup_workflow.py`。依据为 tests/test_cleanup_workflow.py:160–184，tests/test_commit_runtime_distribution.py:110–113，本轮两份副本均匹配。。

#### Requirements Coverage

complete — 检查了 NEED-001 至 NEED-007、CON-001 至 CON-005、DEC-001、DEC-002 和 OUT-001。覆盖了 12 条规格要求和 S1 至 S16。上列缺陷涉及保留、授权、读写隔离、恢复、Git 语义、安装和离线菜单的符合性。

#### Verification Summary

- `bash .codexspec/scripts/review-context.sh --feature /Users/xiaoming/code/codexspec-codexspec-worktrees/2026-1214-0053m7-feature-cleanup/.codexspec/specs/2026-1214-0053m7-feature-cleanup` 在选定工作区以只读方式执行，退出码 0。解析器清单与 Git 分段、版本及保留文件摘要一致。
- `git diff --check b5bd0e80a02458be1bf73f0a00608b3cbd66d25b` 退出码 0，基线差异未见空白格式错误。
- `./.venv/bin/python -B internal/command_template_fragments.py --check-distribution` 退出码 0，命令生成和分发检查通过。
- `./.venv/bin/python -B -m internal.maintainer_doc_skills --check` 退出码 0，维护技能与源文件一致。
- `./.venv/bin/ruff check --no-cache <21 个选中 Python 文件>` 退出码 0，选中文件通过静态检查。
- `./.venv/bin/ruff format --no-cache --check <21 个选中 Python 文件>` 退出码 0，选中文件格式通过。
- `./.venv/bin/python -B -m mkdocs build --strict --site-dir <work>/site` 退出码 0，八种语言的严格构建通过。
- `./.venv/bin/python -B -m tests.run_pytest -q -o addopts= -o tmp_path_retention_policy=failed -p no:cacheprovider --tb=short --durations=20 tests/test_package_contents.py::test_built_archives_contain_resolvers_and_all_current_command_templates tests/test_distill_review_packaging.py::test_built_archives_contain_complete_distill_review_runtime` 退出码 0，两项离线归档内容检查通过。
- `./.venv/bin/python -B -m tests.run_pytest -q -o addopts= -o tmp_path_retention_policy=failed -p no:cacheprovider --tb=short --durations=20 -n 2 --junitxml=<records>/review-suite.xml` 退出码 0，3,129 项通过、106 项跳过，60 个子测试通过。该次用时 3,305.68 秒。
- `python -B - / git-observations` 退出码 0，临时仓库复现拆分索引写入、默认分支误判、两类检出误判和符号跟踪引用的附带删除。
- `python -B - / git-identity` 退出码 0，复现两个合并方向的覆盖、锁定目录大小误报和实际仓库切换后快照不变。
- `python -B - / git-snapshot` 退出码 0，复现有内容的合并获得默认消息的情况。
- `python -B - / installation-path` 退出码 0，三个宿主选项均复现父目录相对路径安装中断。
- `python -B - / installation-ownership` 退出码 0，直接安装和旧文件迁移替换了自定义文件，已有目标的初始化对照组保留了文件。
- `python -B - / installation-planning` 退出码 0，两个升级目标覆盖了旧清单外的自定义文件。含换行的 28 项离线菜单被当成原有 29 项。
- `Python 3.11 -IBS / SHA-256, git ls-tree, git show` 退出码 0，按实际管理范围核对 108 个清单项。仅比较整文件曾误报三个部分受管文件。核对 v0.7.33 的 27 个公开命令、开发版的 28 个和两份兼容命令，版本、市场和锁文件未变。
- `Python 3.11 -IBS / HTMLParser` 退出码 0，40 个页面的 4,360 个内部链接均可解析，含 4,320 个片段链接。
- `git diff, git merge -h, git worktree -h, rg, sed, python3 -IBS` 用于只读源码、选中文件摘要、语法树、用户指令和同类路径核对。帮助输出及无匹配搜索按各自语义解释。分发专项的静态检查使用 Python 3.12.7。

复核在独立的 macOS 副本中以 Python 3.11.13 和 Git 2.39.5 进行。两份副本拥有独立的 Git 元数据，导入和工具位置已验证。检查前后源工作区和验证副本保持一致。重点探测只在临时仓库执行，退出码 0 表示取证完成。标准输出、完整命令、摘要和四份独立回执另存。

全量回归中的跳过包含 PowerShell、平台与文件系统条件和四个依赖归档的用例。归档内容另外验证，评审未重新安装依赖。没有连接真实远端、执行 SSH 包装程序或进行原生 Windows 和 Linux 挂载操作。相关结论明确区分了静态调用链和实测。没有遗漏强制检查。

#### Coverage Gaps

None.

#### Round 1 evidence and treatment

The [implementation record](implementation.md#event-1) tracks this gate.
Each finding below originated one follow-up obligation on this fingerprint.
Maintenance suggestions came from a separate validated result.

- <a id="r1-f-001"></a> [F-001 · P1](implementation.md#r1-integration) from primary F-01, git F-GIT8.
- <a id="r1-f-016"></a> [F-016 · P2](implementation.md#r1-integration) from git F-GIT9.
- <a id="r1-f-002"></a> [F-002 · P1](implementation.md#r1-storage) from primary F-02, lifetime F-L3.
- <a id="r1-f-003"></a> [F-003 · P2](implementation.md#r1-storage) from primary F-03, lifetime F-L1.
- <a id="r1-f-004"></a> [F-004 · P2](implementation.md#r1-storage) from primary F-04.
- <a id="r1-f-008"></a> [F-008 · P2](implementation.md#r1-storage) from lifetime F-L2.
- <a id="r1-f-009"></a> [F-009 · P3](implementation.md#r1-storage) from lifetime F-L4.
- <a id="r1-f-005"></a> [F-005 · P2](implementation.md#r1-install) from primary F-05, distribution F-DIST-2 (direct).
- <a id="r1-f-006"></a> [F-006 · P2](implementation.md#r1-install) from primary F-06, distribution F-DIST-2 (upgrade).
- <a id="r1-f-018"></a> [F-018 · P2](implementation.md#r1-install) from distribution F-DIST-1.
- <a id="r1-f-019"></a> [F-019 · P2](implementation.md#r1-install) from distribution F-DIST-2 (migration).
- <a id="r1-f-020"></a> [F-020 · P3](implementation.md#r1-install) from distribution F-DIST-3.
- <a id="r1-f-007"></a> [F-007 · P1](implementation.md#r1-remote) from primary F-07, git F-GIT2.
- <a id="r1-f-010"></a> [F-010 · P1](implementation.md#r1-remote) from git F-GIT1.
- <a id="r1-f-015"></a> [F-015 · P1](implementation.md#r1-remote) from git F-GIT7.
- <a id="r1-f-011"></a> [F-011 · P2](implementation.md#r1-worktrees) from git F-GIT3.
- <a id="r1-f-012"></a> [F-012 · P2](implementation.md#r1-worktrees) from git F-GIT4.
- <a id="r1-f-013"></a> [F-013 · P2](implementation.md#r1-worktrees) from git F-GIT5.
- <a id="r1-f-014"></a> [F-014 · P2](implementation.md#r1-worktrees) from git F-GIT6.
- <a id="r1-f-017"></a> [F-017 · P3](implementation.md#r1-worktrees) from git F-GIT10.
- <a id="r1-m-001"></a> [M-001](implementation.md#r1-maintenance) from primary M-01.
- <a id="r1-m-002"></a> [M-002](implementation.md#r1-maintenance) from lifetime M-L1.
- <a id="r1-m-003"></a> [M-003](implementation.md#r1-maintenance) from distribution M-DIST-1.

The Git specialist also questioned the default merge hook setting.
The coordinator checked the manual merge case in
`tests/test_merge_options.py` and its explicit hook policy. This evidence
excluded that concern before publication. The Git probe still demonstrated
the separate history override problem in F-016. The storage specialist's
mount case relies on the Linux mount table and code path. No privileged
mount was created. The distribution evidence distinguishes a helper at
the destination from a legacy file moved there during initialization.

<a id="round-2"></a>

### Round 2 — Incremental review

Independent reviewers were `incremental_primary_2`, `incremental_lifetime_2`, `incremental_git_2` and `incremental_distribution_2`. They inspected the selected source and neutral obligations in isolated contexts.

Reviewed fingerprint `sha256:ad41c00f58654765289514c8bfa2f94dff00614dd421e94189dfd26bad08c51b`.

#### Formal report for round 2

```markdown
#### Verdict

**FAIL** — 当前实现仍可能覆盖项目文件、误删使用中的证据或操作未获授权的 Git 引用。

#### Scope

- 默认选择器 `default`。工作区为 `/Users/xiaoming/code/codexspec-codexspec-worktrees/2026-1214-0053m7-feature-cleanup`，分支为 `2026-1214-0053m7-feature-cleanup`。HEAD 为 `162748d1a99f8018bce2f8b08d6b2edb3f3aaba6`，基线 `origin/main` 及合并基点为 `b5bd0e80a02458be1bf73f0a00608b3cbd66d25b`。没有单提交、父提交或额外关注项。
- 完整特性由 `--feature .codexspec/specs/2026-1214-0053m7-feature-cleanup` 指定。增量基线为 `sha256:1492723390d169df7ffecf9437da677641a7967c6753ebe116e15441b54f1c22`。33 项增删或变更命中了全部 5 个分区和 8 项契约。决策模式为 `reviewer`。指纹为 `sha256:ad41c00f58654765289514c8bfa2f94dff00614dd421e94189dfd26bad08c51b`。记录保存在 `/Users/xiaoming/.cache/codexspec/review/797fd308835574ea54a57974956066b8573c8b3d70922981ed7081842e60bc75/results/sha256-ad41c00f58654765289514c8bfa2f94dff00614dd421e94189dfd26bad08c51b`。
- 共 119 项，含已提交 6 项、已暂存 0 项、未暂存 89 项和未跟踪 24 项。重新检查 117 项，其中 103 项直接评审，14 项对照源文件及生成工具核验。没有沿用上轮覆盖结论。按 `codexspec-process-records-v1` 单独保留 `.codexspec/specs/2026-1214-0053m7-feature-cleanup/implementation.md` 和 `.codexspec/specs/2026-1214-0053m7-feature-cleanup/review-code.md` 的清单信息。内容交由实现方独立核验。
- 主评审员与生命周期、Git 和分发三位专项评审员分别在独立上下文中执行范围、契约、行为、风险与验证检查。共 11 项缺陷，P0 为 0 项，P1 为 7 项，P2 为 4 项，P3 为 0 项。另有 1 项维护建议和 1 项阻断验证的缺口。20 项传入复核要求中有 12 项通过、8 项仍未解决。上轮 3 项维护处理均已独立核查。本轮新增 12 项复核要求。
- 授权和信任涉及交接凭据与人工选择。进程执行、敏感信息和注入涉及 Git 子进程与配置。文件系统、持久化、并发和生命周期涉及目录身份、锁和消费方。解析和配置涉及请求、清单和项目设置。网络边界涉及指定远端、默认分支和租约。接口兼容、构建和依赖涉及两个宿主、升级、打包和发布标签。
- 按 INDEX、COMMON 和 CHANGE 组织检查。LOG、BUS 覆盖意图与状态转换，SEC、CON 覆盖授权、路径归属和活动使用者，ROB、PER 覆盖中断、重试、文件体积和遍历成本，MAI 核对当前维护需求。Python 与 Shell 规范用于核查类型、异常、子进程和返回码。具体条目、证据和资源摘要保存在 `standards.json`。

#### Findings

- [F-001][P1] src/codexspec/commands/installer.py:316 — 迁移后覆盖未纳管的同名自定义命令。旧项目有有效安装清单，另有 `.claude/commands/codexspec.cleanup.md`。预检时新路径尚不存在，迁移却把该文件移到新命令位置，随后强制刷新。唯一的自定义命令丢失。临时项目返回成功，旧路径和 `.claude` 下的原文都消失了。（RC-001）已追踪旧命令筛选、迁移及两条刷新路径。Python 文件被排除，Codex 不使用这个移动步骤。
- [F-002][P1] src/codexspec/__init__.py:1379 — 非强制初始化覆盖已登记脚本的本地编辑。用户修改已安装的共享清理助手后，再次初始化。预检只核对路径是否登记，写入助手时未检查本地内容。本地修改在后续校验前丢失，即便最终安装失败也无法恢复。单独编辑助手时 Codex 初始化返回成功。再编辑宿主文件时两种宿主都报告失败，共享助手仍已被覆盖。（RC-002）共享路径供三种宿主选项使用。已对照独立 Claude 安装、渲染和升级计划的处理。
- [F-003][P2] src/codexspec/cleanup_runtime.py:352 — 删除历史资料时过晚检查身份文件的大小。清单允许申请删除超出 32 MiB 的报告。执行时先删除日志等内容，移除凭据时才拒绝超长报告。重查仍提供相同操作，反复确认也无法清理残余。33,554,433 字节的临时报告在两次独立授权后均被拒绝，第一次已经丢失验证日志。（RC-003）同一限制也适用于旧副本的配置和 HEAD。所有者、标记及结果信封另有前置大小检查。
- [F-004][P1] src/codexspec/cleanup_runtime.py:655 — 目录大小写差异使活跃评审漏检。不区分大小写的文件系统上，`Rounds` 和 `rounds` 指向同一目录。建立新轮次成功，库存和执行时的复核却只识别小写拼写。此前获准的删除仍可能移除新评审正在使用的证据。在两个临时项目中先确认目标再启动评审。使用大写拼写时删除成功，下层仍有活跃登记。小写对照组拒绝了相同请求。（RC-004）已核对自动建立、库存和加锁后复核。历史结果和旧副本都依赖这项保护。
- [F-005][P2] src/codexspec/cleanup_runtime.py:1223 — 只读远端检查仍可能持久化 HTTP Cookie。项目为 HTTPS 远端指定 Cookie 文件并启用保存。检查只拦截可执行配置，`ls-remote` 仍接受这些写入设置。在获得执行授权前，收到 Cookie 就可能写入本地文件。已在传输前截停普通配置和 URL 专属配置，两个设置均有效。Git 2.39.5 随附的配置手册确认保存行为，没有执行网络请求。（RC-005）每次 HTTPS 观察均走同一入口。文件和 SSH 传输不使用 HTTP Cookie。
- [F-006][P1] src/codexspec/cleanup_runtime.py:1204 — 本地删除分支会跟随重定向的引用目录。当前仓库的 `refs/heads` 指向另一个仓库的分支目录。常规引用检查仍能读到相同的分支和已合入的提交。即使只批准本地目标，也会删除另一个仓库的分支文件。临时仓库实测删除返回成功，另一个仓库的独立引用文件消失。（RC-006）已核对分支、工作树和跟踪引用的检查位置。`--no-deref` 只约束符号引用，目录重定向还影响接收端。
- [F-007][P1] src/codexspec/cleanup_runtime.py:852 — 多层默认分支引用把中间分支当作合入目标。已配置远端的 HEAD 经 `alias` 指向 `trunk`。本地同名 alias 已包含特性，trunk 没有。工具只取第一跳。未合入实际默认分支的特性分支在没有明确舍弃授权时被删。实测最终跟踪目标存在和已被修剪时，工具都选择 alias 并返回删除成功。（RC-007）已对照未配置远端、通常的单层引用及两种多层引用。未配置远端的测试要求明确舍弃。
- [F-008][P1] src/codexspec/cleanup_runtime.py:1257 — 本地远端仓库的引用子目录可把删除引向第三个仓库。本地裸仓库根目录和 `refs` 目录均正常，`refs/heads` 被重定向。端点身份校验没有覆盖实际写入位置。批准删远端特性分支时可能改到无关的本地仓库。临时接收端通过检查并报告删除成功，第三个仓库的特性分支文件消失。（RC-008）已检查文件路径和 file URI 共用的校验，并对照未重定向的同名兄弟仓库及本地分支删除。
- [F-009][P1] src/codexspec/cleanup_runtime.py:1311 — 旧协议隐藏目标分支的符号引用。接收端的特性引用指向 `keep`，两者显示相同且已合入的提交。协议 v0 下查询只返回该分支的提交，无法识别别名。租约匹配仍会删除 keep，并把失效的符号引用误报为删除完成。默认协商阻止了操作。强制使用 v0 的临时裸仓库返回成功，keep 消失而符号引用文件仍存在。（RC-009）已对照常规直接引用、客户端跟踪别名、默认协商和旧版本协商。精确租约只能核对提交。
- [F-010][P2] src/codexspec/installations/render.py:81 — 旧版升级程序会替换同一路径下已提交的自定义文件。原有项目已把自定义 `.codexspec/scripts/cleanup-helper.py` 提交到 Git。用 v0.7.33 运行升级时，旧程序负责落盘，只能看到工作区干净。原工具被替换并被登记为受管文件，只能从 Git 找回。临时项目采用发布版本的规划器和当前渲染结果，旧程序检查通过并覆盖脚本。当前规划器在写入前拒绝相同输入。（RC-010）四个新增路径取决于所选宿主。旧版仍检查未提交改动，新版还会检查文件是否属于上次安装。
- [F-011][P2] templates/commands/cleanup.md:2 — 切换交互语言会改写未受管的自定义命令说明。旧项目在 `.claude/commands/codexspec/cleanup.md` 自行定义了命令。运行 `codexspec config --set-interaction-lang zh-CN` 时，翻译逻辑按模板名找到它并改写说明和参数提示。该命令会显示与实际行为无关的用法，原说明可能丢失。临时项目命令成功，正文未变，两个头字段被覆盖。（RC-011）工作区路径检查没有核对安装归属，文档和提交语言以及 Codex 入口不执行这个写入步骤。

##### Maintenance Suggestions

- [M-001] CLAUDE.md:601 — 统一维护者指南的公开命令清单。两处清单各含 26 个命令，遗漏的命令不同。以一处完整的公开清单为准，在另一处引用该清单。维护者可以核对全部 28 个公开命令，减少后续遗漏。保留原有链接、内部命令及生成副本的说明，不改动产品入口。 涉及 `CLAUDE.md`。依据为 对照模板目录，入口表没有 config 和 release-notes，实现状态表没有 cleanup 和 release-notes。

#### Requirements Coverage

complete — 已对照全部确认需求核查命令可用性、只读边界、传输与 Git 目标、保留与删除、授权更新、消费者交接和据实报告。5 个分区和 8 项契约均完成评估。F-001 至 F-011 记录行为偏差，G-001 限制整体验证。

#### Verification Summary

- `bash .codexspec/scripts/review-context.sh --feature /Users/xiaoming/code/codexspec-codexspec-worktrees/2026-1214-0053m7-feature-cleanup/.codexspec/specs/2026-1214-0053m7-feature-cleanup` 在选定工作区以只读方式执行，退出码 0。解析器清单与 Git 分段、版本及保留文件摘要一致。
- `git diff --check b5bd0e80a02458be1bf73f0a00608b3cbd66d25b` 退出码 0，相对于合并基点的差异通过空白检查。
- `./.venv/bin/python -B internal/command_template_fragments.py --check-distribution` 退出码 0，分发检查通过。
- `./.venv/bin/python -B -m internal.maintainer_doc_skills --check` 退出码 0，维护技能没有生成偏差。
- `./.venv/bin/ruff check --no-cache <22 个选中 Python 文件>` 退出码 0，选中的 22 个 Python 文件通过静态检查。
- `./.venv/bin/ruff format --no-cache --check <22 个选中 Python 文件>` 退出码 0，22 个文件的格式符合要求。
- `./.venv/bin/python -B -m mkdocs build --strict --site-dir <work>/site` 退出码 0，通过八种语言的严格构建。
- `./.venv/bin/python -B -m tests.run_pytest -q -o addopts= -o tmp_path_retention_policy=failed -p no:cacheprovider --tb=short --durations=20 tests/test_package_contents.py::test_built_archives_contain_resolvers_and_all_current_command_templates tests/test_distill_review_packaging.py::test_built_archives_contain_complete_distill_review_runtime` 退出码 0，两个归档检查通过，均使用本地构建的 wheel 和源码包。
- `./.venv/bin/python -B -m tests.run_pytest -q -o addopts= -o tmp_path_retention_policy=failed -p no:cacheprovider --tb=short --durations=20 -n 0 --junitxml=<records>/review-resolver-suite.xml tests/test_runtime_reliability_installation.py tests/test_runtime_reliability_review_context.py` 退出码 1，首次独立运行的两个安装配置均超时，其余 19 项及 52 项子测试通过。
- `./.venv/bin/python -B -m tests.run_pytest -q -o addopts= -o tmp_path_retention_policy=failed -p no:cacheprovider --tb=short --durations=20 -n 2 --junitxml=<records>/review-suite.xml --ignore=tests/test_runtime_reliability_installation.py --ignore=tests/test_runtime_reliability_review_context.py` 退出码 0，其余测试通过 3,160 项，跳过 102 项，8 项子测试通过。仅排除单独运行的两个模块。
- `./.venv/bin/python -B -m tests.run_pytest -q -o addopts= -o tmp_path_retention_policy=failed -p no:cacheprovider --tb=short --durations=20 -n 0 --junitxml=<records>/recheck-resolver-suite.xml tests/test_runtime_reliability_installation.py tests/test_runtime_reliability_review_context.py` 退出码 1，首次重试仍有 False 配置超时，20 项及 52 项子测试通过。
- `./.venv/bin/python -B -m tests.run_pytest -q -o addopts= -o tmp_path_retention_policy=failed -p no:cacheprovider --tb=short --durations=20 -n 0 --junitxml=<records>/confirmation-resolver-suite.xml tests/test_runtime_reliability_installation.py tests/test_runtime_reliability_review_context.py` 退出码 1，第二次重试两个配置均超时，19 项及 52 项子测试通过。
- `python -B - / review-boundaries` 退出码 0，临时项目的旧式自定义命令在迁移后消失。32 MiB 加 1 字节的报告连续两次被允许申请删除，验证日志只在第一次执行前存在。HTTPS 观察到达模拟传输边界，全程没有联网。
- `python -B - / managed-reinitialization` 退出码 0，Codex 与 Claude 分别在共享助手和宿主文件有本地编辑时报告安装未完成，但共享脚本已被覆盖，宿主文件仍保留。
- `python -B - / managed-helper-only` 退出码 0，仅编辑已登记的共享助手后，Codex 非强制初始化返回成功，原有编辑消失。
- `python -B - / store-case` 退出码 0，大小写不敏感的临时文件系统确认两个目录拼写指向同一目录，只有小写拼写能让库存识别活跃轮次。
- `python -B - / active-recheck` 退出码 0，授权后启动消费者，再执行原请求。大写目录的临时结果消失，小写目录下的对应请求被拒绝，报告留存。
- `python -B - / http-client-options` 退出码 0，已安装 Git 2.39.5 的配置手册说明了 Cookie 持久化规则。按 URL 选择的配置在传输前仍生效，已在连接前截停，没有网络请求或真实 Cookie 写入。
- `python -B - / git-reference-variants` 退出码 0，默认协商阻止了符号分支。并存的两个同名裸仓库仅删除了准确指定的目标。引用目录指向其他临时仓库时，该仓库的独立分支文件随本地删除而消失。
- `python -B - / default-chain` 退出码 0，已配置的远端默认引用最终指向 trunk，助手采用中间分支 alias，未要求明确弃置就删除了本地分支。
- `python -B - / remote-ref-boundaries` 退出码 0，本地裸仓库的分支目录发生重定向时，第三个临时仓库的分支文件被删除。协议 v0 下，删除符号分支使 keep 消失，符号引用本身仍存在。默认引用的末端被修剪后，中间分支仍被用于合入判断。
- `python -B - / worker-compatibility` 退出码 0，当前渲染器返回 76 项。发布版 v0.7.33 调用方通过预检并覆盖已提交的自定义助手，当前程序拒绝同一输入。交互语言切换改写了未受管命令的说明和参数提示，正文仍在。
- `Python 3.11 -IBS / SHA-256, git ls-tree, git show` 退出码 0，108 项安装记录与受管范围相符，助手逐字节相同。已发布标签的 27 个常规命令与 2 个兼容命令、下一版的 28 个常规命令和 8 份语言目录分别匹配，市场、版本和锁文件未变。
- `Python 3.11 -IBS / HTMLParser` 退出码 0，复核 40 个页面的 4,344 个本地链接，其中 4,304 个带锚点，全部有效。
- `Python 3.11 -IBS / ElementTree + SHA-256 verification of test identities and timeout differences` 退出码 0，按用例标识核对全部 3,283 项，分组无缺项或重复。除超时项外，结论与实现基线一致。此退出码仅表示核对成功。

项目运行、临时项目复现和命令回执由独立协调方核对。所有评审员均已退出。验证仅使用隔离副本和一次性本地仓库，未对真实项目执行清理，也没有对外部网络、远端分支或发布系统执行操作。检查前后的选中内容和索引一致。原始回执、覆盖记录与报告分别保存。

#### Coverage Gaps

- [G-001] 阻断。两种安装配置在调用 `review-context.sh --uncommitted` 时超过既有 30 秒限制。原始执行及两次独立重试均有超时。单独的实现基线曾通过，当前隔离评审的验证仍不完整，未将超时归因于本次变更。
```

#### Round 2 evidence and treatment

[Event 3](implementation.md#event-3) records the caller's disposition.

Two pairs of installation reports, a lifetime report and an HTTP report shared causes across reviewers. The shared-helper overwrite is P1 because unsaved edits can be lost. The report records the requirements as frozen for this review. The [upgrade decision](implementation.md#upgrade-decision-2) documents the subsequent clarification. The caller also retained G-001 for fresh verification.

- <a id="r2-f-001"></a> [F-001 · P1](implementation.md#install-ownership-2) from primary PR-F-001, distribution F-402.
- <a id="r2-f-002"></a> [F-002 · P1](implementation.md#install-ownership-2) from primary PR-F-002, distribution F-401.
- <a id="r2-f-011"></a> [F-011 · P2](implementation.md#install-ownership-2) from distribution F-404.
- <a id="r2-f-003"></a> [F-003 · P2](implementation.md#evidence-lifetime-2) from primary PR-F-003, lifetime L-01.
- <a id="r2-f-004"></a> [F-004 · P1](implementation.md#evidence-lifetime-2) from lifetime L-02.
- <a id="r2-f-005"></a> [F-005 · P2](implementation.md#transport-observation-2) from primary PR-F-004, git G-03.
- <a id="r2-f-006"></a> [F-006 · P1](implementation.md#reference-destinations-2) from git G-01.
- <a id="r2-f-008"></a> [F-008 · P1](implementation.md#reference-destinations-2) from git G-04.
- <a id="r2-f-009"></a> [F-009 · P1](implementation.md#reference-destinations-2) from git G-05.
- <a id="r2-f-007"></a> [F-007 · P1](implementation.md#default-destination-2) from git G-02.
- <a id="r2-f-010"></a> [F-010 · P2](implementation.md#upgrade-decision-2) from distribution F-403.
- <a id="r2-m-001"></a> [M-001](implementation.md#guide-maintenance-2) from distribution M-401.

<a id="round-3"></a>

### Round 3 — Incremental review

The independent primary reviewer was `incremental_primary_3`. The specialists were `incremental_lifetime_3` for review storage, `incremental_git_3` for Git and `incremental_distribution_3` for distribution. Each received the current requirements and the neutral obligations. The lifetime reviewer resumed after a reporting interruption and delivered its original evidence before handoff.

Reviewed fingerprint `sha256:79a03ef43b69fcdf46fc39d98fb42c82f3d6e65e1f5a55d5b68938aea25af184`.

#### Verdict

**FAIL** — 确认 12 项 P2 和 1 项 P3。未授权覆盖本地修改、遗漏 Git 依赖、缓存身份与重试问题，以及跨平台测试错误均需修复。

#### Scope

- 默认选择器 `default`。工作区为 `/Users/xiaoming/code/codexspec-codexspec-worktrees/2026-1214-0053m7-feature-cleanup`，分支为 `2026-1214-0053m7-feature-cleanup`。HEAD 为 `ce3a099734ceb6b65e68d0b37773bc1c698f0667`，基线 `origin/main` 及合并基点为 `b5bd0e80a02458be1bf73f0a00608b3cbd66d25b`。没有单提交、父提交或额外关注项。
- 完整特性由 `--feature .codexspec/specs/2026-1214-0053m7-feature-cleanup` 指定。增量评审基于 `sha256:ad41c00f58654765289514c8bfa2f94dff00614dd421e94189dfd26bad08c51b`。决策模式为 `reviewer`。指纹为 `sha256:79a03ef43b69fcdf46fc39d98fb42c82f3d6e65e1f5a55d5b68938aea25af184`。记录保存在 `/Users/xiaoming/.cache/codexspec/review/797fd308835574ea54a57974956066b8573c8b3d70922981ed7081842e60bc75/results/sha256-79a03ef43b69fcdf46fc39d98fb42c82f3d6e65e1f5a55d5b68938aea25af184`。
- 共 128 项，含已提交 7 项、已暂存 0 项、未暂存 97 项和未跟踪 24 项。29 项差异涉及所有分区，重新检查 126 项，其中 112 项直接检查、14 项通过生成或工具核对，没有沿用旧覆盖结论。按 `codexspec-process-records-v1` 单独保留 `.codexspec/specs/2026-1214-0053m7-feature-cleanup/implementation.md` 和 `.codexspec/specs/2026-1214-0053m7-feature-cleanup/review-code.md` 的清单信息。内容交由实现方独立核验。
- 主评审和生命周期、Git、分发三位专项评审均使用独立上下文，分别提交证据并退出。五个分区、八项契约和九组同类问题检查均已完成。确认 13 项缺陷，P0 和 P1 各 0 项、P2 共 12 项、P3 共 1 项，另有 1 项维护建议。收到 20 项复核要求。16 项已验证，仍需复核 O-1-004、O-1-008、O-1-010 和 O-2-002。上轮独立维护项已验证。
- 授权和信任涉及交接凭据与人工选择。进程执行、敏感信息和注入涉及 Git 子进程与配置。文件系统、持久化、并发和生命周期涉及目录身份、锁和消费方。解析和配置涉及请求、清单和项目设置。网络边界涉及指定远端、默认分支和租约。接口兼容、构建和依赖涉及两个宿主、升级、打包和发布标签。
- 使用项目内 INDEX、COMMON 和 CHANGE。LOG 与 BUS 核查授权顺序、默认分支及旧版升级范围。SEC、CON 和 ROB 核查路径、并发操作及失败恢复，发现等价名称与重试问题。PER 检查目录扫描和预留失败导致的持续占用。MAI 核对维护清单和多处身份规则。Python 部分检查文件身份、文本和异常，Shell 部分检查参数、脚本调用和退出状态。各项均已完成，具体检查范围、判据和证据保存在 `standards.json`。其他语言和框架未参与相关行为。

#### Findings

- [F-001][P2] `src/codexspec/installations/upgrade.py:113` — 普通初始化可能抹掉 Git 已识别的换行修改。项目禁用文本转换后，把已登记的共享脚本改成部分或全部 CRLF，再执行不带 `--force` 的初始化。三个安装模式都会在确认更新命令之前写回原有 LF，原有修改消失。`review3-helper-eol` 复现了三种情况。改动正文的对照文件得以保留，未修改的对照文件正常更新。（RC-001）清单校验会先把 CRLF 归一，写入时却按原始字节比较。直接安装另有原始字节校验，升级另有 Git 检查。已确认的旧版升级例外不适用于初始化。
- [F-002][P2] `src/codexspec/cleanup_runtime.py:1199` — 本地分支删除会使裸仓库的 `HEAD` 或另一目录的私有引用失效。已合入的分支仍由裸仓库 `HEAD` 或独立工作目录中的私有引用使用。删除后原指向无法解析，裸仓库默认检出也会受影响。`review3-bare-head` 在裸仓库和关联目录中都观察到相同授权仍然生效，`review3-private-symbolic` 验证了其他目录的私有引用。（RC-002）普通引用列表不含其他目录的私有引用，裸仓库登记也不列出当前分支。同一遗漏还影响下列两项。
- [F-003][P2] `src/codexspec/cleanup_runtime.py:1342` — 远端删除连带移除跟踪引用时，会影响其他本地工作目录。另一工作目录的私有符号引用依赖这个远端分支的本地跟踪引用。按常规映射删除后，另一工作目录的引用失效。`review3-private-symbolic` 确认目标原来能解析，删除后只留下悬空别名。（RC-002）已覆盖的直接别名和工作目录 `HEAD` 并不能代表所有依赖。
- [F-004][P2] `src/codexspec/cleanup_runtime.py:1330` — 本地接收仓库中的私有引用可能失去目标。接收仓库的另一工作目录通过私有符号引用使用一个已合入的直接分支。删除后该工作目录的引用无法解析。`review3-private-symbolic` 验证了这一结果。另一个直接检出分支的对照中，Git 自行拒绝了删除。（RC-002）对直接分支本身的检查有效。接收方的其他工作目录仍可能使用这个分支。
- [F-005][P2] `src/codexspec/cleanup_runtime.py:1118` — 在不区分大小写的文件系统上可能删除其他工作目录正在使用的分支。另一目录的 `HEAD` 或符号引用用不同大小写指向同一个松散引用文件。删除后该目录的 `HEAD` 或别名无法再解析。`review3-ref-spelling` 在本地分支、另一目录的 `HEAD` 和跟踪引用上复现。同拼写的对照组被拦截。（RC-005）分支名比较只看字符串。即使已列出依赖，也会漏掉指向同一文件的别名。接收方的共享别名对照被歧义检查拦截。
- [F-006][P2] `src/codexspec/cleanup_runtime.py:1205` — 分支身份仍不明确时可能误删工作目录登记。工作目录已消失，但同一位置仍有悬空的符号分支，或有仅大小写不同且实际等价的分支。引用列表没有精确匹配项，执行方仍会按旧授权删除准备记录。`review3-remaining-branch` 证实两种情况都保留了分支文件却丢失登记。（RC-006）真正不存在的分支允许清理登记，可解析的符号分支会阻止该操作。跟踪引用另有直接查询。
- [F-007][P2] `src/codexspec/cleanup_runtime.py:182` — 归属记录写入失败后，原调用方无法重试。暂时无法替换 `owner.json` 时，未完成的临时文件留在轮次目录内。再次交接被额外文件挡住，无关的历史副本也一直被视为可能在用。`review3-owner-publication` 在创建、保留、交接三个阶段模拟一次替换失败，正常对照没有残留。（RC-007）创建失败还会留下一个没有可用凭据的目录。安装工具写入的临时文件有独立处理逻辑。
- [F-008][P2] `src/codexspec/cleanup_runtime.py:712` — 路径大小写变化可能让仍需使用的评审结果被删除。在检查与执行之间出现待处理记录，记录中的目录通过另一种大小写拼写指向同一个结果。执行前的复查仍沿用旧授权，依赖方需要的结果被删除。`review3-ledger-feature` 在前缀、摘要及两者都改成大写时复现，原拼写的对照会阻止删除。（RC-008）正在使用或无法读取的登记会阻止删除，旧式路径中的大小写变化仍会被漏掉。
- [F-009][P2] `src/codexspec/cleanup_runtime.py:421` — 缓存位置可能落入受保护的 Git 目录。在不区分大小写的磁盘上，缓存路径以另一种大小写经过同一裸 Git 仓库。字符串前缀检查未能识别该目录，预留、锁和验证副本会写入仓库内。`review3-store-alias` 核对了实际目录身份，原拼写被拒绝，另一拼写在仓库内创建了副本，外部目录对照正常。（RC-009）普通检出目录还会检查 `.git`。裸仓库不具备该标记。Linux 上层挂载只做了代码检查。
- [F-010][P3] `src/codexspec/cleanup_runtime.py:335` — 已核验的历史副本可能每次都无法删除。在不区分大小写的磁盘上，报告或克隆配置的实际文件名与校验时的拼写不同。盘点给出可执行操作，执行时目录列表却无法匹配同一文件，复查后再次失败。`review3-store-alias` 对结果和克隆分别两次重新授权，均提示身份文件缺失。标准名称的对照第一次即成功。（RC-010）同一检查还用于嵌套的 Git 目录和工作区标记。克隆内容可能已经被部分移除。
- [F-011][P2] `tests/test_cleanup_workflow.py:496` — 旧命令迁移测试误把平台换行差异判为内容变化。Windows 的文本写入会使用 CRLF，模板检出使用 LF。三个文件名变体都会因比较新生成的 Markdown 原始字节而失败。`review3-windows-text` 核对了 294 处换行差异。旧命令的原始字节全部保留。（RC-011）安装文本内容相同，其他需要原样保留的文件仍要核对字节。
- [F-012][P2] `tests/test_cleanup_workflow.py:220` — 混合保留场景在 Windows 上可能提前中断。示例测试文件按平台换行写入，合并后却要求固定的 LF 字节。正常保留的文件会触发错误断言，后续整合和依赖复查没有执行。`review3-windows-text` 观察到 19 字节与预期 18 字节的差异。（RC-011）同一场景中的素材使用明确的原始字节。问题限于新增的文本样例。
- [F-013][P2] `tests/test_cleanup_git.py:193` — 隐藏修改用例可能在没有实际差异的情况下要求报告变化。初始提交已经含有 CRLF 时，后续切换换行策略不会自动产生新的文件差异。工作目录与提交内容相同，工具正确返回无修改，测试却要求报告未暂存修改。`review3-windows-index` 的 CRLF 初始文件复现失败，LF 对照产生预期差异并通过。（RC-011）显式指定文本转换的其他用例能区分干净检出和实际修改。

##### Maintenance Suggestions

- [M-001] src/codexspec/cleanup_runtime.py:812 — 统一历史清理所需的身份文件、目录和移除顺序。当前需要对照识别、预检和移除三个位置，才能确定哪些条目必须留到最后。让预检与移除共用一份有序定义，逐项标明文件或目录。修改识别规则时，维护者能够同时核对保护顺序和失败恢复。保留两处独立验证、32 MiB 上限、现有布局、顺序、拒绝重定向、失败恢复和请求协议。 涉及 `src/codexspec/cleanup_runtime.py`、`tests/test_cleanup_runtime.py`。依据为 src/codexspec/cleanup_runtime.py:385–390 按名称区分目录和文件，src/codexspec/cleanup_runtime.py:594–641 验证身份，src/codexspec/cleanup_runtime.py:812–817 再列出移除顺序。

#### Requirements Coverage

complete — 按已确认的 7 项需要、5 条约束、3 项决策和 1 项排除范围检查了 S1 至 S16。普通初始化必须保护可见编辑，旧版升级例外只适用于已确认的已提交定制文件。分支及评审结果的使用情况需要在操作前重新核实。F-001 至 F-010 涉及这些保护规则与恢复能力，F-011 至 F-013 涉及平台测试。开发包和已发布菜单仍分别检查。

#### Verification Summary

- `bash .codexspec/scripts/review-context.sh --feature /Users/xiaoming/code/codexspec-codexspec-worktrees/2026-1214-0053m7-feature-cleanup/.codexspec/specs/2026-1214-0053m7-feature-cleanup` 在选定工作区以只读方式执行，退出码 0。解析器清单与 Git 分段、版本及保留文件摘要一致。
- `git diff --check b5bd0e80a02458be1bf73f0a00608b3cbd66d25b` 退出码 0，未发现空白错误。
- `./.venv/bin/python -B internal/command_template_fragments.py --check-distribution` 退出码 0，分发一致性检查通过。
- `./.venv/bin/python -B -m internal.maintainer_doc_skills --check` 退出码 0，内部技能无需更新。
- `./.venv/bin/ruff check --no-cache <22 个选中 Python 文件>` 退出码 0，22 个 Python 文件通过。
- `./.venv/bin/ruff format --no-cache --check <22 个选中 Python 文件>` 退出码 0，22 个文件格式一致。
- `./.venv/bin/python -B -m mkdocs build --strict --site-dir <work>/site` 退出码 0，严格模式构建成功。
- `./.venv/bin/python -B -m tests.run_pytest -q -o addopts= -o tmp_path_retention_policy=failed -p no:cacheprovider --tb=short --durations=20 tests/test_package_contents.py::test_built_archives_contain_resolvers_and_all_current_command_templates tests/test_distill_review_packaging.py::test_built_archives_contain_complete_distill_review_runtime` 退出码 0，两个归档检查均通过。
- `./.venv/bin/python -B -m tests.run_pytest -q -o addopts= -o tmp_path_retention_policy=failed -p no:cacheprovider --tb=short --durations=20 -n 0 --junitxml=<records>/review-resolver-suite.xml tests/test_runtime_reliability_installation.py tests/test_runtime_reliability_review_context.py` 退出码 1，20 项通过，52 个子测试通过。更新后的 Codex 安装执行 `review-context.sh --uncommitted` 超过 30 秒。
- `./.venv/bin/python -B -m tests.run_pytest -q -o addopts= -o tmp_path_retention_policy=failed -p no:cacheprovider --tb=short --durations=20 -n 2 --junitxml=<records>/review-suite.xml --ignore=tests/test_runtime_reliability_installation.py --ignore=tests/test_runtime_reliability_review_context.py` 退出码 0，互补范围 3,189 项通过、102 项跳过，8 个子测试通过。
- `./.venv/bin/python -B -m tests.run_pytest -q -o addopts= -o tmp_path_retention_policy=failed -p no:cacheprovider --tb=short --durations=20 -n 0 --junitxml=<records>/recheck-resolver-suite.xml tests/test_runtime_reliability_installation.py tests/test_runtime_reliability_review_context.py` 退出码 0，原环境、原限制下重跑两个完整模块，21 项和 52 个子测试通过。首次安装与更新安装均完成。
- `python -B - / review3-helper-eol` 退出码 0，三种安装方式均丢失仅涉及换行的本地修改。正文修改和无改动对照符合预期。
- `python -B - / review3-private-symbolic` 退出码 0，三个引用使用位置均出现悬空别名，当前目录可见的对照受保护。
- `python -B - / review3-ref-spelling` 退出码 0，本地分支、另一检出目录和跟踪引用均遗漏同一文件的另一种拼写。接收方共享别名被拒绝。
- `python -B - / review3-owner-publication` 退出码 0，模拟一次归属记录替换失败，创建、保留和交接均有残留，正常对照无残留。
- `python -B - / review3-ledger-spelling` 退出码 1，首次试验错误地假设未限定范围时只返回一条结果。实际还返回了登记项，未据此判断产品行为。
- `python -B - / review3-ledger-feature` 退出码 0，限定目标特性重测。三种等价拼写均遗漏待用结果，标准拼写对照受保护。
- `python -B - / review3-store-alias` 退出码 0，验证了裸仓库中的等价缓存路径，以及历史报告和克隆配置名称导致的重复失败。
- `python -B - / review3-bare-head` 退出码 0，从裸仓库和关联目录调用时，均可留下无法解析的裸仓库 `HEAD`。正常主分支对照受保护。
- `python -B - / review3-remaining-branch` 退出码 0，悬空引用和大小写别名均未阻止移除登记。正常别名和确实不存在的分支对照有效。
- `python -B - / review3-receiver-checkout` 退出码 0，两次直接检出分支对照均由 Git 拒绝删除，分支和检出目录保留。
- `python -B - / review3-windows-text` 退出码 0，模拟平台写入 CRLF 后，三种旧命令名称和混合保留场景均出现原始字节断言错误。
- `python -B - / review3-windows-index` 退出码 0，模拟初始提交为 CRLF 时，未出现用例所期望的修改。以 LF 提交的对照通过。
- `Python 3.11 -IBS / SHA-256, git ls-tree, git show` 退出码 0，核对 108 个受管文件、8 份目录、发布标签的 27 个命令及 2 个兼容入口、下一版 28 个公开命令。市场指向和版本文件未变。
- `Python 3.11 -IBS / HTMLParser` 退出码 0，48 页、4,596 条站内链接和其中 4,556 个锚点均有效。
- `Python 3.11 -IBS / ElementTree + SHA-256` 退出码 0，合并重试通过的两个模块和其余完整范围，3,312 个用例逐一匹配，3,210 项通过，102 项跳过，另有 60 个子测试通过，146 个清理用例无跳过。

除选定工作区中的只读解析外，项目命令均在有独立 Git 数据和依赖的验证副本中执行。结果、测试报告和复现材料独立保存。命令前后选定内容与 Git 状态一致。退出码为 0 的复现脚本表示完成了观测，其中记录的产品错误仍计入缺陷。Windows 换行按文本写入行为模拟，未在原生 Windows、Linux 实际挂载环境或外部网络上执行。

#### Coverage Gaps

None.

#### Round 3 evidence and treatment

[Event 5](implementation.md#event-5) records the caller's disposition.

Primary F-P-001 and distribution F-D01 describe one ordinary initialization
problem. It is P2 because all three host selections lose Git-visible changes.
The distribution reviewer proposed P3 for the limited extent of that loss.
Primary F-P-002 overlaps Git F-G01 through F-G03. Their three distinct
destinations share one cause. Git F-G01 also covers the bare primary's HEAD.
Primary F-P-003 covers the separate spelling issue. Git F-G04 concerns the
preparation record. Lifetime L-01 through L-04 correspond to F-007 through
F-010 and M-L01 is the separate maintenance suggestion. Distribution F-D02
through F-D04 correspond to F-011 through F-013.

Late ledger references and identity file spellings in the lifetime receipt
qualify the primary review's conclusions about ordinary spellings. Together
with the tracking and initialization cases, these leave four prior obligations
open. The successful two-module rerun resolved the primary verification gap.
Both fixtures used Codex, one fresh installation and one refresh.
The earlier maintenance item about the public command inventory was verified
independently by all four components.

- <a id="r3-f-001"></a> [F-001 · P2](implementation.md#helper-edits-3) from incremental_primary_3 and incremental_distribution_3.
- <a id="r3-f-002"></a> [F-002 · P2](implementation.md#ref-dependencies-3) from incremental_primary_3 and incremental_git_3.
- <a id="r3-f-003"></a> [F-003 · P2](implementation.md#ref-dependencies-3) from incremental_primary_3 and incremental_git_3.
- <a id="r3-f-004"></a> [F-004 · P2](implementation.md#ref-dependencies-3) from incremental_primary_3 and incremental_git_3.
- <a id="r3-f-005"></a> [F-005 · P2](implementation.md#ref-dependencies-3) from incremental_primary_3.
- <a id="r3-f-006"></a> [F-006 · P2](implementation.md#record-remnants-3) from incremental_git_3.
- <a id="r3-f-007"></a> [F-007 · P2](implementation.md#owner-write-3) from incremental_lifetime_3.
- <a id="r3-f-008"></a> [F-008 · P2](implementation.md#cache-identity-3) from incremental_lifetime_3.
- <a id="r3-f-009"></a> [F-009 · P2](implementation.md#cache-identity-3) from incremental_lifetime_3.
- <a id="r3-f-010"></a> [F-010 · P3](implementation.md#proof-recovery-3) from incremental_lifetime_3.
- <a id="r3-m-001"></a> [M-001](implementation.md#proof-maintenance-3) from incremental_lifetime_3.
- <a id="r3-f-011"></a> [F-011 · P2](implementation.md#native-newlines-3) from incremental_distribution_3.
- <a id="r3-f-012"></a> [F-012 · P2](implementation.md#native-newlines-3) from incremental_distribution_3.
- <a id="r3-f-013"></a> [F-013 · P2](implementation.md#native-newlines-3) from incremental_distribution_3.

<a id="round-4"></a>

### Round 4 — Incremental review

The independent primary reviewer was `incremental_primary_4`. The specialists were `incremental_lifetime_4` for review storage, `incremental_git_4` for Git and `incremental_distribution_4` for distribution. Each independently received the current target and neutral obligations. Four receipts matched the selected state before result validation.

Reviewed fingerprint `sha256:ce1cbda1be2dec3dd4aedec8e17851c637966c4bbeaafc0bf20003764d1cb626`.

#### Verdict

**FAIL** — 两项问题可能导致未授权覆盖或移除其他引用。另有 8 项 P2 和 1 项 P3 涉及工作状态保护、缓存归属、失败恢复和分支依赖。

#### Scope

- 默认选择器 `default`。工作区为 `/Users/xiaoming/code/codexspec-codexspec-worktrees/2026-1214-0053m7-feature-cleanup`，分支为 `2026-1214-0053m7-feature-cleanup`。HEAD 为 `d6d6304c4fdef3da410ce56d266552fd151fdbaf`，基线 `origin/main` 及合并基点为 `b5bd0e80a02458be1bf73f0a00608b3cbd66d25b`。没有单提交、父提交或额外关注项。
- 完整特性由 `--feature .codexspec/specs/2026-1214-0053m7-feature-cleanup` 指定。增量评审基于 `sha256:79a03ef43b69fcdf46fc39d98fb42c82f3d6e65e1f5a55d5b68938aea25af184`。决策模式为 `reviewer`。指纹为 `sha256:ce1cbda1be2dec3dd4aedec8e17851c637966c4bbeaafc0bf20003764d1cb626`。记录保存在 `/Users/xiaoming/.cache/codexspec/review/797fd308835574ea54a57974956066b8573c8b3d70922981ed7081842e60bc75/results/sha256-ce1cbda1be2dec3dd4aedec8e17851c637966c4bbeaafc0bf20003764d1cb626`。
- 共 129 项，含已提交 8 项、已暂存 0 项、未暂存 97 项和未跟踪 24 项。11 项差异涉及 P-001 至 P-004 和全部 8 项契约，重新检查 67 项，另有 60 项复核依据后沿用。完整的 127 项中，113 项直接核查、14 项经生成或工具核查。按 `codexspec-process-records-v1` 单独保留 `.codexspec/specs/2026-1214-0053m7-feature-cleanup/implementation.md` 和 `.codexspec/specs/2026-1214-0053m7-feature-cleanup/review-code.md` 的清单信息。内容交由实现方独立核验。
- 主评审和生命周期、Git、分发三位专项评审在独立上下文中完成检查并交回证据。四个分区重新评审，P-005 的未变更部分按原有证据复核。11 组同类问题检查均已完成。确认 11 项缺陷，P0 为 0 项、P1 为 2 项、P2 为 8 项、P3 为 1 项，另有 1 项维护建议。17 项复核要求中 8 项验证通过，其余 9 项仍待处理，分别为 O-1-010、O-2-002、O-3-001 至 O-3-005、O-3-007 和 O-3-009。上轮独立维护项已验证。
- 授权和信任涉及交接凭据与人工选择。进程执行、敏感信息和注入涉及 Git 子进程与配置。文件系统、持久化、并发和生命周期涉及目录身份、锁和消费方。解析和配置涉及请求、清单和项目设置。网络边界涉及指定远端、默认分支和租约。接口兼容、构建和依赖涉及两个宿主、升级、打包和发布标签。
- 依据 INDEX、COMMON、CHANGE 核定检查范围。LOG 和 BUS 检查归属、初始化、依赖关系和用户授权。SEC、CON 和 ROB 检查目录外写入、盘点后的依赖变化和文件状态故障。PER 评估持续保留副本和重复扫描，MAI 对照验证及解析逻辑。Python 检查文件身份、模式、字节和异常，Shell 检查调用参数、Git 引用与协议。适用依据及检查结果保存在 `standards.json`。

#### Findings

- [F-001][P2] `src/codexspec/installations/upgrade.py:107` — 普通初始化会撤销共享脚本或 Codex 技能的本地删除。已提交清理脚本或 Codex 技能的项目，在本地删除相关文件后运行不带 `--force` 的 `init .`。共享脚本或技能被重新创建，未暂存的删除消失，已暂存的删除也会多出一个工作文件。`tracked-helper-status` 在 Codex、Claude、双宿主中均复现共享脚本的未暂存删除被覆盖，还验证了 Codex 的暂存删除。`absent-command-variants` 又重现技能文件两种删除被撤销。（RC-001）共享脚本的发布早于命令提示。拒绝 Claude 更新时命令的删除得以保留，接受更新后会重新创建。Codex 技能没有相应的确认。旧程序升级的例外不适用于这些未提交的改动。
- [F-002][P2] `src/codexspec/cleanup_runtime.py:311` — 尚未创建的维护目录可能被评审缓存占用。在大小写等价的卷上，把缓存配置在尚不存在的工作目录父路径下，并改变父路径的大小写。首次预留会在维护工作区创建文件。随后同一调用方的交接和盘点会拒绝这个位置，维护工作区也无法正常创建。`future-protected-cache` 证实不同拼写在创建后指向同一目录，交接报错。（RC-002）同名路径和已存在的别名均被拦截。独立位置可正常预留和释放。问题发生在受保护的父路径尚无可供比较的文件身份时。
- [F-003][P3] `src/codexspec/installations/upgrade.py:121` — 初始化可能覆盖 Git 标示的脚本执行权限修改。已登记脚本更新前，用户只修改执行权限。Git 使用 `core.filemode=yes` 等等价配置，或文件保留了非所有者执行位。脚本正文仍符合安装清单，检查未发现本地权限变化，写入新版本时重置了文件模式。`tracked-helper-status` 中 `yes` 允许覆盖，`true` 拦截相同改动。`executable-state` 还验证了 `on`、`1`、`True`、配置缺省和移除所有者执行位。（RC-003）新增发布路径依赖已有的预检。干净旧版能正常更新，带变更的文件在部分配置下会从 0755 变为 0644。
- [F-004][P2] `src/codexspec/cleanup_runtime.py:193` — 新建条目后首次读取元数据失败，会留下无法交接的轮次。预留目录、标记或归属临时文件刚创建，第一次读取元数据出现一次暂时错误。失败发生在登记恢复步骤之前。新预留会留下无主目录，已有轮次则无法重试保留或交接。无关历史结果也会一直显示为可能在用。`metadata-fault` 分别在轮次目录、工作目录、标记、初始归属文件、结束和保留时注入一次错误，六项都出现残留。（RC-004）正常交接可释放副本。已有的替换失败测试故障点更晚，未覆盖首次身份读取。
- [F-005][P2] `src/codexspec/cleanup_runtime.py:736` — 盘点历史副本时会先访问项目之外的来源路径。旧副本记录了其他位置的绝对来源路径。只读盘点在判断来源是否属于当前仓库前就查看其文件系统信息。网络文件系统上的路径可能触发额外访问。`origin-membership` 用临时本地目录作为外部路径，记录到一次 `lstat`，随后才拒绝操作。未访问网络。（RC-005）结果文件记录的特性路径先检查成员资格。克隆来源的检查顺序相反，Git 协议设置无法限制这些文件系统调用。
- [F-006][P2] `src/codexspec/cleanup_runtime.py:737` — 工作目录被其他仓库复用后，旧授权仍能删除历史副本。原关联工作目录在 Git 之外移动，另一仓库占用了该路径，原登记仍存在。其他仓库的副本可被当作当前项目的可清理对象。盘点后才发生替换时，旧授权仍可执行。`origin-membership` 复现了两种时序。Git 在两次替换中均未标记登记可修剪。后一次沿用原快照删除成功。（RC-006）有效的主目录、公共 Git 目录和关联目录均可正常清理。仅检查名称或可修剪标志不足以区分已经复用的路径。
- [F-007][P2] `src/codexspec/cleanup_runtime.py:1258` — 另一工作目录的根级符号引用会失效。盘点后，另一工作目录将 `ORIG_HEAD` 指向选中的本地分支、客户端跟踪引用或本地接收仓库分支。原授权依然有效，执行后该工作目录的 `ORIG_HEAD` 不能再解析。`hidden-ref-users` 的三个位置均在授权不变时复现。（RC-007）已有 HEAD、工作目录私有命名空间、变基和二分状态的检查分别生效，但没有列出这种依赖。
- [F-008][P2] `src/codexspec/cleanup_runtime.py:1260` — 删除分支会破坏其他分支已配置的上游。另一分支通过 Git 配置选择本地特性分支或 `origin` 下相应的跟踪引用作为上游。清理后原来可解析的 `@{upstream}` 失效，影响其他分支的状态检查和拉取操作。`hidden-ref-users` 中本地和客户端的原授权均能执行。接收方的配置文件变化使旧授权失效，但重新盘点仍允许删除。（RC-008）分支直接指向提交，现有符号引用检查不会匹配。三个使用不同上游的对照在清理后仍能解析。
- [F-009][P2] `src/codexspec/cleanup_runtime.py:1525` — 远端检查遗漏服务端已公开的标签和其他命名空间中的符号引用。支持协议 v2 的接收端公开一个指向特性分支的符号标签或备注引用。删除远端分支后这些引用失效，操作仍报告成功。`v2-advertised-users` 的离线接收端分别公开 `refs/tags/keep` 和 `refs/notes/keep`。未过滤列表均有两行对应记录，命令使用的过滤列表均为零。（RC-009）同样的别名在分支命名空间中会触发拒绝，普通直接标签保留且不影响操作。试验没有连接外部服务，也不依赖服务器隐藏的引用。
- [F-010][P1] `src/codexspec/cleanup_runtime.py:1253` — 移除已打包的引用时还会删除另一个名称的独立引用。在大小写等价的存储卷上先打包小写引用，再用不同大小写的名称创建松散引用。Git 枚举两个独立名称，实际查找却共用松散文件。只批准一个名称时，清理可能同时移除另一个名称。客户端跟踪引用的另一名称即使指向不同提交也被删除。`packed-and-loose` 对本地、客户端和接收端分别验证同提交及不同提交。相同提交时三处均删除两个名称，客户端的不同提交场景也删除了两个名称。（RC-010）专项评审要求辨别这种存储形式，协调方在本机临时仓库实测确认。不同提交时本地更新和接收端推送会拒绝。相同提交的比较以及对符号引用的保护均不能保证名称独立。
- [F-011][P1] `src/codexspec/commands/installer.py:415` — 自定义命令安装会通过链接覆盖目录外的文件。通过 `install_commands_to_subdir` 安装至自定义目录，已有 `cleanup.md` 是指向其他文件的符号链接或硬链接，或指向不存在文件的符号链接。强制安装会覆盖无关文件，悬空链接在普通安装时也可使程序在其他目录创建文件。`custom-command-destination` 在三种链接场景均写入了命令正文。标准路径均在安装辅助脚本前拒绝。（RC-011）新增清理命令进入原有安装循环。标准路径会预检，其他路径只检查辅助脚本。两个空目录对照均安装了 28 个命令并保留独立文件。

##### Maintenance Suggestions

- [M-001] src/codexspec/cleanup_runtime.py:1485 — 让仓库盘点和跟踪引用检查复用 Git 输出读取逻辑。两处分别构造同一个命令并解码相同的 NUL 分隔字段，修改格式时容易出现偏差。提取一处原始行读取和解析逻辑，保留调用方各自的验证范围。引用字段变化只需在一个位置核查。每次观察仍独立读取，保留原来的验证边界、协议和诊断信息，同步两份安装副本。 涉及 `src/codexspec/cleanup_runtime.py`、`.codexspec/scripts/cleanup-helper.py`、`.claude/commands/codexspec/cleanup-helper.py`。依据为 src/codexspec/cleanup_runtime.py:987–993 在仓库盘点时解析三个字段并逐一检查对象名，src/codexspec/cleanup_runtime.py:1485–1492 构造相同格式，跟踪引用只需对目标验证。

#### Requirements Coverage

complete — 逐项核对 7 项需要、5 条约束、3 项决策、1 项排除范围及 S1 至 S16。普通初始化继续保护用户改动，旧调用方的一步升级例外仅涵盖已确认的专用位置和已提交内容。现有实现仍可能影响其他文件及引用，还需补足缓存隔离、身份和失败恢复。发布检查仍区分已发布菜单和下一版命令。

#### Verification Summary

- `bash .codexspec/scripts/review-context.sh --feature /Users/xiaoming/code/codexspec-codexspec-worktrees/2026-1214-0053m7-feature-cleanup/.codexspec/specs/2026-1214-0053m7-feature-cleanup` 在选定工作区以只读方式执行，退出码 0。解析器清单与 Git 分段、版本及保留文件摘要一致。
- `git diff --check b5bd0e80a02458be1bf73f0a00608b3cbd66d25b` 退出码 0，未发现空白错误。
- `./.venv/bin/python -B internal/command_template_fragments.py --check-distribution` 退出码 0，分发一致性通过。
- `./.venv/bin/python -B -m internal.maintainer_doc_skills --check` 退出码 0，仓库维护技能不需更新。
- `./.venv/bin/ruff check --no-cache <22 个选中 Python 文件>` 退出码 0，22 个 Python 文件检查通过。
- `./.venv/bin/ruff format --no-cache --check <22 个选中 Python 文件>` 退出码 0，22 个 Python 文件格式一致。
- `./.venv/bin/python -B -m mkdocs build --strict --site-dir <work>/site` 退出码 0，严格构建成功。
- `./.venv/bin/python -B -m tests.run_pytest -q -o addopts= -o tmp_path_retention_policy=failed -p no:cacheprovider --tb=short --durations=20 tests/test_package_contents.py::test_built_archives_contain_resolvers_and_all_current_command_templates tests/test_distill_review_packaging.py::test_built_archives_contain_complete_distill_review_runtime` 退出码 0，两个归档检查均通过。
- `./.venv/bin/python -B -m tests.run_pytest -q -o addopts= -o tmp_path_retention_policy=failed -p no:cacheprovider --tb=short --durations=20 -n 0 --junitxml=<records>/review-resolver-suite.xml tests/test_runtime_reliability_installation.py tests/test_runtime_reliability_review_context.py` 退出码 0，两个模块共 21 项和 52 个子测试通过，未修改超时限制。
- `./.venv/bin/python -B -m tests.run_pytest -q -o addopts= -o tmp_path_retention_policy=failed -p no:cacheprovider --tb=short --durations=20 -n 2 --junitxml=<records>/review-suite.xml --ignore=tests/test_runtime_reliability_installation.py --ignore=tests/test_runtime_reliability_review_context.py` 退出码 0，互补范围 3,224 项通过、102 项跳过、8 个子测试通过。
- `python -B - / platform-content` 退出码 0，三个旧命令名称均保留原始内容。模拟 LF 和 CRLF 时分别核实 21,289 和 21,583 字节的完整输出。混合保留和 Git 转换场景均通过。
- `python -B - / tracked-helper-status` 退出码 0，三种宿主组合都撤销了共享脚本的本地删除。`yes` 和 `true` 两种 Git 设置对同一执行权限修改给出不同结果。
- `python -B - / future-protected-cache` 退出码 0，仅改变尚未创建目录的大小写就能占用维护路径，交接随即失败。原名及现存别名都能拦截，独立目录可以释放。
- `python -B - / executable-state` 退出码 0，试验了多种 Git 布尔值、缺省值和仅保留组或其他用户执行位的情况，确认 Git 可见权限变化可能丢失。
- `python -B - / metadata-fault` 退出码 0，创建目录、工作区、标记、初始归属、结束和保留过程中的首次元数据错误均留下残留，正常对照无残留。
- `python -B - / origin-membership` 退出码 0，发现外部来源会先被访问，登记路径复用后仍可清理。主目录、公共目录和真实关联工作目录对照均有效。
- `python -B - / hidden-ref-users` 退出码 0，分别验证三个位置的根级符号引用、上游依赖及不同上游对照。前两类会失效。
- `python -B - / v2-advertised-users` 退出码 0，离线模拟网络检查，标签和备注中的符号引用失效，分支别名被拦截，直接标签保持有效。
- `python -B - / packed-and-loose` 退出码 0，相同提交时三个位置都能一并删除第二个名称。不同提交时客户端仍有这一问题。
- `python -B - / custom-command-destination` 退出码 0，强制安装会通过两类链接覆盖无关文件，非强制安装可通过悬空链接创建文件。标准路径和正常安装对照符合预期。
- `python -B - / absent-command-variants` 退出码 0，Codex 技能的已暂存和未暂存删除均可被自动撤销。Claude 更新被拒绝时命令保持缺失。
- `Python 3.11 -IBS / SHA-256, git ls-tree, git show` 退出码 0，核对 108 份受管文件、8 份目录、已发布的 27 个命令和 2 个兼容入口以及待发布的 28 个命令。版本和市场指向未变。
- `Python 3.11 -IBS / HTMLParser` 退出码 0，48 页的 4,596 条站内链接均有效，含 4,556 个锚点。
- `Python 3.11 -IBS / ElementTree + SHA-256` 退出码 0，3,347 个用例与基线逐项匹配，3,245 项通过、102 项跳过，另有 60 个子测试通过。181 项清理用例全部通过。

除只读选择器外，项目检查均在隔离副本和临时仓库进行。四份评审记录和复现代码均随结果留存。检查前后选定内容、Git 状态及保留文件未变。复现脚本的退出码为 0 表示观测完成，其中记录的异常仍计入缺陷。没有操作用户项目、联系外部远端或发布版本。未在原生 Windows 或真实 Linux 挂载环境执行。

#### Coverage Gaps

None.

#### Round 4 evidence and treatment

[Event 7](implementation.md#event-7) records the caller's disposition.

Primary PR-F1 and distribution F-D003 overlap on local deletions.
F-001 uses P2 because the shared helper is recreated before confirmation
across three host selections. It includes the Codex skill. PR-F3 and
F-D002 both describe the executable-mode issue in F-003. The other
distribution finding F-D001 is F-011. Primary PR-F2 and lifetime L-04
overlap on an absent parent. F-002 uses P2 because both the new review
and the fixed maintenance checkout can be stranded.

Lifetime L-01 through L-03 give F-004 through F-006. Git F-G1 through
F-G3 give F-007 through F-009. The Git review also requested a discriminating
test with two direct names on packed and loose storage. The coordinator
confirmed collateral deletion with equal tips at three sites, and on the
client even with unequal tips. This independently establishes F-010.
M-G1 is a separate suggestion about reading reference data.

The standard replacement and private-namespace cases pass. The lifetime
and Git evidence shows that additional first-read errors and other
reference users still violate the broader obligations. The current
receipt for each component and all eleven probes are retained.

- <a id="r4-f-011"></a> [F-011 · P1](implementation.md#custom-write-4) from incremental_distribution_4.
- <a id="r4-f-001"></a> [F-001 · P2](implementation.md#init-dirty-4) from incremental_primary_4 and incremental_distribution_4.
- <a id="r4-f-003"></a> [F-003 · P3](implementation.md#init-dirty-4) from incremental_primary_4 and incremental_distribution_4.
- <a id="r4-f-010"></a> [F-010 · P1](implementation.md#direct-names-4) from incremental_git_4 and coordinator.
- <a id="r4-f-007"></a> [F-007 · P2](implementation.md#users-4) from incremental_git_4.
- <a id="r4-f-008"></a> [F-008 · P2](implementation.md#users-4) from incremental_git_4.
- <a id="r4-m-001"></a> [M-001](implementation.md#ref-reader-4) from incremental_git_4.
- <a id="r4-f-009"></a> [F-009 · P2](implementation.md#advertised-4) from incremental_git_4.
- <a id="r4-f-002"></a> [F-002 · P2](implementation.md#cache-parent-4) from incremental_primary_4 and incremental_lifetime_4.
- <a id="r4-f-004"></a> [F-004 · P2](implementation.md#identity-read-4) from incremental_lifetime_4.
- <a id="r4-f-005"></a> [F-005 · P2](implementation.md#live-origin-4) from incremental_lifetime_4.
- <a id="r4-f-006"></a> [F-006 · P2](implementation.md#live-origin-4) from incremental_lifetime_4.

<a id="round-5"></a>

### Round 5 — Incremental review

The independent primary reviewer was `incremental_primary_5`. The reviewers `incremental_lifetime_5`, `incremental_git_5` and `incremental_distribution_5` assessed review storage, Git and distribution respectively. Each received only the selected current state, the computed scope and neutral obligations. Their independent evidence was verified against this fingerprint.

Reviewed fingerprint `sha256:41a886345d560c920add3ba775e212347a0bd41e9d3720f885c9fa6fc42d4476`.

#### Verdict

**FAIL** — 冲突的默认分支证据会放行未合并分支的删除，远端也可能连带删除未经选择的分支。另有引用依赖、缓存边界、相对路径、安装保护和语言更新问题。

#### Scope

- 默认选择器 `default`。工作区为 `/Users/xiaoming/code/codexspec-codexspec-worktrees/2026-1214-0053m7-feature-cleanup`，分支为 `2026-1214-0053m7-feature-cleanup`。HEAD 为 `c954f29810642435ee602b6831d084314a9d9de9`，基线 `origin/main` 及合并基点为 `b5bd0e80a02458be1bf73f0a00608b3cbd66d25b`。没有单提交、父提交或额外关注项。
- 完整特性由 `--feature .codexspec/specs/2026-1214-0053m7-feature-cleanup` 指定。本轮按指纹 `sha256:ce1cbda1be2dec3dd4aedec8e17851c637966c4bbeaafc0bf20003764d1cb626` 进行增量检查。决策模式为 `reviewer`。指纹为 `sha256:41a886345d560c920add3ba775e212347a0bd41e9d3720f885c9fa6fc42d4476`。记录保存在 `/Users/xiaoming/.cache/codexspec/review/797fd308835574ea54a57974956066b8573c8b3d70922981ed7081842e60bc75/results/sha256-41a886345d560c920add3ba775e212347a0bd41e9d3720f885c9fa6fc42d4476`。
- 共 132 项，含已提交 10 项、已暂存 0 项、未暂存 98 项和未跟踪 24 项。两份过程记录按规定隔离。可评审的 130 项中变化 15 项，本轮复核 70 项，沿用已核实的 60 项。按 `codexspec-process-records-v1` 单独保留 `.codexspec/specs/2026-1214-0053m7-feature-cleanup/implementation.md` 和 `.codexspec/specs/2026-1214-0053m7-feature-cleanup/review-code.md` 的清单信息。内容交由实现方独立核验。
- 主评审与生命周期、Git、分发三名专项评审分别在独立上下文完成四个受影响分区的检查。P-005 沿用不受影响的证据。八项行为约定均重新核对。116 项直接评审，14 项核对了生成依据。14 项缺陷的 12 组同类问题检查均已完成。本轮收到 20 项复核要求。12 项已验证。O-2-002、O-3-001、O-4-001、O-4-006 至 O-4-009 和 O-4-011 仍有可复现场景。单独核对的 M-001 已通过。
- 授权和信任涉及交接凭据与人工选择。进程执行、敏感信息和注入涉及 Git 子进程与配置。文件系统、持久化、并发和生命周期涉及目录身份、锁和消费方。解析和配置涉及请求、清单和项目设置。网络边界涉及指定远端、默认分支和租约。接口兼容、构建和依赖涉及两个宿主、升级、打包和发布标签。
- 按照 INDEX、COMMON、CHANGE 核定检查范围。LOG 与 BUS 对照实际 Git 语义、用户选择及未合并历史。SEC、CON、ROB 对照挂载、授权后新增依赖和异常重试。PER 与 MAI 检查扫描成本及引用解析。Python 和 Shell 检查字节处理、文件身份、命令参数和协议证据。各项记录见 `standards.json`。

#### Findings

- [F-001][P2] `src/codexspec/cleanup_runtime.py:1448` — 移除工作树或失效注册会切断其他检出目录的引用。在完成盘点后，从另一个检出目录建立一条经过 `worktrees/<id>/HEAD` 的可解析引用，再按原授权清理该工作树。特性分支仍在，但其他目录的引用已无法解析。`administration-dependents` 在主目录和另一个工作树中复现了根级引用及普通分支别名失效。`registration-alias-chains` 对存在和已缺失的目录重复验证了私有引用、间接引用、`ORIG_HEAD` 和等价大小写。（RC-001）`git-view-controls` 证实递归读取会把中间的工作树路径折叠成最终分支。直接指向保留分支或其他工作树的对照仍可用。依据为 CON-001、CON-002、S7–S10。
- [F-002][P2] `src/codexspec/cleanup_runtime.py:1373` — 删除引用前只核对了第一个合并来源。其他分支配置了多个 `branch.<name>.merge` 值，待删引用对应第二项。本地分支、客户端跟踪引用或本地可检查的接收端分支可能被删除，另一分支原本存在的后续合并来源随之消失。`multiple-merge-inputs` 对三个位置分别验证了第二项消失、第一项受保护和无关项仍可用。`additional-merge-mappings` 还复现了短名称、单个工作树的配置、精确映射及通配映射。（RC-002）本地与跟踪端沿用原授权即可触发。接收端配置文件更换后重新申请授权仍可触发。依据为 CON-001、CON-002、S7–S10 和 S12。
- [F-003][P3] `src/codexspec/commands/installer.py:503` — 切换交互语言会抹掉清理命令中用户编辑过的换行符。项目已登记 Claude 清理命令，Git 将命令正文中的一处 CRLF 识别为本地修改。切换交互语言后，工具用默认换行规则重写文件。用户未授权更改的正文或其他字段也会被改写。`language-user-bytes` 将受版本控制的命令设为 `-text`，只修改一处正文换行，切换语言成功后该修改消失。`nontranslated-fields` 复现了混合换行的元数据和整份 CRLF 文件被重写。（RC-003）普通文字、自定义正文中的分隔符与未登记文件均得到保留。新增命令受到 S15、CON-002 和 DEC-003 约束，旧版升级的特例不适用于切换语言。
- [F-004][P2] `src/codexspec/commands/installer.py:503` — 清理命令的空翻译字段会导致下一项自定义设置丢失。已登记的 Claude 清理命令将 `argument-hint` 留空，并把下一行 `allowed-tools` 限定为 `Read`，随后切换交互语言。工具报告成功，原有工具限制整行消失。空的 `description` 也会吞掉随后的独立字段。`nontranslated-fields` 分别复现了 `allowed-tools: Read` 和 `custom: retained` 的丢失。两个文件的正文都没有变化。（RC-004）同一字段非空或相似字段只出现在正文时没有这一现象。这里只归因于此次新增清理命令的语言切换路径，依据为 S15、CON-002 和 DEC-003。
- [F-005][P2] `src/codexspec/cleanup_runtime.py:888` — 单独挂载的使用记录能让仍在使用的评审结果被删除。盘点后出现引用该结果的活跃实施记录，当前清理进程看到的单个记录文件被已结束或无关的记录遮住。挂载信息已显示归属不确定，原授权却仍能删除后续评审需要的结果。`nested-proof-identity` 模拟了单个文件被挂载及目录被挂载。文件级场景的两种可见内容都没有使旧授权失效，原始活跃记录或挂载目录都阻止了删除。（RC-005）一般的已完成记录允许获批的清理继续。只读盘点和持锁复查都会读取这个被挂载的单独文件。依据为 NEED-004、CON-001–003 和 S5、S8、S14。
- [F-006][P3] `src/codexspec/cleanup_runtime.py:950` — 缓存盘点先读取了挂载边界外的身份证据。结果的 `envelope.json` 或历史副本的 `.git`、`config`、`HEAD` 被单独挂载。工具已读取外部内容并据此显示特性和归属信息，后续拒绝删除无法撤回读取。`nested-proof-identity` 在实际读文件和调用 Git 读取配置的位置记录访问。四种挂载布局均发生了越界读取，随后才拦截旧授权。（RC-005）没有挂载的两组对照均可正常盘点和删除。轮次元数据已有独立的提前检查。依据为 NEED-003、CON-002、OUT-001 和 S4、S14。
- [F-007][P2] `src/codexspec/cleanup_runtime.py:800` — 合法的相对 Git 指针会让工作树和它的历史记录无法清理。工作树的 `.git` 使用相对于该工作树的路径，Git 确认了正确的检出目录、管理目录、公用目录和注册。按特性盘点时会漏掉真实历史副本和绝对路径指向该特性的结果，工作树也被误报为指针错误。`supported-pointer-layouts` 通过 Git 独立验证目录和注册后，只改变正向指针的表示形式便复现了三处误判。（RC-007）绝对路径对照可用，外来、错配和重定向指针仍被拦截。当前 Git 不接受手工构造的双向相对注册，结论只依赖 Git 已验证的正向相对指针。依据为 NEED-003–006、S5、S7 和 S10。
- [F-008][P1] `src/codexspec/cleanup_runtime.py:1420` — 默认分支被另一个拼写遮住后，未合并分支仍可能被普通授权删除。文件系统忽略大小写，已打包的 `main` 包含特性提交，新增松散的 `MAIN` 指向更早的提交。Git 枚举值与实际查找结果不一致。工具沿用旧的已合并结论，遗漏尚未合并的提交，无须用户明确放弃就删除了特性分支。`default-branch-resolution` 在 `MAIN`、`Main` 和符号别名三个场景都确认实际祖先检查失败、盘点却显示已合并且没有列出缺失提交，原授权可以删除分支。（RC-008）正常移动 `main` 会列出缺失的提交并拒绝旧授权，无关名称也不会产生误判。这里验证的是分支引用丢失，未声称 Git 对象立即消失。依据为 DEC-001、CON-001–002、S8、S10–S11。
- [F-009][P2] `src/codexspec/cleanup_runtime.py:1659` — 远端公开的符号引用使用另一种拼写时仍会失效。接收端不区分大小写，公开的标签或注释通过大写名称引用小写特性分支。远端检查只能看到通告。按原授权删除目标分支后，通告过的引用不再能解析。`advertised-remote-spellings` 使用临时本地接收端与真实协议 v2 通告。标签、注释和间接引用在操作前都能解析，操作后都失效。（RC-009）直接标签和指向 `main` 的独立引用不受影响。完全相同的拼写和可直接检查的本地接收端都会拦截。仅有已打包目标且引用原本不成立的样例未计为复现。依据为 CON-001–002、DEC-002、S12、S14。
- [F-010][P1] `src/codexspec/cleanup_runtime.py:1666` — 一次获批的远端删除能同时移除另一个公开的直接分支。远端同时通告两个大小写不同的分支。已打包的目标和另一松散分支在接收端共享查找位置且提交相同。清理请求只授权了其中一个分支，删除后两个名称都消失，工具仍报告成功。`advertised-distinct-names` 在执行前确认两个名称均已通告。相同提交的混合存储和附带符号别名的两组都删除了额外的分支。（RC-009）不同提交的租约失败，两个已打包名称和无关名称的对照保留了另一个分支。仅凭通告无法证明混合存储安全。依据为 CON-001–002、DEC-002、S12 和 S14。
- [F-011][P2] `src/codexspec/installations/upgrade.py:104` — 嵌套 Git 仓库中已删除的清理文件会被重新创建。项目的 `.agents` 或 `.codexspec` 单独使用 Git 管理，用户已删除受跟踪的技能或共享脚本，随后不带 `--force` 重新初始化。工作区删除被撤销，或暂存删除之外又出现同名工作文件。`nested-git-deletions` 在项目有无外层 Git 的情况下复现了 15 组误写，覆盖两种删除、单宿主和双宿主。（RC-011）直接以命令目录为起点的 Claude 保护可以识别其上层 `.claude` 仓库。允许强制安装的对照正常。依据为 CON-002 和 S15。
- [F-012][P2] `src/codexspec/installations/upgrade.py:162` — 旧式 Git 换行属性会让初始化误删用户修改。`core.autocrlf=true` 时，共享脚本使用 `!text !eol -crlf`。将已提交的 LF 文件改为 CRLF 后不带 `--force` 初始化。Git 能识别这项改动，工具却把它当成可自动转换的干净副本，三个宿主选项都会覆盖。`effective-attribute-controls` 在三种宿主选择下用真实 Git 差异和 `ls-files --eol` 复现。生效的规则显示 `attr/-text`，`text` 和 `eol` 都未单独指定。（RC-012）显式 `-text` 改动受到保护，真实 `text eol=crlf` 检出没有 Git 差异且可以更新。此处受 CON-002、S15 约束。
- [F-013][P2] `src/codexspec/installations/upgrade.py:178` — 交互式升级仍会沿用已经失效的安装归属。已提交的自定义脚本原本登记在清单中。同版本修复只需更新脚本。等待确认期间清单被换成未登记该脚本的有效版本，用户随后同意原计划。新 CLI 覆盖了已经失去归属依据的脚本，保留缺少该条目的清单，却报告升级成功。`ownership-at-approval` 使用本地版本样例和真实扫描命令。仅在询问时改变清单便复现成功覆盖，直接应用同一计划或计划本身需要写清单时都会停止。（RC-013）清单稳定时正常更新，渲染期间或规划前已经失去归属时受到保护。DEC-003 只给旧调用方例外，新 CLI 仍受 CON-002 和 S15 约束。
- [F-014][P2] `src/codexspec/commands/installer.py:416` — 挂载到命令位置的外部文件会被原地覆盖。普通目录中的 `cleanup.md` 或技能文件是单独挂载的可写文件，或者命令目录本身是挂载点。常规文件类型和硬链接数检查均通过。写入安装内容或翻译时会通过挂载路径改写外部文件，强制更新也没有授权该路径之外的修改。`mounted-output-guards` 及 `mounted-installed-output` 在普通单链接文件上提供对应的挂载表观察值，专用目录、自定义目录、已登记双端命令和语言更新都进入了写入路径。（RC-014）标准路径的未登记文件另有保护。这里模拟了挂载表，未挂载真实外部文件，原子更换脚本的对照也不能证明会原地改写外部内容。命令写入路径的证据直接适用 CON-002 与 S15。

##### Maintenance Suggestions

None.

#### Requirements Coverage

complete — 逐项核对已确认需求、三项决策、排除项和 S1–S16。副本交接、普通升级、安装分发、服务和提交保护的检查仍适用。当前缺陷集中在对使用记录和来源的信任、移除时的引用依赖和合并证明，以及切换语言时保留本地编辑。另验证了嵌套仓库的删除、旧式换行属性、同版本修复的清单变化和安装位置的挂载检查。

#### Verification Summary

- `bash .codexspec/scripts/review-context.sh --feature /Users/xiaoming/code/codexspec-codexspec-worktrees/2026-1214-0053m7-feature-cleanup/.codexspec/specs/2026-1214-0053m7-feature-cleanup` 在选定工作区以只读方式执行，退出码 0。解析器清单与 Git 分段、版本及保留文件摘要一致。
- `git diff --check b5bd0e80a02458be1bf73f0a00608b3cbd66d25b` 退出码 0，选中工作区的隔离副本没有空白错误。
- `./.venv/bin/python -B internal/command_template_fragments.py --check-distribution` 退出码 0，源命令、片段和分发模板的约定一致。
- `./.venv/bin/python -B -m internal.maintainer_doc_skills --check` 退出码 0，维护技能生成器没有要求改动。
- `./.venv/bin/ruff check --no-cache <23 个选中 Python 文件>` 退出码 0，23 个相关 Python 文件没有 lint 错误。
- `./.venv/bin/ruff format --no-cache --check <23 个选中 Python 文件>` 退出码 0，23 个相关 Python 文件均符合格式检查。
- `./.venv/bin/python -B -m mkdocs build --strict --site-dir <work>/site` 退出码 0，严格构建成功。生成目录中的首页已存在，重定向插件按预期跳过该处。
- `./.venv/bin/python -B -m tests.run_pytest -q -o addopts= -o tmp_path_retention_policy=failed -p no:cacheprovider --tb=short --durations=20 tests/test_package_contents.py::test_built_archives_contain_resolvers_and_all_current_command_templates tests/test_distill_review_packaging.py::test_built_archives_contain_complete_distill_review_runtime` 退出码 0，两项实际构建产物检查通过，覆盖解析器、命令模板和评审资源。
- `./.venv/bin/python -B -m tests.run_pytest -q -o addopts= -o tmp_path_retention_policy=failed -p no:cacheprovider --tb=short --durations=20 -n 0 --junitxml=<records>/review-resolver-suite.xml tests/test_runtime_reliability_installation.py tests/test_runtime_reliability_review_context.py` 退出码 0，两个需串行验证的文件通过 21 例及 52 个子测试。
- `./.venv/bin/python -B -m tests.run_pytest -q -o addopts= -o tmp_path_retention_policy=failed -p no:cacheprovider --tb=short --durations=20 -n 2 --junitxml=<records>/review-suite.xml --ignore=tests/test_runtime_reliability_installation.py --ignore=tests/test_runtime_reliability_review_context.py` 退出码 0，其余文件通过 3,307 例和 8 个子测试，跳过 102 例。原有超时未调整。
- `python -B - / multiple-merge-inputs` 退出码 0，临时仓库对三个删除位置分别比较前项、后项和独立配置，共九组。三处均漏掉后项。
- `python -B - / administration-dependents` 退出码 0，两个检出目录的根级和普通间接读取者均会失效，直接指向保留分支的对照正常。
- `python -B - / language-user-bytes` 退出码 0，实际安装和切换语言后，观察到单个正文 CRLF 被覆盖。内容修改和未登记命令的对照得到保留。
- `python -B - / registration-alias-chains` 退出码 0，现存工作树和只剩注册时，链式引用、私有引用、管理目录内的 `ORIG_HEAD` 和等价拼写均可触发。指向另一工作树的对照不受影响。
- `python -B - / nontranslated-fields` 退出码 0，空字段会吞掉随后自定义的元数据。原有混合和整份 CRLF 文件的正文或其他字段也会被改写。正文中的同形字段得到保留。
- `python -B - / additional-merge-mappings` 退出码 0，短名称、单工作树配置、精确及通配映射中，原本可解析的第二来源仍会消失。对照包含不同远端及无关输入。
- `python -B - / git-view-controls` 退出码 0，比较 Git 的直接、递归和上游查询。递归结果有时只剩最终分支，单个来源的真实解析能区别本地、跟踪和特殊映射。
- `python -B - / nested-cache-mounts` 退出码 1，实验中途停止。创建工作树之前读取的仓库信息未包含新来源，历史副本没有进入选定结果。后续用更新的注册信息重跑。
- `python -B - / mounted-proof-controls` 退出码 1，补充核对副本分支后仍缺少来源，未将这次不完整试验作为通过证据。
- `python -B - / cache-fixture-identity` 退出码 0，确认副本分支与来源正确，仓库对象只有主目录，定位为试验初始化次序错误。
- `python -B - / nested-proof-identity` 退出码 0，在创建工作树之后再读取注册，十一组试验完成。文件挂载可绕过记录检查，四种身份材料被提前读取。活跃记录、目录挂载以及普通结果和副本均有对照。
- `python -B - / relative-linked-inputs` 退出码 1，本机 Git 对手工构造的双向相对指针返回非绝对注册，初始实验中止。未将这一布局算作有效复现。
- `python -B - / supported-pointer-layouts` 退出码 0，Git 验证单向相对布局的三个实际目录和当前注册均正确，工具仍漏列两项并拒绝工作树。另测绝对、外来、错配、重定向和失效注册。双向相对布局单独标为本机不支持。
- `python -B - / default-branch-resolution` 退出码 0，默认名称被不同拼写或符号引用遮住后，实际祖先关系与盘点结论矛盾。三次普通旧授权都删除了未合并分支。普通分支移动会使旧授权失效。
- `python -B - / advertised-remote-spellings` 退出码 0，本地接收端真实 v2 通告中，使用另一拼写的标签、注释和间接引用会失效。完全匹配和本地可查的接收端均拒绝删除。
- `python -B - / advertised-distinct-names` 退出码 0，同一提交的两个名称在混合存储下被一起删除。不同提交、两个已打包名称、无关分支及默认分支遮挡为对照。
- `python -B - / legacy-attribute-policy` 退出码 0，初始样例对比目录、换行布局和属性。旧式负属性下三种共享脚本均被覆盖，手工写入的转换对照另做真实检出验证。
- `python -B - / nested-git-deletions` 退出码 0，项目内的独立 `.agents` 和 `.codexspec` 仓库共 15 组发生意外重建，Claude 目录的三组对照得以保留。明确强制安装均可执行。
- `python -B - / ownership-at-approval` 退出码 0，以本地版本样例替代下载。同一版本的修复在提示期间更换清单仍成功，直接计划、渲染时变化和同步更新清单的场景都受到保护。
- `python -B - / mounted-output-guards` 退出码 0，模拟单文件和命令目录挂载。自定义路径及已登记语言更新仍写入文件，标准位置未登记文件有另一层保护。
- `python -B - / effective-attribute-controls` 退出码 0，三种宿主均通过 git diff 验证 `-crlf` 和 `-text` 存在本地差异，只有旧式属性会被漏掉。由 Git 检出的 `text eol=crlf` 文件确实干净且可以更新。
- `python -B - / mounted-installed-output` 退出码 0，先完成安装再模拟挂载，Codex、Claude、语言更新和自定义目录都未在写入前拒绝该目标。实际操作只涉及临时文件。
- `Python 3.11 -IBS / SHA-256, git ls-tree, git show` 退出码 0，按登记的内容规则逐一匹配 108 个文件。v0.7.33 对应 27 个命令及 2 个兼容入口，待发布版本为 28 个命令。核对了 8 个语言目录，市场清单与依赖未变。
- `Python 3.11 -IBS / HTMLParser` 退出码 0，48 个页面的 4,596 个内部链接中有 4,556 个包含锚点，没有失效目标。
- `Python 3.11 -IBS / ElementTree + SHA-256` 退出码 0，两组 XML 互斥。3,430 个用例与基线标识及状态逐一匹配，共通过 3,328 个、跳过 102 个，另有 60 个子测试通过，清理相关用例 264 个。

选择器只读运行，运行项目代码和写入 Git 均在独立副本及其临时样例中进行。检查前后比对输入状态和文件摘要，四份评审证据、实验脚本和失败重试记录随报告保存。实验退出码 0 表示观测完成，产出的反例已单独列为缺陷。文件挂载通过提供挂载表观察值模拟。远端实验使用本地文件传输，没有访问外部项目或进行发布。未在原生 Windows 或特权挂载环境执行。

#### Coverage Gaps

None.

#### Round 5 evidence and treatment

[Event 9](implementation.md#event-9) records the caller's disposition.

Primary F-P01 and Git G-003 agree on the administrative reader in
F-001. F-P02 concerns additional merge inputs in F-002. F-P03 and
distribution D-04 coincide in F-003. A separate adjacent header loss
occurred without any line ending change in the coordinator's F-004.

Lifetime F-L1 and F-L2 identify different consequences of late mount
checks in F-005 and F-006. F-L3 supplies F-007. Git G-001 and G-002
supply F-008 and F-009. A companion check of advertised direct names
found additional deletion in F-010 even with a matching lease. The two
P1 cases concern deletion without the required authorization.

Distribution D-01, D-02, D-03 and D-05 correspond to F-011 through
F-014. Confirmed counterexamples control the open assessment when
ordinary positive controls also pass. The pre-existing previous-client
upgrade decision remains restricted to that caller. There is no new
maintenance recommendation.

- <a id="r5-f-008"></a> [F-008 · P1](implementation.md#default-5) from incremental_git_5.
- <a id="r5-f-009"></a> [F-009 · P2](implementation.md#remote-names-5) from incremental_git_5.
- <a id="r5-f-010"></a> [F-010 · P1](implementation.md#remote-names-5) from coordinator.
- <a id="r5-f-001"></a> [F-001 · P2](implementation.md#git-users-5) from incremental_primary_5 and incremental_git_5.
- <a id="r5-f-002"></a> [F-002 · P2](implementation.md#git-users-5) from incremental_primary_5.
- <a id="r5-f-005"></a> [F-005 · P2](implementation.md#proof-mounts-5) from incremental_lifetime_5.
- <a id="r5-f-006"></a> [F-006 · P3](implementation.md#proof-mounts-5) from incremental_lifetime_5.
- <a id="r5-f-007"></a> [F-007 · P2](implementation.md#pointer-5) from incremental_lifetime_5.
- <a id="r5-f-003"></a> [F-003 · P3](implementation.md#language-5) from incremental_primary_5 and incremental_distribution_5.
- <a id="r5-f-004"></a> [F-004 · P2](implementation.md#language-5) from coordinator.
- <a id="r5-f-011"></a> [F-011 · P2](implementation.md#new-install-5) from incremental_distribution_5.
- <a id="r5-f-012"></a> [F-012 · P2](implementation.md#new-install-5) from incremental_distribution_5.
- <a id="r5-f-013"></a> [F-013 · P2](implementation.md#scan-owner-5) from incremental_distribution_5.
- <a id="r5-f-014"></a> [F-014 · P2](implementation.md#target-mounts-5) from incremental_distribution_5.

<a id="round-6"></a>

### Round 6 — Incremental review

The independent primary reviewer was `incremental_primary_6`. The reviewers `incremental_lifetime_6`, `incremental_git_6` and `incremental_distribution_6` inspected storage, Git operations and distribution. Each worked in a separate context using the same verified target and neutral follow-up list.

Reviewed fingerprint `sha256:a970cd300295b1752fffdc94da6a73fff904cd5c670cbeca6240efe67b066647`.

<!-- The preserved report cites a literal __init__.py path. Automatic strong-style fixes would corrupt that path. -->
<!-- markdownlint-disable MD050 -->

#### Verdict

**FAIL** — 删除远端分支可同时移除本地未合并历史的最后一个引用。另有仓库替换、挂载遮挡、分支依赖、安装写入和语言更新等问题。

#### Scope

- 默认选择器 `default`。工作区为 `/Users/xiaoming/code/codexspec-codexspec-worktrees/2026-1214-0053m7-feature-cleanup`，分支为 `2026-1214-0053m7-feature-cleanup`。HEAD 为 `c87eec04b5019cc7b0a37234bdcae2732b7719ce`，基线 `origin/main` 及合并基点为 `b5bd0e80a02458be1bf73f0a00608b3cbd66d25b`。没有单提交、父提交或额外关注项。
- 完整特性由 `--feature .codexspec/specs/2026-1214-0053m7-feature-cleanup` 指定。本轮基于 `sha256:41a886345d560c920add3ba775e212347a0bd41e9d3720f885c9fa6fc42d4476` 做增量评审。决策模式为 `reviewer`。指纹为 `sha256:a970cd300295b1752fffdc94da6a73fff904cd5c670cbeca6240efe67b066647`。记录保存在 `/Users/xiaoming/.cache/codexspec/review/797fd308835574ea54a57974956066b8573c8b3d70922981ed7081842e60bc75/results/sha256-a970cd300295b1752fffdc94da6a73fff904cd5c670cbeca6240efe67b066647`。
- 共 137 项，含已提交 13 项、已暂存 0 项、未暂存 100 项和未跟踪 24 项。两份过程记录单独隔离。在可评审的 135 项中，18 项发生变化。本轮重新检查 75 项，沿用其余 60 项的已核实证据。按 `codexspec-process-records-v1` 单独保留 `.codexspec/specs/2026-1214-0053m7-feature-cleanup/implementation.md` 和 `.codexspec/specs/2026-1214-0053m7-feature-cleanup/review-code.md` 的清单信息。内容交由实现方独立核验。
- 主评审与生命周期、Git、分发三名专项评审在独立上下文检查 P-001 至 P-004，P-005 沿用未受影响的证据。八项行为约定均已复核。121 项直接检查，14 项核对生成依据。19 项缺陷涉及 14 组已完成的同类问题检查，另有 2 项维护建议。收到的 22 项复核要求中，O-4-006、O-4-008、O-4-009、O-5-004、O-5-005、O-5-008 和 O-5-010 已验证，其余 15 项仍有反例。
- 授权和信任涉及交接凭据与人工选择。进程执行、敏感信息和注入涉及 Git 子进程与配置。文件系统、持久化、并发和生命周期涉及目录身份、锁和消费方。解析和配置涉及请求、清单和项目设置。网络边界涉及指定远端、默认分支和租约。接口兼容、构建和依赖涉及两个宿主、升级、打包和发布标签。
- 依据 INDEX、COMMON 和 CHANGE 确定检查范围。LOG、BUS 核对引用和归属、授权及升级条件。SEC、CON、ROB 核对实际读写位置、并发变化和中断后的处理。PER、MAI 检查扫描范围和维护成本。Python 和 Shell 检查覆盖字节、路径、进程、参数和发布约定。逐项依据见 `standards.json`。

#### Findings

- [F-001][P2] `src/codexspec/cleanup_runtime.py:1528` — 同一远端的另一个名称会掩盖分支依赖。用户通过 `origin` 申请删除已合并的特性分支。已有或新增的本地分支通过 `backup` 拉取同一仓库的该分支。原授权仍能删除远端分支，依赖它的分支随后找不到合并来源。`remote-identity-merge-users` 显示，8 个同仓库场景在操作前能通过另一名称查到目标，重新盘点仍允许操作，操作后该来源消失。（RC-001）复现包括绝对路径、相对路径、文件 URL、地址重写、工作树专属配置及已抓取和未抓取两种状态。同名分支在独立接收仓库中不受影响。依据为 CON-001、CON-002、S8、S12。 `git-configured-pull-inputs` 另用真实 fetch 验证直接路径与多个 URL 中的首项。
- [F-002][P2] `src/codexspec/installations/upgrade.py:361` — 批量升级逐项写入时没有再检查安装清单。同一项目有两项更新。第一项写完后，另一个操作把清单替换为不再登记第二项清理脚本的有效版本。旧计划仍替换或删除第二项。同版本修复甚至会报告成功。`ownership-between-writes` 只在第一项原子写入返回后更换清单。普通、自动同意和升版更新均覆盖了原文件，移除旧文件时也能将它删除。（RC-002）清单稳定时升级成功。版本也变化时虽最终报错，但原文件此前已被替换。依据为 DEC-003、CON-002、S15 及项目安装的 DEC-005、CON-005。
- [F-003][P3] `src/codexspec/commands/installer.py:523` — 切换交互语言会删除多行字段首行的项目注释。已登记的 Claude 命令在 `description: |` 或 `argument-hint: >-` 的首行加有维护说明，随后切换语言。字段翻译成功，但用户写在块标记旁的注释消失。`configured-language-controls` 调用实际 `config --set-interaction-lang`，五种多行字段均丢失首行注释。普通引号值旁的同一注释仍在。（RC-003）`header-field-boundaries` 在空块和普通折叠块中也复现了问题。相邻的工具权限、正文、单行和别名对照均保持不变。依据为 CON-002、NFR-002、S15。
- [F-004][P2] `src/codexspec/commands/installer.py:551` — 切换语言能通过另一个命令改写受保护的清理文件。项目关闭了工作树隔离，`review-code.md` 通过硬链接或符号链接指向带有引号字段名的 `cleanup.md`。即使清理命令未登记，切换语言仍会把另一个命令的说明写入该文件。`language-physical-writers` 在已登记和未登记的两种情况下都复现了别名写入。直接调用更新器也会改写共享文件。（RC-004）独立文件可正常更新，未登记的清理文件保持原样。别名绕过了按文件名进行的检查。依据为 CON-002、DEC-003、S15。
- [F-005][P2] `src/codexspec/commands/installer.py:418` — 自定义安装目录里的其他命令能覆盖刚装好的清理助手。自定义命令目录包含指向尚未安装的 `cleanup-helper.py` 的 `review-code.md` 符号链接，随后强制安装命令集。安装返回成功，助手文件已被另一份 Markdown 命令覆盖，无法再作为 Python 脚本运行。`portable-helper-output-integrity` 在临时目录中安装了 28 个命令，结束后助手内容与维护源不一致。换成指向清理命令的链接时，另一命令的内容失效。（RC-004）`direct-install-sibling-controls` 还证实，标准 Claude 和 Codex 路径会拒绝这种链接，普通自定义安装可完整生成内容。依据为 CON-002、NFR-002、S15。
- [F-006][P2] `src/codexspec/installations/upgrade.py:257` — 初始化仍可能覆盖 Git 认定的换行修改。项目使用 `core.autocrlf=false`，并在安装脚本上设置 `crlf=set` 或 `text=set`。把已提交的 LF 文件改成 CRLF 后不带 `--force` 重新初始化。初始化返回成功，脚本中的本地改动已被新版覆盖。`installed-crlf-refresh-control` 在真实 `init` 中复现两种写法。`git-attribute-spellings` 证实 Git 将带等号的字符串和布尔属性都输出成 `set`，但只有布尔属性在这些条件下允许转换。（RC-006）`git-text-rule-controls` 与 `installed-crlf-refresh-control` 表明，误判字面值会抹掉 Git 可见的修改。`git-equivalent-checkout-protection` 还发现 `text=input` 等四组 Git 认可的干净转换被拒绝。普通 `text`、`crlf` 允许干净转换，`-crlf` 能拦住修改。依据为 CON-002、NFR-002、S15。
- [F-007][P2] `src/codexspec/cleanup_runtime.py:486` — 历史副本可能先读取挂载的 Git 目录，再拒绝清理。旧副本的 `.git` 来自另一卷。系统可识别挂载点，但没有 Linux 挂载表。盘点会读取另一卷的配置及 HEAD，再依据它们标注特性。随后计算用量才阻止删除。`portable-mount-reading` 捕获到两次来自挂载目录的读取，项目仍显示特性名。未模拟挂载时可正常识别。（RC-007）挂载工作副本路径的对照被身份检查挡住。先前只模拟非空挂载表的用例无法验证这种环境。依据为 CON-002、S5、S14、设计 C4 和 C5。
- [F-008][P2] `src/codexspec/cleanup_runtime.py:765` — 绝对特性路径可把其他卷的材料当成清理依据。历史结果的特性路径指向已登记的工作树，`.codexspec`、`specs`、特性目录或工作树的 Git 管理目录之一来自独立挂载。清理助手允许按该特性筛选并在明确授权后删除结果，尽管无法核实归属。`portable-mount-reading` 的四种模拟布局均允许删除。管理目录的两个指针也被直接读取。（RC-007）单独检查外部结果树未覆盖特性目录。存在普通授权检查，但它无法验证另一卷中的归属。依据为 CON-001、CON-002、S4、S5、S14。
- [F-009][P2] `src/codexspec/cleanup_runtime.py:813` — 挂载的 Git 元数据会遮住仍在使用的引用。用户同意清理后，另一个工作树增加 `ORIG_HEAD` 依赖。独立挂载遮住该工作树的管理目录，运行环境只能通过挂载点检查识别它。旧授权仍能删除依赖的分支、工作树或残余登记，解除挂载后引用无法解析。`covered-registration-consumers` 使用临时目录模拟覆盖。三种操作都删除成功，撤下覆盖后原有引用全都失效。（RC-007）`portable-registration-boundaries` 显示对目标自身的挂载检查太晚。`concealed-nested-git-users` 和 `concealed-remote-git-users` 在共享与私有引用子目录、变基标记、客户端跟踪及接收仓库重现了相同失效。无覆盖、挂载表可用和独立目标均有对照。依据为 CON-002、S8、S12、S14。
- [F-010][P2] `src/codexspec/cleanup_runtime.py:745` — 同一路径换成另一仓库后仍能使用旧的缓存清理授权。盘点后将原仓库移走，在同一路径新建仓库。外部缓存位置和文件均未变化。替换后的仓库可以执行原先对相对路径、短名称、无特性历史记录或保留及释放残留副本的授权。`repository-replacement-grants` 中五组旧授权仍被接受并完成删除，两个仓库的公共 Git 目录实体不同。（RC-010）绝对特性路径和旧副本已有独立来源证明，能拒绝旧授权。同一公共目录下从另一工作树执行的三组对照正常。依据为 NEED-003、CON-001、CON-002、S4、S8、S14。
- [F-011][P1] `src/codexspec/cleanup_runtime.py:1876` — 删除已合并的远端分支会连带丢失本地独有历史的最后一个引用。远端特性已指向合并过的提交，本地 `origin/<特性>` 仍是另一个未合并提交的唯一引用。在盘点前它就已存在。预览不展示这段历史。授权删除远端分支后，Git 同时删除本地跟踪引用和它的日志。对象可能暂时仍可找回。`tracking-tip-preservation` 中该提交的可达引用由一个降为零，本地日志和远端分支同时消失。（RC-011）无跟踪映射时 Git 保留了本地引用和日志。授权之后才改变引用也能被拒绝。问题发生在初次观察已经有差异的场景。依据为 NEED-005、CON-001、CON-002、DEC-001、DEC-002、S8、S12。
- [F-012][P2] `src/codexspec/cleanup_runtime.py:1404` — 引用前缀的大小写变化能绕过同一文件检查。在不区分大小写的卷上，另一个根引用以 `REFS/` 或 `ReFs/` 开头，仍能解析到选定引用。本地分支、跟踪引用和可直接访问的接收端均可能在删除后留下断开的引用。`git-root-component-case` 的六组大写及混合拼写在删除前均能解析，删除后全部失效。（RC-012）小写对照在三处都保住了依赖，独立目标则继续可用。网络拼写比较已覆盖整个名称。依据为 CON-002、S7、S8、S12、S14。
- [F-013][P3] `src/codexspec/cleanup_runtime.py:1730` — 从裸仓库调用时无法使用正常的相对远端地址。裸仓库的远端指向同级目录 `../server.git`。Git 能直接列出该远端的分支。助手要求取得不存在的工作树顶层路径，盘点先行失败，无法按用户指定的远端清理。`bare-relative-remote` 在裸仓库和其中的子目录分别用已验证的相对地址复现失败。同一目标的绝对地址和文件 URL 正常。（RC-013）普通工作树根目录及子目录均可按 Git 的基准解析。依据为 NEED-003、DEC-002、REQ-008、NFR-002 和工作树 DEC-006。
- [F-014][P3] `src/codexspec/cleanup_runtime.py:1834` — 无关的符号分支会阻止合法的远端清理。远端公开 `stable` 指向 `main`，与要删除的直接特性分支没有依赖。助手把符号分支的声明当成提交 ID，盘点返回引用不明确。`independent-advertised-branches` 在本地接收端检查和只看协议的两条路径上都收到有效的 v2 声明，均拒绝无关符号分支。（RC-014）普通独立分支及标签未妨碍操作。指向目标的符号引用在两条路径都得到保护。依据为 DEC-002、REQ-008、S12 和 O-5-009。
- [F-015][P2] `src/codexspec/cleanup_runtime.py:1529` — 远端分支使用 Git 支持的短名称时会漏掉拉取依赖。另一分支的合并来源配置为 `<特性>` 或 `heads/<特性>`，使用的远端与用户指定的完全相同。Git 可正常把此来源列为合并输入，但助手允许删除它。之后拉取已无法得到该输入。`git-configured-pull-inputs` 在两种短名称下均先观察到 `FETCH_HEAD` 合并条目，删除后均消失。（RC-015）完整名称受保护。缺少有效合并输入的隐式配置未被误认作成功复现。依据为 CON-002、S7、S8、S12。
- [F-016][P2] `src/codexspec/cleanup_runtime.py:1525` — 删除本地分支会破坏通过同仓库地址拉取的合并来源。另一分支通过有名称的远端或直接路径从本仓库拉取要删除的本地分支。映射的跟踪引用与本地分支路径不同。清理后旧跟踪引用可能还在，但再次拉取时 Git 无法得到原本有效的合并输入。`local-pull-sources` 中六种同仓库来源均能在删除前取得该分支，随后均失去这个输入。（RC-001）现有 `other-mapping` 用例把远端配置为来源仓库自身，虽断言了跟踪引用仍在，却未检查下次真实拉取。真正独立的仓库仍能提供同名来源。依据为 CON-002、S7、S8。 `effective-worktree-pull-configuration` 在本地接收端的工作树配置下也验证了同一缺口。
- [F-017][P2] `src/codexspec/commands/installer.py:418` — 直接安装会重新创建外层仓库中已删除的命令和助手。外层仓库已提交清理文件。用户删除它，随后在 `.claude` 等目录创建独立空仓库，再直接安装命令。安装只看到了较近的空索引，恢复了用户已删除的文件。暂存和未暂存两类删除都受到影响。`direct-enclosing-index-coverage` 中，两个 Claude 位置、自定义目录和嵌套项目根下的 Codex 位置共八种情况均意外重建。（RC-017）首次安装、明确强制、只有一层仓库和把项目根传入的普通 Codex 安装对照均符合预期。依据为 CON-002、NFR-002、S15。
- [F-018][P2] `src/codexspec/__init__.py:1393` — 初始化期间保存的助手修改会被随后安装的文件替换。非强制初始化完成检查后，编辑器在另一个安装步骤中保存、新增或删除清理助手，也可能只改了换行。工具按先前的检查继续写入，刚保存的修改丢失或文件被重新创建。三个宿主选项都可能返回成功。`init-helper-write-window` 在提交助手装好后改变共享清理脚本。十二个修改场景均被覆盖。`claude-final-helper-controls` 在标准、自定义和交互同意的目录下也能复现。（RC-018）清单变更会在后续报错，但脚本发布前未重新检查原有输入。稳定项目更新正常。依据为 CON-002、S15。
- [F-019][P2] `src/codexspec/integrations/codex.py:73` — 命令检查后又发生的删除或编辑会在安装时丢失。一次安装中的旧命令处理步骤结束后，用户删除 Git 已跟踪的 Claude 命令或 Codex 技能，也可能在同意更新后修改 Claude 命令。两个直接安装入口都会重新创建已删除目标。交互同意更新也会覆盖随后保存的 Claude 编辑。`command-writes-after-retirement` 在旧命令处理返回后模拟一次保存或删除，四个删除场景和一次 Claude 编辑均丢失。（RC-018）Codex 的普通编辑会被跳过，内容得以保留。两个没有变化的对照均完成安装。依据为 CON-002、S15。

##### Maintenance Suggestions

- [M-001] src/codexspec/installations/metadata.py:17 — 集中定义四个清理安装路径。安装清单按路径集合识别文件，初始化、渲染和翻译分别重复这些路径，核对每个角色的保护范围需要逐处比对。为四个角色定义有名称的路径常量，用它们建立集合并在对应调用点复用。维护者能直接检查安装和归属检查是否指向同一文件。保持路径、宿主选择、旧升级协议和检查时机不变，独立助手仍仅依赖标准库。 涉及 `src/codexspec/installations/metadata.py`、`src/codexspec/__init__.py`、`src/codexspec/installations/render.py`、`src/codexspec/commands/installer.py`、`src/codexspec/integrations/codex.py`。依据为 src/codexspec/installations/metadata.py:17–22 定义四个路径，src/codexspec/__init__.py:1394、installations/render.py:44,50、commands/installer.py:469 和 integrations/codex.py:60 分别重复角色路径。
- [M-002] src/codexspec/cleanup_runtime.py:1591 — 在单次盘点中复用其他工作树的登记依赖。每个候选工作树都重新枚举其他 Git 上下文，工作树越多，相同的进程调用越多。在本次只读盘点内按上下文收集直接使用者，保留无法确认的状态。执行时取锁后重新收集。减少重复读取同一组 Git 引用和配置的开销。保持定向盘点、错误处理、直接与递归引用的差别和输出不变。独立调用与取锁后的检查不共享旧结果。 涉及 `src/codexspec/cleanup_runtime.py`、`tests/test_cleanup_git.py`。依据为 cleanup_runtime.py:1481–1507、1591、1630–1647 逐个目标扫描其他上下文，`registration-reader-process-counts` 实测 1、3、6 个工作树的登记依赖检查分别调用 Git 3、27、108 次，单独筛选一个目标为 3、9、18 次。

#### Requirements Coverage

complete — 对照已确认需求、三项决策、排除项和 S1–S16。普通交接、同仓库工作树共享、已有引用保护和版本分发均有有效对照。仓库被替换、管理目录被覆盖、同一接收端配置多个名称、连续写入期间清单变化以及更新既有文件等场景仍有缺陷。 对照还覆盖外层 Git 仓库的删除、更新过程中的脚本和命令保存，以及另行同意的上一版升级例外。

#### Verification Summary

- `bash .codexspec/scripts/review-context.sh --feature /Users/xiaoming/code/codexspec-codexspec-worktrees/2026-1214-0053m7-feature-cleanup/.codexspec/specs/2026-1214-0053m7-feature-cleanup` 在选定工作区以只读方式执行，退出码 0。解析器清单与 Git 分段、版本及保留文件摘要一致。
- `git diff --check b5bd0e80a02458be1bf73f0a00608b3cbd66d25b` 退出码 0，选定副本通过空白检查。
- `./.venv/bin/python -B internal/command_template_fragments.py --check-distribution` 退出码 0，命令源、共享片段和两种宿主的分发模板一致。
- `./.venv/bin/python -B -m internal.maintainer_doc_skills --check` 退出码 0，仓库内部技能生成检查通过。
- `./.venv/bin/ruff check --no-cache <25 个选中 Python 文件>` 退出码 0，25 个相关 Python 文件通过 lint。
- `./.venv/bin/ruff format --no-cache --check <25 个选中 Python 文件>` 退出码 0，25 个相关 Python 文件的格式正确。
- `./.venv/bin/python -B -m mkdocs build --strict --site-dir <work>/site` 退出码 0，严格构建成功。首页已有目标时，重定向插件按预期跳过。
- `./.venv/bin/python -B -m tests.run_pytest -q -o addopts= -o tmp_path_retention_policy=failed -p no:cacheprovider --tb=short --durations=20 tests/test_package_contents.py::test_built_archives_contain_resolvers_and_all_current_command_templates tests/test_distill_review_packaging.py::test_built_archives_contain_complete_distill_review_runtime` 退出码 0，两种实际分发包内的解析器、命令模板和评审资源检查通过。
- `./.venv/bin/python -B -m tests.run_pytest -q -o addopts= -o tmp_path_retention_policy=failed -p no:cacheprovider --tb=short --durations=20 -n 0 --junitxml=<records>/review-resolver-suite.xml tests/test_runtime_reliability_installation.py tests/test_runtime_reliability_review_context.py` 退出码 0，两个需串行核验的测试文件通过 21 例及 52 个子测试。
- `./.venv/bin/python -B -m tests.run_pytest -q -o addopts= -o tmp_path_retention_policy=failed -p no:cacheprovider --tb=short --durations=20 -n 2 --junitxml=<records>/review-suite.xml --ignore=tests/test_runtime_reliability_installation.py --ignore=tests/test_runtime_reliability_review_context.py` 退出码 0，其他文件通过 3,453 例及 8 个子测试，跳过 102 例，原有超时配置未变。
- `python -B - / header-field-boundaries` 退出码 0，直接比较翻译前后的 YAML 语义和字节。块标记上的说明丢失，引号、别名、权限和正文有独立对照。
- `python -B - / configured-language-controls` 退出码 0，实际切换语言。五种多行字段的首行注释丢失，单行注释、权限及正文保持原样。
- `python -B - / git-text-rule-controls` 退出码 0，45 组转换规则与真实 Git 差异比较发现，显示相同的属性可有不同语义，既有误放行也有误阻止。
- `python -B - / installed-crlf-refresh-control` 退出码 0，不带强制选项初始化。带等号的两种写法下，Git 识别到修改，CLI 仍覆盖。普通布尔属性可正常更新。
- `python -B - / reuse-and-usage-evidence` 退出码 0，八组缓存试验覆盖活动使用、Linux 单文件挂载、相对指针及正常对照。复查拒绝读取已报告的挂载文件。
- `python -B - / alternate-git-context-names` 退出码 0，按实际解析结果比较根级及普通引用。已解析的直接读取者保留。当前 Git 不支持或不能解析的拼写未计为失效行为。
- `python -B - / git-attribute-spellings` 退出码 0，比较 `check-attr`、`ls-files --eol` 和工作区差异。布尔属性与字面值的第一项显示一致，生效的转换规则不同。
- `python -B - / remote-identity-merge-users` 退出码 0，八个同一接收仓库的场景中，其他名称下可拉取的输入均消失。独立仓库对照仍保留来源。
- `python -B - / ownership-between-writes` 退出码 0，在第一次写入后或最后一次写入后替换安装清单。观察到同版本和升版操作仍更新或移除已失去登记的文件。清单稳定时正常完成。
- `python -B - / language-physical-writers` 退出码 0，实测未登记和已登记命令、符号链接、硬链接、单文件挂载模型、外部父目录和独立文件。其他名称能改写原本应受保护的内容。
- `python -B - / direct-install-sibling-controls` 退出码 0，标准 Claude、Codex 目录能阻止链接写入。自定义入口存在区别。独立命令可正常生成。
- `python -B - / portable-helper-output-integrity` 退出码 0，自定义目录中一个先前悬空的链接让新助手被 Markdown 覆盖，安装仍称成功。普通目录生成 28 个命令并且助手内容正确。
- `python -B - / portable-mount-reading` 退出码 0，模拟无 Linux 挂载表，仍能识别挂载点和设备差异的环境。捕获旧副本配置与 HEAD 读取。三处项目目录及登记目录均能使带绝对路径的结果进入清理。
- `python -B - / repository-replacement-grants` 退出码 0，原路径替换仓库后，旧授权在五种数据上仍有效。两种含来源身份的对照拒绝重放，同一仓库的三个工作树调用正常。
- `python -B - / portable-registration-boundaries` 退出码 0，单独报告挂载点时仍先读取 Git 登记，挂载表报告相同位置时则停止。检查覆盖分支、工作树、残余登记。
- `python -B - / covered-registration-consumers` 退出码 0，九次模拟覆盖及对照。挂载表不可用时，三种删除操作都让恢复后的原始依赖失效。可见依赖及表内挂载均得到保护。
- `python -B - / git-equivalent-checkout-protection` 退出码 0，用索引和 HEAD 确认 Git 对换行转换的判断。四种 Git 认可的干净内容被拒绝更新，普通属性与显式拒绝转换的对照表现正常。
- `python -B - / tracking-tip-preservation` 退出码 0，八组临时仓库分别比较跟踪历史、日志、剩余引用及实际远端。唯一引用和日志可随远端分支一起被删除。没有抓取映射时引用得到保留。
- `python -B - / git-root-component-case` 退出码 0，三种位置、四种拼写。大写或混合大小写的 `REFS/` 前缀能解析，但删除后六个根级读取者失效。小写和独立分支均有对照。
- `python -B - / bare-relative-remote` 退出码 0，裸仓库及子目录中可通过 Git 访问的相对地址均被助手拒绝。绝对地址、文件 URL 和普通工作树正常。
- `python -B - / independent-advertised-branches` 退出码 0，实际 v2 通告中，无关符号分支在两种检查路径都阻止了操作。指向目标的符号引用、直接分支和无关标签的处理正确。
- `python -B - / registration-reader-process-counts` 退出码 0，单次完整盘点含 1、3、6 个工作树时，登记依赖检查分别启动 Git 3、27、108 次。单独检查一个工作树时为 3、9、18 次。追加依赖后原授权失效。
- `python -B - / git-configured-pull-inputs` 退出码 0，真实 fetch 证明短名称、直接路径及多地址配置下存在合并输入，删除后输入消失。完整名称得到保护。
- `python -B - / local-pull-sources` 退出码 0，指向本仓库的六种来源在删除后无法继续提供原有合并输入。独立仓库的同名输入保持正常。
- `python -B - / concealed-nested-git-users` 退出码 0，挂载点可见而无挂载表时，共享或私有引用子目录和变基状态均可能被遮住。挂载整个共享引用根的对照受到保护。
- `python -B - / concealed-remote-git-users` 退出码 0，同样模拟目录覆盖，客户端跟踪和接收端均能使原本有效的符号引用失效。可见依赖、表内挂载和无关引用对照符合预期。
- `python -B - / effective-worktree-pull-configuration` 退出码 0，十二组工作树专属设置中，各分支均能实际取得合并来源。除独立仓库对照外，本地、跟踪和本地接收端还允许删除这一来源。
- `python -B - / direct-installer-enclosing-deletions` 退出码 1，首轮样例中 `git rm` 清掉了空父目录，初始化内层仓库失败。随后先恢复空目录，再核实行为。
- `python -B - / direct-enclosing-index-coverage` 退出码 0，十六组样例中，外层仓库仍跟踪的四种位置共八种删除被意外恢复。正常首次安装、明确强制和非遮挡对照符合预期。
- `python -B - / init-helper-write-window` 退出码 0，三种集成模式下的共享脚本发生编辑、删除、新增和换行变更，均被随后的发布覆盖。清单变化及未改变的情况另有对照。
- `python -B - / claude-helper-write-window` 退出码 0，在旧命令处理结束后改变助手文件，直接及交互路径均会覆盖修改。两种新增样例缺少父目录，未据此下结论。
- `python -B - / claude-established-helper-controls` 退出码 1，补充父目录后直接安装样例完成。预先创建交互样例的命令目录改变了首次安装的提示流程，本次试验中断。
- `python -B - / claude-final-helper-controls` 退出码 0，分别建立直接和交互样例后，十二组完整运行。在标准、自定义和已同意的安装中，后续保存、新增和删除均未被尊重。
- `python -B - / command-writes-after-retirement` 退出码 0，两个宿主直接安装或经 CLI 安装均会恢复步骤间删除的受控命令。经同意的 Claude 更新还会覆盖其后保存的修改。Codex 普通编辑保持原样。
- `Python 3.11 -IBS / SHA-256, git ls-tree, git show` 退出码 0，独立核对实际安装的 108 个文件、八种语言、当前 v0.7.33 的 27 个命令及 2 个兼容入口和下一版 28 个命令。市场版本及依赖未变。
- `Python 3.11 -IBS / HTMLParser` 退出码 0，48 个页面的 4,596 个内部链接均可解析，其中 4,556 个指向锚点。
- `Python 3.11 -IBS / ElementTree + SHA-256` 退出码 0，两个测试分组互斥，3,576 项选择及结果与基线逐项一致。通过 3,474 项，跳过 102 项，另通过 60 个子测试。清理相关 410 项通过。

运行项目代码和修改 Git 的试验仅在独立副本或临时样例中进行。各项检查前后核对目标与副本状态。试验退出码 0 表示成功记录了观测，发现的反例已另列。挂载通过模拟挂载表、挂载点和设备号验证，未执行特权挂载。远端场景使用本地临时仓库，未访问外部项目。未在原生 Windows 上执行，也未发布版本。

#### Coverage Gaps

None.

<!-- markdownlint-enable MD050 -->

#### Round 6 evidence and treatment

[Event 11](implementation.md#event-11) records the caller's disposition.

The primary reviewer supplied F-001 through F-004 and M-001. Git
independently reported F-001. Actual fetches also showed loss of
short merge inputs and branches used through another address for the
same local repository. Those cases are F-015 and F-016. The other Git
observations are F-011 through F-014 and M-002. F-011 concerns loss of
the last reference and its log. It does not assume immediate object loss.

The lifetime component supplied F-007, F-008 and F-010. A related
check showed that an overlay hiding a surviving reader can break
a working reference after an approved removal. F-009 covers this
additional case. Mounted directories were modeled with reported
device and mount information and separate fixture directories.

Distribution D-002 and D-003 independently confirm F-002 and F-003.
They appear once each. D-001 and D-004 are F-017 and F-018. The
coordinator also verified the companion command publication issue
in F-019. Additional controls established the two sibling writers in
F-004 and F-005 and the Git attribute ambiguity in F-006. Two initial
fixture setup errors are recorded with the corrected runs. M-001 and
M-002 remain separate from the functional findings.

- <a id="r6-f-011"></a> [F-011 · P1](implementation.md#tracking-history-6) from incremental_git_6.
- <a id="r6-f-001"></a> [F-001 · P2](implementation.md#pull-sources-6) from incremental_primary_6 and incremental_git_6.
- <a id="r6-f-015"></a> [F-015 · P2](implementation.md#pull-sources-6) from coordinator verification.
- <a id="r6-f-016"></a> [F-016 · P2](implementation.md#pull-sources-6) from coordinator verification.
- <a id="r6-f-012"></a> [F-012 · P2](implementation.md#git-identity-6) from incremental_git_6.
- <a id="r6-f-013"></a> [F-013 · P3](implementation.md#remote-checks-6) from incremental_git_6.
- <a id="r6-f-014"></a> [F-014 · P3](implementation.md#remote-checks-6) from incremental_git_6.
- <a id="r6-f-007"></a> [F-007 · P2](implementation.md#portable-mounts-6) from incremental_lifetime_6.
- <a id="r6-f-008"></a> [F-008 · P2](implementation.md#portable-mounts-6) from incremental_lifetime_6.
- <a id="r6-f-009"></a> [F-009 · P2](implementation.md#portable-mounts-6) from coordinator verification.
- <a id="r6-f-010"></a> [F-010 · P2](implementation.md#repo-grants-6) from incremental_lifetime_6.
- <a id="r6-f-002"></a> [F-002 · P2](implementation.md#owner-sequence-6) from incremental_primary_6 and incremental_distribution_6.
- <a id="r6-f-003"></a> [F-003 · P3](implementation.md#header-comments-6) from incremental_primary_6, incremental_distribution_6 and coordinator verification.
- <a id="r6-f-004"></a> [F-004 · P2](implementation.md#sibling-writers-6) from incremental_primary_6.
- <a id="r6-f-005"></a> [F-005 · P2](implementation.md#sibling-writers-6) from coordinator verification.
- <a id="r6-f-006"></a> [F-006 · P2](implementation.md#git-attributes-6) from coordinator verification.
- <a id="r6-m-001"></a> [M-001](implementation.md#role-paths-6) from incremental_primary_6.
- <a id="r6-m-002"></a> [M-002](implementation.md#registration-reads-6) from incremental_git_6.
- <a id="r6-f-017"></a> [F-017 · P2](implementation.md#enclosing-owners-6) from incremental_distribution_6.
- <a id="r6-f-018"></a> [F-018 · P2](implementation.md#publication-inputs-6) from incremental_distribution_6.
- <a id="r6-f-019"></a> [F-019 · P2](implementation.md#publication-inputs-6) from coordinator verification.

<a id="round-7"></a>

### Round 7 — Incremental review

The independent primary reviewer was `incremental_primary_7`. The reviewers `incremental_lifetime_7`, `incremental_git_7` and `incremental_distribution_7` inspected storage, Git operations and distribution. Each worked in a separate context using the same verified target and neutral follow-up list.

Reviewed fingerprint `sha256:2bd3bd650bbfa94dd8d39e8f52f9987d4da1cd4459903a521954a0afa9c79af1`.

#### Verdict

**FAIL** — 已合并分支或干净工作树仍可能保有单独提交的最后一条恢复记录。另有历史缓存归属、Git 拉取依赖、安装路径和命令更新等问题。

#### Scope

- 默认选择器 `default`。工作区为 `/Users/xiaoming/code/codexspec-codexspec-worktrees/2026-1214-0053m7-feature-cleanup`，分支为 `2026-1214-0053m7-feature-cleanup`。HEAD 为 `3c41c4c53d8790436ef79741a37c142be260eb1b`，基线 `origin/main` 及合并基点为 `b5bd0e80a02458be1bf73f0a00608b3cbd66d25b`。没有单提交、父提交或额外关注项。
- 完整特性由 `--feature .codexspec/specs/2026-1214-0053m7-feature-cleanup` 指定。本轮基于 `sha256:a970cd300295b1752fffdc94da6a73fff904cd5c670cbeca6240efe67b066647` 做增量评审。决策模式为 `reviewer`。指纹为 `sha256:2bd3bd650bbfa94dd8d39e8f52f9987d4da1cd4459903a521954a0afa9c79af1`。记录保存在 `/Users/xiaoming/.cache/codexspec/review/797fd308835574ea54a57974956066b8573c8b3d70922981ed7081842e60bc75/results/sha256-2bd3bd650bbfa94dd8d39e8f52f9987d4da1cd4459903a521954a0afa9c79af1`。
- 共 143 项，含已提交 16 项、已暂存 0 项、未暂存 103 项和未跟踪 24 项。两份过程记录单独隔离。在可评审的 141 项中，28 项发生变化。本轮重新检查 81 项，沿用其余 60 项的已核实证据。按 `codexspec-process-records-v1` 单独保留 `.codexspec/specs/2026-1214-0053m7-feature-cleanup/implementation.md` 和 `.codexspec/specs/2026-1214-0053m7-feature-cleanup/review-code.md` 的清单信息。内容交由实现方独立核验。
- 主评审与生命周期、Git、分发三名专项评审在独立上下文检查 P-001 至 P-004，P-005 沿用未受影响的证据。八项行为约定均已复核。127 项直接检查，14 项核对生成依据。17 项缺陷涉及 13 组已完成的同类问题检查，另有 2 项维护建议。本轮核实 34 项复核要求，19 项已验证。O-4-001、O-5-001、O-5-002、O-5-003、O-5-011、O-6-001、O-6-002、O-6-004、O-6-008、O-6-011、O-6-013、O-6-016、O-6-017、O-6-018、O-6-019 仍有反例。上轮两项维护复核已通过。
- 授权和信任涉及交接凭据与人工选择。进程执行、敏感信息和注入涉及 Git 子进程与配置。文件系统、持久化、并发和生命周期涉及目录身份、锁和消费方。解析和配置涉及请求、清单和项目设置。网络边界涉及指定远端、默认分支和租约。接口兼容、构建和依赖涉及两个宿主、升级、打包和发布标签。
- 依据 INDEX、COMMON 和 CHANGE 确定检查范围。LOG、BUS 核对引用和归属、授权及升级条件。SEC、CON、ROB 核对实际读写位置、并发变化和中断后的处理。PER、MAI 检查扫描范围和维护成本。Python 和 Shell 检查覆盖字节、路径、进程、参数和发布约定。逐项依据见 `standards.json`。

#### Findings

- [F-001][P2] `src/codexspec/commands/installer.py:646` — 切换语言时可能覆盖刚刚保存的命令。刷新器已经比较过原文件，正在准备替换文件。此时用户保存正文、删除命令、更改权限或撤回安装清单里的登记。旧译文会覆盖用户的新状态，普通命令和清理命令都可能受影响。`language-publication-window` 在写完临时文件、执行替换前设置变更。配置命令和直接调用各丢失了五类变更，普通刷新和其他命令均可独立更新。（RC-001）直接安装和批量升级已有相应发布前检查，语言刷新却只在准备临时文件前比较。依据为 CON-002、S15b、O-5-003。
- [F-002][P2] `src/codexspec/cleanup_runtime.py:881` — 历史缓存仍会采用已挂载替换的主工作区作为归属依据。操作系统能够识别挂载，但没有提供挂载表。主工作区或共用 Git 目录在授权之后出现这样的信号。助手仍会从旧副本来源或绝对特性路径推断归属，沿用原授权删除数据。`mounted-primary-cache-origins` 分别模拟主工作区、共用目录与无关路径的挂载。使用主工作区、共用目录和绝对路径的案例在检测到相关挂载后仍然可选且删除成功。（RC-002）`incremental_lifetime_7` 独立确认同一处遗漏。`bare-and-primary-origin-boundaries` 又覆盖裸源、普通主工作区和共用目录，有无挂载表的六个异常案例均放行，无关挂载和正常源也有对照。依据为 CON-002、S4、S14a、O-6-008。 Git 专项 G-005 也指出主工作区与共用 Git 目录的两条提前返回路径。
- [F-003][P3] `src/codexspec/__init__.py:1393` — 首次初始化可能把清理助手或命令写成配置文件。空项目的 `.codexspec/config.yml` 是指向尚不存在的清理助手、命令或技能的符号链接。初始化先创建目标，随后沿链接写入 YAML。校验失败时只留下损坏的文件，下一次普通初始化也无法完成。`config-alias-first-install` 重现了九个失败布局。`config-alias-content-and-retry` 解析出四个配置字段，清单未发布，普通重试失败。三个独立路径的对照均可安装和重试。（RC-003）首轮仅在文件开头查找字段，复测完整解析 YAML。`new-config-alias-during-init` 还重现了临时新增符号链接的风险，普通和强制安装均受影响，硬链接已阻止后续写入。依据为 CON-002、S15b、设计 C2。
- [F-004][P2] `src/codexspec/cleanup_runtime.py:662` — 同一路径的新仓库仍可把旧评审轮次当作自己的缓存。原项目移到别处，同一路径新建不同的 Git 仓库。旧项目已在共享位置留下需保留的轮次或清理残留。新项目重新盘点时会把旧轮次归给当前特性，并能据此删除它。两次操作之间核对授权无法证明创建时的仓库身份。`fresh-inspection-of-replaced-repository` 证实旧授权失效，但新盘点会授予释放原保留轮次的操作。`round-owner-after-checkout-reuse` 还在活跃交接、已释放残留和只剩标记的场景复现了错误认领。（RC-004）共享同一 Git 目录的关联工作树可正常交接和清理，其他路径没有候选项。旧授权失效的既有检查仍然通过。依据为 CON-002、S3、S4、S5。
- [F-005][P2] `src/codexspec/cleanup_runtime.py:1636` — 通过关联工作树管理目录拉取的分支会被误删。另一工作树将供给仓库的 `.git/worktrees/<id>` 用作拉取地址。Git 通过其中的 `commondir` 读取共享分支。助手把这个管理目录当作另一仓库。清理成功后原有合并输入消失。主评审提出了该地址的验证请求。`linked-administrative-fetch-source` 在本地、客户端和接收端均先成功拉取，随后允许删除并失去合并输入。（RC-005）六个以工作树或 `.git` 文件为地址的相关案例已拒绝删除。三个独立仓库对照保留了合并输入。依据为 CON-002、S7、S12b。
- [F-006][P2] `src/codexspec/cleanup_runtime.py:1552` — 清理工作树或残留登记会使另一个工作树的拉取地址失效。盘点后，另一个工作树设置合并来源，使用目标工作树路径、指针文件或管理目录作为 Git 地址。拉取的分支本身会保留。操作仍然使用原授权移除工作树或登记。依赖目录的下一次拉取失败。`registration-serving-pull-input` 实测五种现存工作树地址和一个仅存登记的管理目录。六次授权都未变，操作后六个合并输入全部失效。（RC-006）两个无关来源继续拉取成功。旧测试覆盖了对 `worktrees/<id>/HEAD` 名称的依赖，未覆盖将该目录本身作为地址的消费者。依据为 CON-002、S7、S8。
- [F-007][P2] `src/codexspec/cleanup_runtime.py:1661` — 删除远端分支会中断以本地跟踪引用为来源的拉取。另一工作树通过本仓库的别名、路径或文件地址，把 `refs/remotes/origin/<feature>` 作为合并输入。它可以另行映射到 `refs/catalog/`，也可以没有映射。清理会删除本地跟踪引用。即使跟踪提交已合并，消费者下次拉取也拿不到原来的合并输入。`client-tracking-source-controls` 在授权后增加读取方。六种真实 Git 配置里，执行成功后 `FETCH_HEAD` 中的合并输入从一项变成零项。位于另一个仓库、接收端或其他名称下的三组对照都保留了输入。（RC-007）`tracking-as-pull-input` 还验证了完整、部分和短名称。点号远端的直接上游已被保护。`implicit-pull-input` 区分了没有被 Git 选作合并输入的配置。对照 CON-002、S12b。
- [F-008][P3] `src/codexspec/cleanup_runtime.py:1972` — 未映射的本地跟踪引用会阻止独立的远端删除。当前远端没有配置 `fetch` 映射。本地同名跟踪引用是符号引用，或有另一个工作树仍通过根引用或上游读取它。删除远端分支不会改变这个本地引用，但助手在盘点时就拒绝请求。`tracking-outside-deletion-mapping` 的两组未映射案例均在检查时被拦截。一次性对照仓库里的精确租约删除保留了引用字节与两个读取方的解析结果。`single-suffix-endpoints-and-unmapped-symbols` 另证实，未映射的符号引用也会被拒绝。对照删除保留了它及其指向的分支。（RC-007）十组配置区分了读取本地名称和直接使用接收端分支的情况。有映射时名称确实消失，无映射时应继续保护接收端的真实拉取依赖。依据为 REQ-008、S12a 和 S12b。
- [F-009][P2] `src/codexspec/installations/upgrade.py:150` — 大小写不同的路径会让安装器恢复用户已删除的文件。Git 索引或提交中的文件名或父目录与安装路径仅大小写不同。在不区分大小写的卷上，二者实际指向同一文件。用户在工作区或暂存区删除文件后，非强制安装会把它写回。未暂存删除会从 Git 状态中消失。`recorded-checkout-alias-reinit` 对已登记项目实测。Codex 技能和共享助手的四个删除案例都返回成功并恢复文件。Claude 项目初始化拒绝了另外四个案例。（RC-009）`deleted-destination-spellings` 对直接调用的两个主机和自定义目录重现了 12 次恢复。精确名称被拦截，无关名称可正常安装，四组索引字节均未改写。依据为 CON-002、S15b。
- [F-010][P2] `src/codexspec/cleanup_runtime.py:1626` — 裸仓库子目录里的相对拉取地址会漏掉实际来源。在裸仓库的子目录运行清理。另一条配置用相对路径从当前仓库或接收端拉取特性分支。依赖检查按裸仓库根目录解析地址，未识别子目录中仍可使用的来源。清理后拉取失去原合并输入。`renewed-grants-for-bare-merge-sources` 在拉取后重新盘点。本地和远端各三组配置均获准执行并丢失输入。（RC-010）首次试验发现拉取写入使部分原授权失效。再次盘点排除了这个干扰。根目录和绝对地址对照已受保护，其他仓库的独立输入未受影响。依据为 CON-002、S7 和 S12。
- [F-011][P1] `src/codexspec/cleanup_runtime.py:2072` — 删除远端分支会抹去本地旧提交的最后一条恢复记录。本地跟踪引用曾指向一个单独提交，之后又回到已合并的远端提交。只有跟踪日志还能定位先前的提交。清理只核对当前指针。授权里没有列出旧提交，但按名称删除远端分支时本地日志也被移除。`history-known-only-to-deleted-metadata` 确认没有分支包含该提交。操作前 `git rev-list --all --reflog` 可见，完成后不可见。对象暂时仍存在。（RC-011）另有分支保存提交时仍可定位。没有设置跟踪映射时日志原样保留。一般性日志提示没有披露这次丢失的历史。依据为 CON-001、CON-002 和 DEC-002。
- [F-012][P1] `src/codexspec/cleanup_runtime.py:1318` — 移除干净工作树会抹去分离提交的恢复记录。开发者在分离 HEAD 时提交后切回特性分支，或只有工作树私有的 `ORIG_HEAD`、`FETCH_HEAD` 还记录着单独的提交。清理把这些文件当作可丢弃信息，未列出受影响的提交就删除了登记目录。即便保留特性分支也找不到这些提交。`history-known-only-to-deleted-metadata` 在现存工作树、只剩登记的目录以及两种直接指针中均验证了这一结果。（RC-011）四组另有分支保留的对照仍能定位提交。清理后按完整对象名仍可访问，未声称立即删除对象。依据为 NEED-005、CON-001 和 DEC-001。
- [F-013][P1] `src/codexspec/cleanup_runtime.py:1749` — 删除已合并分支可能丢失其旧提交的恢复记录。特性分支回到已包含的提交。重置前的另一个提交只留在分支的引用日志中。盘点仅披露当前分支提交，允许在未确认旧历史已保留的情况下删除分支及日志。`history-known-only-to-deleted-metadata` 里已合并分支的当前提交不变，删除后早先提交从 Git 引用和日志的遍历结果中消失。（RC-011）有其他分支可达的对照保留了先前提交。当前分支的丢弃授权也仅针对已披露的历史。依据为 CON-001 和 DEC-001。
- [F-014][P1] `src/codexspec/cleanup_runtime.py:1915` — 可直接核对的接收端会丢失旧提交的唯一记录。本地接收仓库对分支开启引用日志。较早的单独提交只记录在目标分支日志中，分支已经回到远端默认分支包含的提交。接收端检查仅采集日志的文件状态。删除成功后没有其他引用或日志记录原提交。`history-known-only-to-deleted-metadata` 在可访问的裸接收端建立独立历史，确认其引用和日志可达性在删除后消失。（RC-011）独立保留该提交的分支仍然可用。本次验证仅涉及能直接读取的本地接收端。依据为 CON-001、CON-002 和 DEC-002。
- [F-015][P3] `src/codexspec/cleanup_runtime.py:1899` — 唯一的本地 Git 地址省略后缀时无法盘点。仅存在 `server.git`，远端地址使用 Git 可直接解析的 `server`。助手要求字面目录存在。用户无法核实或删除这个实际可访问的远端分支。`single-suffix-endpoints-and-unmapped-symbols` 的绝对地址、普通工作区相对地址、裸仓库及其子目录都可由 `git ls-remote` 找到正确提交，助手均报告路径缺失。（RC-015）显式后缀可操作，链接会被拒绝。两个名称都存在时 Git 优先使用字面目录。依据为 NEED-003、NEED-006 和 S12。
- [F-016][P2] `src/codexspec/__init__.py:1393` — 初始化过程中新出现的其他输出路径能覆盖清理助手。写完清理助手后，脚本、文档模板或 `CLAUDE.md` 的路径在后续写入前变成了这个助手的别名。初始化沿着新链接写入其他正文，直到最后检查清单才失败。已经安装的助手失去原有内容。`late-target-alias-in-init-writers` 在脚本和模板的硬链接与符号链接、`CLAUDE.md` 的符号链接共五个布局中重现助手内容变化，失败后未生成清单。（RC-016）`sibling-installation-writers-and-cleanup-output` 里相同的链接在启动前已受保护。新增指向同一助手的其他宿主命令、评审标准和 `AGENTS.md` 没有改写助手。依据为 CON-002、S15。
- [F-017][P2] `src/codexspec/installations/upgrade.py:374` — 从子目录升级时会跳过已登记的干净项目。用户在项目的普通子目录运行 `scan .. --upgrade`，安装清单里已有清理助手且内容已提交，目标版本需要更新或移除它。同一路径的字面形式和物理形式被当作不同工作区，导致 Git 归属检查报错，干净项目无法完成升级。`clean-scan-from-ordinary-parent-directory` 通过真实 CLI 和临时本地版本验证。相对上级、再上一级、含上级成分的绝对路径和移除旧助手均被跳过。（RC-017）同一项目从目录本身或规范绝对路径可升级，新增助手也成功。修改过的助手和经链接跳转的起点未写入。依据为已确认的项目安装升级要求、CON-002 及 S15。

##### Maintenance Suggestions

- [M-001] src/codexspec/cleanup_runtime.py:1750 — 同一次盘点可以复用分支和残留记录的依赖信息。每个没有工作树的候选分支或残留记录都要重新读取所有工作树的配置和引用。在同一次只读盘点中按上下文收集依赖信息，再按各自目标做物理路径和实际来源判断。减少重复启动 Git 的次数。保留独立查询、不确定时拒绝、引用别名校验和取锁后重新读取，不跨调用保存状态。 涉及 `src/codexspec/cleanup_runtime.py`、`tests/test_cleanup_git.py`。依据为 `branch-and-record-dependency-counts` 对三个上下文里的分支、残留和混合清单分别计数，1、3、6 个候选触发 9、27、54 次 Git 调用，单项均为 9 次，cleanup_runtime.py:1642–1670、1750、1763 在每个候选上重复读取相同的上下文。
- [M-002] internal/ci_policy.py:221 — 统一内部命令和兼容入口的名单。发布菜单检查和分发校验分别维护四个内部命令和两个兼容入口。调整名单时需要在两处同步。在已有的标准库策略模块中定义两组名称，维护工具引用同一组常量。下次调整时，发布和本地分发检查不会因名单不同而冲突。保留脚本直接调用、独立的持续集成策略、已发布与待发布命令的分别校验和公开包边界。 涉及 `internal/ci_policy.py`、`internal/command_template_fragments.py`。依据为 `internal-command-classifications` 核对两处名称和实际允许的命令集合，internal/ci_policy.py:221–225 与 internal/command_template_fragments.py:33–39、744 分别引用相同分类。

#### Requirements Coverage

complete — 核对已确认需求、三项决策、排除项及 S1–S16。普通交接、工作树共享、已有引用保护、正常语言更新及两个版本的分发检查均有对照。另行验证了安装清单在暂存区单独发生变化的场景，O-6-002 继续保留。安装路径、历史归属、拉取来源和唯一恢复记录等缺陷见上。

#### Verification Summary

- `bash .codexspec/scripts/review-context.sh --feature /Users/xiaoming/code/codexspec-codexspec-worktrees/2026-1214-0053m7-feature-cleanup/.codexspec/specs/2026-1214-0053m7-feature-cleanup` 在选定工作区以只读方式执行，退出码 0。解析器清单与 Git 分段、版本及保留文件摘要一致。
- `git diff --check b5bd0e80a02458be1bf73f0a00608b3cbd66d25b` 退出码 0，核对完整目标与合并基点的空白差异，未发现错误。
- `./.venv/bin/python -B internal/command_template_fragments.py --check-distribution` 退出码 0，核对命令来源、生成模板和实际分发文件，一致。
- `./.venv/bin/python -B -m internal.maintainer_doc_skills --check` 退出码 0，维护用命令与技能副本一致。
- `./.venv/bin/ruff check --no-cache <28 个选中 Python 文件>` 退出码 0，静态检查覆盖 28 个选中 Python 文件，通过。
- `./.venv/bin/ruff format --no-cache --check <28 个选中 Python 文件>` 退出码 0，28 个 Python 文件格式正确。
- `./.venv/bin/python -B -m mkdocs build --strict --site-dir <work>/site` 退出码 0，严格构建八种语言的文档，成功。
- `./.venv/bin/python -B -m tests.run_pytest -q -o addopts= -o tmp_path_retention_policy=failed -p no:cacheprovider --tb=short --durations=20 tests/test_package_contents.py::test_built_archives_contain_resolvers_and_all_current_command_templates tests/test_distill_review_packaging.py::test_built_archives_contain_complete_distill_review_runtime` 退出码 0，两个归档测试均通过，使用本轮构建的离线安装包。
- `./.venv/bin/python -B -m tests.run_pytest -q -o addopts= -o tmp_path_retention_policy=failed -p no:cacheprovider --tb=short --durations=20 -n 0 --junitxml=<records>/review-resolver-suite.xml tests/test_runtime_reliability_installation.py tests/test_runtime_reliability_review_context.py` 退出码 0，21 个解析和安装可靠性测试、52 个子测试全部通过。
- `./.venv/bin/python -B -m tests.run_pytest -q -o addopts= -o tmp_path_retention_policy=failed -p no:cacheprovider --tb=short --durations=20 -n 2 --junitxml=<records>/review-suite.xml --ignore=tests/test_runtime_reliability_installation.py --ignore=tests/test_runtime_reliability_review_context.py` 退出码 0，其余 3,706 个测试通过，102 个跳过，另有 8 个子测试通过。
- `python -B - / shared-ref-qualifiers` 退出码 0，三个可解析的根引用均阻止了删除。Git 无法解析的六个额外前缀没有作为有效依赖。
- `python -B - / implicit-pull-input` 退出码 0，Git 未把省略远端配置的样例选作合并输入。显式来源得以保留，接收端指向独立来源的对照仍能正常拉取。
- `python -B - / tracking-as-pull-input` 退出码 0，四个能从本机跟踪引用拉取的配置在删除后失去了输入，点号远端的直接上游受到保护。
- `python -B - / client-tracking-source-controls` 退出码 0，六个依赖本机跟踪引用的消费者失去了合并输入，三个独立来源继续可用。
- `python -B - / tracking-outside-deletion-mapping` 退出码 0，十组模式区分实际远端用户和未映射的本地名称。独立 Git 对照证实两次拒绝均涉及不受影响的名称。
- `python -B - / dependency-queries-and-renewal` 退出码 0，1、3、6 个工作树的登记依赖查询分别调用 Git 3、12、21 次。定向盘点分别为 3、9、18 次，新增读取方使旧授权失效，无法核实的其他上下文继续受保护。
- `python -B - / deleted-destination-spellings` 退出码 0，直接入口 12 次恢复不同拼写下已删除的文件。四个精确名称对照均被保护，四个无关名称不影响安装。
- `python -B - / recorded-checkout-alias-reinit` 退出码 0，在已登记项目中改变文件的 Git 拼写。八个用例里四个恢复了同一物理路径的文件，另外四个保留删除。
- `python -B - / fresh-inspection-of-replaced-repository` 退出码 0，原授权不能跨仓库使用，但在原路径替换仓库后重新盘点可以删除旧保留轮次。关联与异址仓库均有对照。
- `python -B - / language-publication-window` 退出码 0，两条刷新路径均覆盖了发布准备期间发生的五类变化。无变化的对照和其他独立命令可正常更新。
- `python -B - / mounted-primary-cache-origins` 退出码 0，主工作区和共用 Git 目录出现模拟挂载信号后，旧副本或结果仍可归属并被删除。
- `python -B - / config-alias-first-install` 退出码 0，九种配置链接均留下异常文件且未发布清单，三种普通安装成功。仅查找文件开头的字段没有确认文件类型。
- `python -B - / linked-administrative-fetch-source` 退出码 0，管理目录可直接供 Git 拉取，三个这样的来源在删除后失效，工作树路径和独立仓库有对照。
- `python -B - / config-alias-content-and-retry` 退出码 0，完整解析九个异常文件，均为具有四个项目配置字段的 YAML 映射，普通重试也失败。
- `python -B - / round-owner-after-checkout-reuse` 退出码 0，活跃交接、已释放但未清完的目录、只剩标记的目录，在替换仓库后均可被清除。原仓库的关联工作树对照正常。
- `python -B - / registration-serving-pull-input` 退出码 0，工作树或登记目录充当拉取地址时，六个消费者在清理后失效，原地分支仍在。两个独立地址不受影响。
- `python -B - / bare-and-primary-origin-boundaries` 退出码 0，无论使用挂载表还是单独的挂载信号，主工作区、直接共用目录和裸仓库的六个异常案例仍允许操作。普通与无关挂载各三组对照正常。
- `python -B - / new-config-alias-during-init` 退出码 0，初始化过程中新增指向共享助手的配置链接，普通和强制安装都写入了 YAML。硬链接被拦截，独立路径成功。
- `python -B - / history-known-only-to-deleted-metadata` 退出码 0，八组位置分别设置独有和已有保留分支的历史。七个独有案例失去原指针或日志，未映射的跟踪日志不变。所有独立保留分支仍可访问对应提交。
- `python -B - / relative-merge-source-in-bare-subdirectory` 退出码 0，首次拉取写入了部分引用，导致先前授权失效。无映射的两次拉取中，原授权仍能删除来源。
- `python -B - / single-suffix-endpoints-and-unmapped-symbols` 退出码 0，可解析的四种省略后缀的唯一地址被拒，显式、字面优先和链接对照符合预期。符号跟踪引用无论有无映射都会阻止操作。独立 Git 对照确认无映射时它及其目标保留。
- `python -B - / renewed-grants-for-bare-merge-sources` 退出码 0，拉取后重新盘点六组相对子目录的来源，清理后均失去合并输入。根目录、绝对地址和独立仓库对照正常。
- `python -B - / branch-and-record-dependency-counts` 退出码 0，固定三个 Git 上下文，分别检查分支、过期记录和混合清单。1、3、6 项完整盘点分别调用 9、27、54 次，定向均为 9 次。新增读取方使旧授权失效。
- `python -B - / sibling-installation-writers-and-cleanup-output` 退出码 0，在两种初始化模式下测试十组布局。除配置链接之外，预置别名均未破坏助手。普通对照安装成功。
- `python -B - / late-target-alias-in-init-writers` 退出码 0，七个写入位置分别设置符号链接、硬链接和独立路径。五组链接导致助手内容变化，七个独立对照全部成功。
- `python -B - / clean-scan-from-ordinary-parent-directory` 退出码 0，模拟已取得的新版本，通过真实 `scan --upgrade --yes` 检查九种起点或项目状态。四种干净更新或移除受到阻止，本目录、绝对路径和新增助手成功。重定向和本地改动没有被覆盖。
- `python -B - / inventory-index-during-ordinary-retirement` 退出码 0，只在第一项完成后修改暂存区里的清单并还原工作区版本。后续清理助手受保护，普通脚本更新与移除仍会发生，随后才报告部分完成。另测到直接暂存目标文件的影响。未干预的对照升级成功。
- `python -B - / internal-command-classifications` 退出码 0，语法树比对证实两个维护工具分别列出了相同的四个内部命令与两个兼容命令。实际策略拒绝内部命令，兼容入口与模板之差为两个。
- `Python 3.11 -IBS / SHA-256, git ls-tree, git show` 退出码 0，逐项核对 108 个安装文件、八个语言目录、已发布 v0.7.33 的 27 个命令与两个兼容入口，以及待发布的 28 个命令。市场设置、版本和依赖未变。
- `Python 3.11 -IBS / HTMLParser` 退出码 0，检查 48 页、4,596 个链接，其中 4,556 个涉及页内锚点，未发现失效链接。
- `Python 3.11 -IBS / ElementTree + SHA-256` 退出码 0，两个分组互不重叠。3,829 个用例的名称与结果逐项匹配，663 个清理用例全部通过。跳过项中 92 个涉及 PowerShell，两个依赖原生 Windows 联接点，其余八个受本机路径规则、测试配置或 Git 空目录限制。

运行项目代码和修改 Git 的试验仅在独立副本或临时样例中进行。各项检查前后核对目标与副本状态。试验退出码 0 表示成功记录了观测，发现的反例已另列。挂载通过模拟挂载表、挂载点和设备号验证，未执行特权挂载。远端场景使用本地临时仓库，未访问外部项目。未在原生 Windows 上执行，也未发布版本。

#### Coverage Gaps

None.

#### Round 7 evidence and treatment

[Event 13](implementation.md#event-13) records the caller's disposition.

The primary reviewer reported F-001 through F-003. The lifetime
and Git reports agree on F-002. The lifetime review also identified
F-004. Reusing an earlier authorization failed as intended. Fresh
inspection under a new repository identity was the failing case.

The Git reviewer reported F-008, F-010 through F-013, F-015 and M-001.
The coordinator verified the primary reviewer's additional transport
case as F-005. Further checks demonstrated F-006 and F-007, the
unaffected-reader variant of F-008, F-009 and the accessible receiving
log in F-014. An initial fetch changed some observations. Renewing
those grants reproduced the exact loss of merge inputs. Lost pointers
and logs can prevent normal recovery even while objects remain on disk.

The server restarted after the Git component wrote its completed
receipt. The original target, mirror and completed component receipts
were rechecked before the remaining component started. No check was
counted twice.

A further check compared aliases present before preparation with
those introduced after the shared helper appeared. F-016 records
five confirmed late writes through a redirected or shared name.

Distribution D1 corresponds to F-017. D2 matches F-001. MD1 is
M-002. The same two lists of commands occur in the policy and local
distribution tools. For O-6-002 the original implementation also
lacked the intervening index check. This retained obligation covers
the confirmed remaining failure without duplicating a new finding.

- <a id="r7-f-011"></a> [F-011 · P1](implementation.md#history-records-7) from incremental_git_7.
- <a id="r7-f-012"></a> [F-012 · P1](implementation.md#history-records-7) from incremental_git_7.
- <a id="r7-f-013"></a> [F-013 · P1](implementation.md#history-records-7) from incremental_git_7.
- <a id="r7-f-014"></a> [F-014 · P1](implementation.md#history-records-7) from coordinator verification.
- <a id="r7-f-002"></a> [F-002 · P2](implementation.md#cache-origin-7) from incremental_primary_7, incremental_lifetime_7 and incremental_git_7.
- <a id="r7-f-004"></a> [F-004 · P2](implementation.md#round-owner-7) from incremental_lifetime_7.
- <a id="r7-f-005"></a> [F-005 · P2](implementation.md#merge-serving-7) from coordinator verification.
- <a id="r7-f-010"></a> [F-010 · P2](implementation.md#merge-serving-7) from incremental_git_7.
- <a id="r7-f-006"></a> [F-006 · P2](implementation.md#worktree-serving-7) from coordinator verification.
- <a id="r7-f-007"></a> [F-007 · P2](implementation.md#merge-tracking-7) from coordinator verification.
- <a id="r7-f-008"></a> [F-008 · P3](implementation.md#merge-tracking-7) from incremental_git_7.
- <a id="r7-f-015"></a> [F-015 · P3](implementation.md#suffix-7) from incremental_git_7.
- <a id="r7-m-001"></a> [M-001](implementation.md#branch-queries-7) from incremental_git_7.
- <a id="r7-f-001"></a> [F-001 · P2](implementation.md#refresh-window-7) from incremental_primary_7 and incremental_distribution_7.
- <a id="r7-f-003"></a> [F-003 · P3](implementation.md#configuration-path-7) from incremental_primary_7.
- <a id="r7-f-009"></a> [F-009 · P2](implementation.md#deleted-spelling-7) from coordinator verification.
- <a id="r7-f-016"></a> [F-016 · P2](implementation.md#later-writers-7) from coordinator verification.
- <a id="r7-f-017"></a> [F-017 · P2](implementation.md#scan-parent-7) from incremental_distribution_7.
- <a id="r7-m-002"></a> [M-002](implementation.md#menu-lists-7) from incremental_distribution_7.

<a id="round-8"></a>

### Round 8 — Incremental review

The independent primary reviewer was `incremental_primary_8`. The reviewers `incremental_lifetime_8`, `incremental_git_8` and `incremental_distribution_8` examined storage, Git operations and distribution. Each inspected the same frozen target in a separate context. The work remaining from earlier rounds was supplied as neutral obligations.

Reviewed fingerprint `sha256:ac52cb300b243ec3b43a8c772addec6f96dd0d95a5daa1c3b43ddc766d1c1a39`.

#### Verdict

**FAIL** — 历史缓存可能被其他仓库认领，浅克隆接收端可能失去分支历史。另有授权、Git 依赖和安装时的写入问题。

#### Scope

- 默认选择器 `default`。工作区为 `/Users/xiaoming/code/codexspec-codexspec-worktrees/2026-1214-0053m7-feature-cleanup`，分支为 `2026-1214-0053m7-feature-cleanup`。HEAD 为 `edc97459b15a851a71642bfe429f43153704535f`，基线 `origin/main` 及合并基点为 `b5bd0e80a02458be1bf73f0a00608b3cbd66d25b`。没有单提交、父提交或额外关注项。
- 完整特性由 `--feature .codexspec/specs/2026-1214-0053m7-feature-cleanup` 指定。增量评审以 `sha256:2bd3bd650bbfa94dd8d39e8f52f9987d4da1cd4459903a521954a0afa9c79af1` 为起点。决策模式为 `reviewer`。指纹为 `sha256:ac52cb300b243ec3b43a8c772addec6f96dd0d95a5daa1c3b43ddc766d1c1a39`。记录保存在 `/Users/xiaoming/.cache/codexspec/review/797fd308835574ea54a57974956066b8573c8b3d70922981ed7081842e60bc75/results/sha256-ac52cb300b243ec3b43a8c772addec6f96dd0d95a5daa1c3b43ddc766d1c1a39`。
- 共 144 项，含已提交 17 项、已暂存 0 项、未暂存 103 项和未跟踪 24 项。可评审的 142 项中，18 项有变化。重新检查相关 82 项，另外 60 项沿用未受影响的证据。按 `codexspec-process-records-v1` 单独保留 `.codexspec/specs/2026-1214-0053m7-feature-cleanup/implementation.md` 和 `.codexspec/specs/2026-1214-0053m7-feature-cleanup/review-code.md` 的清单信息。内容交由实现方独立核验。
- 主评审与生命周期、Git、分发三名专项评审在独立上下文检查 P-001 至 P-004，P-005 沿用未受影响的证据。八项行为约定均已复核。128 项直接检查，14 项核对生成依据。17 项缺陷涉及 11 组同类问题检查，另有 2 项维护建议。32 项复核要求中 21 项已验证，O-5-002、O-5-003、O-6-001、O-6-002、O-6-016、O-7-004、O-7-006、O-7-007、O-7-008、O-7-015、O-7-016 仍有反例。上一轮维护建议 M-002 已验证。上一轮 M-001 在读取成功时通过，失败时的重复查询由本轮 M-002 继续跟进。
- 授权和信任涉及交接凭据与人工选择。进程执行、敏感信息和注入涉及 Git 子进程与配置。文件系统、持久化、并发和生命周期涉及目录身份、锁和消费方。解析和配置涉及请求、清单和项目设置。网络边界涉及指定远端、默认分支和租约。接口兼容、构建和依赖涉及两个宿主、升级、打包和发布标签。
- 依据 INDEX、COMMON 和 CHANGE 确定检查范围。LOG、BUS 核对引用和归属、授权及升级条件。SEC、CON、ROB 核对实际读写位置、并发变化和中断后的处理。PER、MAI 检查扫描范围和维护成本。Python 和 Shell 检查覆盖字节、路径、进程、参数和发布约定。逐项依据见 `standards.json`。

#### Findings

- [F-001][P2] `src/codexspec/cleanup_runtime.py:1690` — 没有上游分支的远端也会依赖待移除的工作树。其他工作树为命名拉取配置了地址，指向目标工作树、Git 指针文件或仍有效的管理目录，未设置分支合并来源。移除工作树或登记会使这个拉取地址失效，所需分支仍在。`named-fetch-and-endpoint-lifetime` 在盘点后加入地址。八个依赖场景均沿用原授权完成移除，随后拉取从成功变为退出码 128。（RC-001）相对地址、重写、通配映射和没有映射均可重现。独立来源在移除后仍可用。依据为 NEED-005、CON-001、CON-002 及 S7、S8。
- [F-002][P2] `src/codexspec/cleanup_runtime.py:1766` — 精确拉取映射仍可能丢失所需的引用。某个远端明确拉取指定分支或跟踪引用，未配置分支合并来源。即使本地仍有旧副本，清理也会移除这个来源，下一次按名称拉取失败。`exact-source-fetches-without-merge-inputs` 复测本地、客户端、接收端及两种跨仓库方向。五种布局各用全名和短名，十次移除后拉取均从成功变为退出码 128。显式拉取主分支并额外要求获取目标时，六个配置在清理后连主分支也无法正常拉取。（RC-001）十五个独立仓库、其他来源和通配对照都能再次拉取。依据为 NEED-005、CON-002 及 S7、S12。
- [F-003][P2] `src/codexspec/cleanup_runtime.py:2071` — 接收端工作树可能使用客户端即将删除的跟踪引用。本地可核验的接收仓库里有工作树从客户端拉取该跟踪引用作为合并来源。检查遗漏了从接收端到客户端的依赖。按名称删除远端分支会同时切断这里的合并来源。`receiver-consumes-client-tracking-source` 先验证真实拉取，再复用配置前的授权。七次删除后合并来源都不再可用。（RC-003）未映射引用、独立仓库和无关名称三个对照仍可拉取。前后两次检查都只比较了另外三个方向。依据为 CON-001、CON-002、DEC-002 及 S12。
- [F-004][P2] `src/codexspec/integrations/codex.py:114` — 分次补写 Codex 项目说明时可能改坏已安装文件。完成前一段说明后，`AGENTS.md` 变成指向清理助手或技能的链接。后续说明写入了目标文件。直接安装还可能报告成功，初始化则在文件已损坏后才报错。`codex-context-between-injections` 覆盖直接安装、Codex 和双宿主初始化。两个时点分别用符号链接和硬链接，十二次目标正文都改变。（RC-004）直接安装四次返回成功，六个独立文件对照未受损。模式位相同不能证明内容安全。依据为 CON-002 及 S15。
- [F-005][P2] `src/codexspec/__init__.py:1413` — 后续评审标准写入可能覆盖刚安装的清理文件。初始化写完首个评审标准后，另一个标准的路径变成指向新助手、命令或技能的链接。批量检查没有覆盖后续写入时的实际目标。最终校验能报错，此时正文已被评审标准替换。`pending-standard-destination-substitution` 中十次覆盖都留下了 `index.md` 的内容。挂载模拟还显示，写入标准时未拒绝已报告的挂载目标。（RC-004）三个普通对照都成功，三个未强制覆盖的对照保住原始内容。标准复制逻辑原有，本次新增的助手和安装顺序使目标受影响。依据为 CON-002 及 S15。
- [F-006][P2] `src/codexspec/cleanup_runtime.py:1559` — 另一个工作树的推送地址可能随登记一同失效。有效推送地址使用目标工作树或它的管理目录，拉取地址可以完全独立。旧授权仍能移除目标，之后已有的推送配置失去地址。`configured-push-endpoints-in-other-checkouts` 在本地临时仓库使用 `git push --dry-run`。八个场景由成功变为退出码 128，确认没有写入测试分支。（RC-001）独立地址仍可用。推送专用地址、多个地址、路径重写及仅存管理目录均可能失效。依据为 NEED-005、CON-002 及 S7。
- [F-007][P2] `src/codexspec/cleanup_runtime.py:1559` — 精确推送来源未纳入清理前的依赖检查。其他工作树通过 `remote.<name>.push` 指定要推送的本地分支或跟踪引用。分支或跟踪引用删除后，原本可用的命名推送缺少明确来源。`configured-exact-push-source-dry-runs` 对本地、跟踪和接收端各测全名、短名和同名映射。九次预演原本成功，删除后都返回 1。另外测试表达式和省略前缀的写法，十一种有效配置都在操作后失效。（RC-001）六个通配和其他来源对照继续成功，独立目标仓库始终为空。依据为 NEED-005、CON-002 及 S7、S12。
- [F-008][P1] `src/codexspec/cleanup_runtime.py:810` — 重新盘点时，新仓库可以把前一个仓库的评审结果列为可删。原仓库移出后，另一个仓库占用同一路径，原评审结果还在外部目录。新仓库能针对错误归属的结果签发新观察值，按这个值和指纹批准后会删掉原报告及证据。`replacement-before-historical-inventory` 在新仓库确认原目标提交不存在。相对路径、短名、无特性和重建的绝对路径都生成了新授权并完成删除。（RC-008）旧授权全部失效。同仓库的四个关联调用保留原指纹并成功。缺陷发生在首次归属判断，早于授权更新。依据为 NEED-003、NEED-004、CON-002 及 C4。
- [F-009][P1] `src/codexspec/cleanup_runtime.py:932` — 前一个仓库的旧评审副本也可能被错误认领。旧副本记录的来源地址被新仓库占用，新仓库没有原提交。按新仓库生成的清单审批，可移除仍包含旧仓库独有历史的副本。`replacement-before-historical-inventory` 对工作树、公共 Git 目录及分离 HEAD 三组均重现。目标提交在副本中存在，在新仓库中不存在。（RC-008）仅核验当前地址和 HEAD 的写法，未核验与历史的联系。三个同仓库对照均成功，外来地址和无效登记已有独立保护。依据为 NEED-002、NEED-004、CON-002 及 C4。
- [F-010][P2] `src/codexspec/cleanup_runtime.py:738` — 等待清理锁时已更换仓库，交接仍使用先前身份。生命周期调用读完仓库身份后等待外部锁，期间只有公共 Git 目录被替换。获取锁后可错误结束旧轮次，或以离开的仓库身份创建当前调用方无法继续处理的轮次。`identity-changed-during-lock-contention` 用真实排他锁确认三次等待。新建和留存写入不匹配的归属，完成交接还移除了旧副本。（RC-010）三个关联调用对照的归属和结果都正确。手动路径已在锁内重查。依据为 NEED-001、NEED-002、CON-002、CON-003 及 C3。
- [F-011][P2] `src/codexspec/cleanup_runtime.py:1573` — 尚未首次提交的工作树也会使用已有合并来源。一个工作树的 HEAD 已指向新分支，分支自身还没有提交，工作树已经设好拉取地址和合并来源。分支列表中没有这个新名字，清理会让它第一次合并所需的输入消失。`unborn-merge-readers` 使用有效配置和真实拉取。在五种观察关系下，首项及后续位置共十次操作都让原本有效的合并输入消失。（RC-011）五个独立来源都仍能拉取。普通分支的四个依赖得到保护，另一个跨仓库方向也受 F-003 影响。依据为 NEED-005、CON-002、S7 和 S12。
- [F-012][P2] `src/codexspec/cleanup_runtime.py:1632` — 普通目录里的 HEAD 文件会遮住实际拉取来源。有效来源位于带 `.git` 后缀的仓库，省略后缀的同名普通目录里也有 HEAD 文件。检查在普通目录停止，未发现实际提供分支的仓库。删除后另一工作树失去来源。`exact-merge-supplier-with-suffix-fallback` 的客户端和接收端均能事先拉取。六个含无关 HEAD 的配置在删除后都失去了合并输入。（RC-012）空目录和无同名目录的依赖得到保护。有效同名仓库继续提供独立来源，重定向拒绝操作。依据为 CON-002、S7 和 S12。
- [F-013][P3] `src/codexspec/cleanup_runtime.py:2035` — 存在同名普通目录时无法选择实际可用的远端。地址省略 `.git` 后缀，存在同名普通目录，Git 能找到唯一的实际仓库。助手停在同名目录，无法完成盘点和已经支持的远端清理。`ordinary-path-before-suffixed-endpoint` 中七个地址可直接列出目标分支，但助手均报告缺少路径。（RC-012）另核对有效同名仓库优先、重定向拒绝及直接指定地址。普通文件连 Git 也不能列出分支，未计为反例。依据为 NEED-003、DEC-002 及 S12。
- [F-014][P1] `src/codexspec/cleanup_runtime.py:2202` — 客户端有完整历史时可能误判浅克隆接收端已经合并。客户端能从默认分支追到目标提交，但可直接检查的接收仓库有浅克隆边界，它的默认分支追不到该提交。客户端仍会为删除签发授权，执行后接收端可能不再有引用能追到该提交。`ancestry-at-a-shallow-receiver` 比较两端相同提交的祖先判断。客户端返回 0、接收端返回 1 的五组均允许删除，四组在接收端从一个持有引用降到零个。（RC-014）另一个独立引用可保留提交，但仍不能证明默认分支包含目标。完整接收端和默认分支同提交的对照通过。未声称对象已被立即回收。依据为 DEC-002 及 S12。
- [F-015][P2] `src/codexspec/cleanup_runtime.py:2218` — 更换发起仓库后仍可复用无跟踪映射的远端删除授权。旧仓库未配置拉取映射，另一个克隆在同一路径使用相同远端名称和地址，目标提交可用。即使发起仓库已经变更，先前批准的请求仍能删除远端分支。`sender-identity-on-remote-approval` 确认公共目录身份不同、原授权摘要相同，执行后接收端分支已消失。（RC-015）有映射的同路径替换和两个异路径替换均被拒绝，原仓库与关联调用的四个对照正常。依据为 CON-001、CON-002 及 S8、S12。
- [F-016][P2] `src/codexspec/installations/upgrade.py:391` — 升级时另一个仓库里暂存的清单变更可能失去保护。项目和内层或外层仓库都跟踪安装清单。第二个仓库只在索引中移除助手归属，磁盘文件仍与原文一致。升级可以继续改写或退役助手并发布成功清单，尽管另一个仍在跟踪该文件的仓库已经变更归属。`second-owner-staged-inventory-before-change` 中，两种嵌套方向共八次仍报告成功。既有预先暂存，也有首个输出之后的暂存。（RC-016）助手本身出现暂存变化时已有保护，清单和普通脚本缺少同样核验。另一个索引的无关变化不应阻断升级。依据为 CON-002 及 S15b。
- [F-017][P3] `src/codexspec/commands/installer.py:599` — 翻译显式空键可能破坏下一项 YAML 设置。命令头包含只有问号标记、没有冒号的 `description` 或 `argument-hint`，其后可以紧跟 `allowed-tools`。空值的位置落在下一个标记。直接插入译文会让无关字段改名，甚至使整个命令头无法解析。`empty-explicit-key-and-neighbor-frontmatter` 的直接更新和 `cli-explicit-empty-fields-in-current-checkout` 各有五个有效头在更新后损坏。（RC-017）有冒号的空值、显式值和普通写法成功，正文保持原有换行。第一次 CLI 调用未进入当前项目的更新流程，后续明确选中当前工作树重做。依据为 CON-002、NFR-002 及 S15。

##### Maintenance Suggestions

- [M-001] src/codexspec/cleanup_runtime.py:895 — 在一次盘点中复用同源缓存的 Git 元数据检查。绝对路径的评审结果和旧副本重复扫描同一个仓库，多个条目来自同一工作树时也会重复启动 Git。在一次盘点内共享同一 Git 目录的元数据检查，并按已核验的来源复用相同事实。减少多轮评审积累后重复遍历引用树和启动 Git 的开销。保留逐项的内容、证据、来源及挂载保护。每次重新盘点或执行都要重新核验，单项查询只检查需要的对象。 涉及 `src/codexspec/cleanup_runtime.py`、`tests/test_cleanup_runtime.py`。依据为 `repeat-origin-and-metadata-scan-counts` 对同来源的 1、4、8 个结果和旧副本分别触发 1、4、8 次共享树遍历及来源查询。两种来源混合时仍然逐项重复，单项各一次，cleanup_runtime.py:841–876、895、915–918、1055–1084 在逐项分类时重查同一棵树，变化后 12 个对照均在执行时拒绝。
- [M-002] src/codexspec/cleanup_runtime.py:1716 — 依赖查询失败时也应避免逐个候选重复检查。依赖信息只有成功时才复用。遇到无法核验的同一观察者或后续合并来源时，每个分支和残余登记都会重做失败的检查。同一次盘点中保存受影响的失败结果，按查询范围复用诊断。在有无法判定的观察者时，多个候选只需承担一次相同的失败查询。保留拒绝原因及每个候选的保护结果。重新盘点和执行时独立检查，避免把一次失败沿用到后续操作。 涉及 `src/codexspec/cleanup_runtime.py`、`tests/test_cleanup_git.py`。依据为 `dependency-read-failure-cost-and-renewal` 用 1、4、8 个目标和一个有共享控制文件的观察者实测，公共引用读取分别重复 1、4、8 次。额外合并来源解析失败也重复相同次数，cleanup_runtime.py:1716–1718、1769–1778 的属性只保留成功结果。修复观察者后，两处上下文每次合计读取两次，后续变化仍能阻止操作。

#### Requirements Coverage

complete — 对照全部确认需求、三项决策、排除项及 S1–S16。检查关联调用、身份替换、排队交接、授权后发生的变化、独立保留的历史、实际拉取和推送来源、两种宿主更新及旧调用方例外。首次盘点的历史归属、排队期间的身份、已配置的来源和多次写入仍有问题。另核对第二份索引、合法 YAML 空键和接收端提交图，这三类都有实际反例。

#### Verification Summary

- `bash .codexspec/scripts/review-context.sh --feature /Users/xiaoming/code/codexspec-codexspec-worktrees/2026-1214-0053m7-feature-cleanup/.codexspec/specs/2026-1214-0053m7-feature-cleanup` 在选定工作区以只读方式执行，退出码 0。解析器清单与 Git 分段、版本及保留文件摘要一致。
- `git diff --check b5bd0e80a02458be1bf73f0a00608b3cbd66d25b` 退出码 0，选定副本通过空白检查。
- `./.venv/bin/python -B internal/command_template_fragments.py --check-distribution` 退出码 0，命令源、共享片段和两种宿主的分发模板一致。
- `./.venv/bin/python -B -m internal.maintainer_doc_skills --check` 退出码 0，仓库内部技能生成检查通过。
- `./.venv/bin/ruff check --no-cache <28 个选中 Python 文件>` 退出码 0，28 个相关 Python 文件通过 lint。
- `./.venv/bin/ruff format --no-cache --check <28 个选中 Python 文件>` 退出码 0，28 个相关 Python 文件的格式正确。
- `./.venv/bin/python -B -m mkdocs build --strict --site-dir <work>/site` 退出码 0，严格构建成功。首页已有目标时，重定向插件按预期跳过。
- `./.venv/bin/python -B -m tests.run_pytest -q -o addopts= -o tmp_path_retention_policy=failed -p no:cacheprovider --tb=short --durations=20 tests/test_package_contents.py::test_built_archives_contain_resolvers_and_all_current_command_templates tests/test_distill_review_packaging.py::test_built_archives_contain_complete_distill_review_runtime` 退出码 0，两种实际分发包内的解析器、命令模板和评审资源检查通过。
- `./.venv/bin/python -B -m tests.run_pytest -q -o addopts= -o tmp_path_retention_policy=failed -p no:cacheprovider --tb=short --durations=20 -n 0 --junitxml=<records>/review-resolver-suite.xml tests/test_runtime_reliability_installation.py tests/test_runtime_reliability_review_context.py` 退出码 0，两个需串行核验的测试文件通过 21 例及 52 个子测试。
- `./.venv/bin/python -B -m tests.run_pytest -q -o addopts= -o tmp_path_retention_policy=failed -p no:cacheprovider --tb=short --durations=20 -n 2 --junitxml=<records>/review-suite.xml --ignore=tests/test_runtime_reliability_installation.py --ignore=tests/test_runtime_reliability_review_context.py` 退出码 0，其他文件通过 3,897 例及 8 个子测试，跳过 102 例，原有超时配置未变。
- `python -B - / menu-classifications-and-boundaries` 退出码 0，对比工具中的菜单分类和兼容入口，确认两项定义各有一处，策略的独立导入只需标准库。
- `python -B - / owner-binding-on-replacement-and-retry` 退出码 0，分别覆盖正在使用、已交接及仅剩归属文件的轮次。原路径换仓库后全部受保护。同仓库的关联调用均成功。
- `python -B - / unmounted-primary-and-bare-origins` 退出码 0，主工作树、公共目录和裸仓库共十二组。相关挂载的六次变化使旧授权失效，正常及无关挂载允许完成。
- `python -B - / current-branch-and-record-traversals` 退出码 0，三个 Git 上下文中，1、4、8 个分支或登记及混合清单的依赖查询均为 9 次，按单项查询也一致。三组新增依赖都令原授权失效。
- `python -B - / checkout-and-ref-history-retention` 退出码 0，十六组实际日志与保留引用检查。独有的工作树、管理指针、分支和两端日志得到保留。有独立持有者时可清理，未映射的跟踪日志保持不变。
- `python -B - / checkout-reader-renewal` 退出码 0，已配置合并来源时，六种新增的实际地址能让旧授权失效。两个独立来源仍可拉取。
- `python -B - / relative-inputs-and-admin-origins` 退出码 0，十二组真实拉取对照。裸仓库根和子目录、相对和绝对写法、后续合并位置及无映射情形均保护有效来源。独立来源仍可清理。
- `python -B - / pending-ownership-in-ordinary-upgrade` 退出码 0，升级中途改变清单或待写文件的索引，五次都在后续操作前报告部分失败并保留其余文件。正常更新通过。
- `python -B - / late-output-aliases` 退出码 0，首处写入前的七个位置各测符号链接、硬链接和普通文件。十四次阻止别名，另七次正常安装。
- `python -B - / refresh-staging-inputs` 退出码 0，切换语言和直接更新各六组。在暂存译文期间保存、删除、修改权限或变更清单后，新状态都得以保留。未涉及的命令继续更新。
- `python -B - / upgrades-through-parent-paths` 退出码 0，九种升级。真实父路径、绝对路径、递归、添加和退役都成功，重定向和本地修改保留原状。
- `python -B - / linked-source-identity-and-controls` 退出码 0，三个引用层面分别覆盖管理地址、Git 指针和目录。九个依赖保留，三个独立对照可清理。
- `python -B - / client-source-and-independent-receivers` 退出码 0，客户端的六种合并来源得到保护，另外三个独立来源在操作后仍可用。
- `python -B - / unmapped-symbol-and-endpoint-resolution` 退出码 0，九组远端检查对照验证省略后缀、裸仓库、子目录、同名竞争、链接以及映射是否触及符号引用。
- `python -B - / installed-destination-deletion-aliases` 退出码 0，四种助手和命令路径的暂存与非暂存删除均未被恢复，原状态保持。
- `python -B - / literal-custom-directory-selections` 退出码 0，五个含特殊字符或多级目录的自定义名称均按字面量处理。对应的两种删除均保留，无关名字不阻止安装。
- `python -B - / separate-config-and-host-writes` 退出码 0，三种集成下九个配置链接在首次和重复调用均被拦截，未生成成功清单。三个正常调用能够重复执行。
- `python -B - / named-fetch-and-endpoint-lifetime` 退出码 0，无合并设置的命名拉取在八组依赖删除后失效。独立地址仍可用。
- `python -B - / exact-source-fetches-without-merge-inputs` 退出码 0，五种仓库关系各比较五组来源。十个精确来源在删除后无法拉取，十五个对照仍能完成。
- `python -B - / receiver-consumes-client-tracking-source` 退出码 0，接收端从客户端拉取跟踪引用。七个实际来源在同一次远端删除中消失，三个独立或未受影响的对照仍可用。
- `python -B - / codex-context-between-injections` 退出码 0，在两次 Codex 说明注入之间替换路径。十二次改变了受保护的文件，六次正常对照均未受影响。
- `python -B - / pending-standard-destination-substitution` 退出码 0，首次标准写入后替换后续标准路径，十次发生覆盖，普通文件和非强制跳过各有三次对照。
- `python -B - / configured-push-endpoints-in-other-checkouts` 退出码 0，按实际推送地址做本地试运行。八个依赖地址在工作树或登记被移除后失效，另一个地址仍可用。
- `python -B - / configured-exact-push-source-dry-runs` 退出码 0，十五组本地推送试运行。九个指定来源在移除后失效，六个通配和无关对照仍可用。试运行没有写入远端。
- `python -B - / replacement-before-historical-inventory` 退出码 0，七种旧结果或副本的原提交都不在替换仓库中，但新授权仍允许删除。关联工作树对照也可使用原来的授权。
- `python -B - / identity-changed-during-lock-contention` 退出码 0，实际持有锁，等待者开始排队后替换公共目录。新建、留存、结束三个动作均沿用了旧身份。正常关联调用结果正确。
- `python -B - / repeat-origin-and-metadata-scan-counts` 退出码 0，对多轮记录的共享目录遍历与来源查询计数。来自同一工作树的八项会重查八次，单项只查一次。十二个挂载变化对照均拒绝执行。
- `python -B - / explicit-push-expressions-and-related-names` 退出码 0，对祖先、类型、日志位置和省略前缀等来源做试运行。十一种原本可用的配置在删除后失效。九个不同名称或对象对照可用。接收端没有位置日志的一组初始就不可用。
- `python -B - / implicit-selection-of-merge-suppliers` 退出码 0，十组本地拉取。未明确配置分支远端时，没有把目标标成可合并输入。显式对照可以选中。拉取同时产生新的跟踪，旧授权全部失效。
- `python -B - / mounted-secondary-output-observations` 退出码 0，模拟单文件挂载，用挂载表和直接挂载点分别报告。在两个模型中，标准文件都被改写，五类其他输出均在变更前拒绝，六个无关挂载对照均成功。
- `python -B - / ancestry-at-a-shallow-receiver` 退出码 0，七组 Git 提交图对照。五组客户端和接收端对祖先关系的判断不同，仍允许删除，四组在接收端不再有引用能追到目标提交。包括授权后变浅的情况。
- `python -B - / sender-identity-on-remote-approval` 退出码 0，八次精确授权。无跟踪映射的同路径替换仍可复用旧授权。关联调用、同仓库及其他路径与有映射的替换均有对照。
- `python -B - / unborn-merge-readers` 退出码 0，五种仓库关系下的二十组实际拉取。尚未首次提交的十种依赖均失去原合并输入。五种独立来源正常，已建分支的反向依赖也会受影响。
- `python -B - / additional-required-fetch-inputs` 退出码 0，主分支是合并目标，另一个精确拉取项也是必需输入。有目标和无目标的六组精确配置在操作后都无法拉取，六个独立或通配对照成功。
- `python -B - / ordinary-path-before-suffixed-endpoint` 退出码 0，七个地址在同名普通目录存在时仍能通过 Git 列出分支，但助手拒绝。另测有效同名、重定向和普通文件及直接地址四组对照。
- `python -B - / exact-merge-supplier-with-suffix-fallback` 退出码 0，客户端与接收端各八组。六组含无关 HEAD 的目录掩盖了可用的实际来源，删除后合并输入消失。无效普通文件未计作依赖。
- `python -B - / dependency-read-failure-cost-and-renewal` 退出码 0，1、4、8 个目标下，两类失败的调用数分别为 1、4、8 次。下一次盘点可恢复，授权后再次出现失败会阻止删除。
- `python -B - / second-owner-staged-inventory-before-change` 退出码 0，两个索引共同跟踪安装清单。八次仅在第二索引暂存清单变化的升级仍会成功，四个无关或不变对照正常。
- `python -B - / empty-explicit-key-and-neighbor-frontmatter` 退出码 0，直接调用破坏五个合法命令头，三个常规对照成功。CLI 首次运行退出码为 1，未以此判断翻译行为。
- `python -B - / cli-explicit-empty-fields-in-current-checkout` 退出码 0，在项目内明确选择当前工作树后，八个 CLI 调用均返回 0。五个只有问号标记的空键会影响相邻字段或使 YAML 无效，三个有值指示符的对照正常。
- `python -B - / nested-script-index-and-cleanup-comparison` 退出码 0，另一个索引仅暂存待写文件时，助手的更新和退役均获保护，普通脚本的四次更新和退役仍继续。两个无关暂存对照成功。
- `python -B - / paired-publication-and-language-controls` 退出码 0，首次说明写入后及标准之间各有六次链接改写。两种嵌套方向的同版本修复和不写入检查均未报告第二索引的清单变化。直接和 CLI 更新各有五个空参数提示破坏 YAML，正常命令均更新。
- `Python 3.11 -IBS / SHA-256, git ls-tree, git show` 退出码 0，独立核对实际安装的 108 个文件、八种语言、当前 v0.7.33 的 27 个命令及 2 个兼容入口和下一版 28 个命令。市场版本及依赖未变。
- `Python 3.11 -IBS / HTMLParser` 退出码 0，48 个页面的 4,596 个内部链接均可解析，其中 4,556 个指向锚点。
- `Python 3.11 -IBS / ElementTree + SHA-256` 退出码 0，两个测试分组互斥，4,020 项选择及结果与基线逐项一致。通过 3,918 项，跳过 102 项，另通过 60 个子测试。清理相关 854 项通过。

项目代码、安装及 Git 操作仅在隔离副本和临时项目中运行。命令前后比对源文件和副本状态，退出码 0 表示试验成功记录了观测。独立套件与实现基线的选择和结果逐项相同。跳过项包括 PowerShell、Windows 目录联接、文件系统及其他主机条件。挂载通过挂载表、挂载点和设备状态模型检查，未实际挂载。远端仅使用临时本地仓库。未访问实际用户项目或发布版本。

#### Coverage Gaps

None.

#### Round 8 evidence and treatment

[Event 15](implementation.md#event-15) records the caller's disposition.

The primary reviewer and the Git reviewer independently reported
F-001 to F-003. Push-only addresses and configured push sources
surfaced in the coordinator's related checks. These are F-006
and F-007. No dry run wrote to its receiving repository. The
Git review also identified F-011 to F-015 and M-002. F-014
concerns reachability on the receiver. It makes no claim that
the object was immediately erased or that the sender lost it.

The lifetime reviewer supplied F-008 to F-010 and M-001. New
selections in a replacement repository and operations queued on
an external lock are distinct from replaying an old manual grant.
The primary and distribution reviewers both identified F-004 and
F-005. Distribution also supplied F-016 and F-017. Initial CLI
translation checks did not reach the writer. A repeated run in
the selected checkout reproduced the direct-call behavior.

- <a id="r8-f-008"></a> [F-008 · P1](implementation.md#history-attribution-8) from incremental_lifetime_8.
- <a id="r8-f-009"></a> [F-009 · P1](implementation.md#history-attribution-8) from incremental_lifetime_8.
- <a id="r8-f-010"></a> [F-010 · P2](implementation.md#lock-identity-8) from incremental_lifetime_8.
- <a id="r8-m-001"></a> [M-001](implementation.md#cache-lookups-8) from incremental_lifetime_8.
- <a id="r8-f-014"></a> [F-014 · P1](implementation.md#receiver-history-8) from incremental_git_8.
- <a id="r8-f-015"></a> [F-015 · P2](implementation.md#sender-grant-8) from incremental_git_8.
- <a id="r8-f-001"></a> [F-001 · P2](implementation.md#configured-inputs-8) from incremental_primary_8 and incremental_git_8.
- <a id="r8-f-002"></a> [F-002 · P2](implementation.md#configured-inputs-8) from incremental_primary_8 and incremental_git_8.
- <a id="r8-f-006"></a> [F-006 · P2](implementation.md#configured-inputs-8) from coordinator verification.
- <a id="r8-f-007"></a> [F-007 · P2](implementation.md#configured-inputs-8) from coordinator verification.
- <a id="r8-f-003"></a> [F-003 · P2](implementation.md#reverse-consumer-8) from incremental_primary_8 and incremental_git_8.
- <a id="r8-f-011"></a> [F-011 · P2](implementation.md#unborn-inputs-8) from incremental_git_8.
- <a id="r8-f-012"></a> [F-012 · P2](implementation.md#local-selection-8) from incremental_git_8.
- <a id="r8-f-013"></a> [F-013 · P3](implementation.md#local-selection-8) from incremental_git_8.
- <a id="r8-m-002"></a> [M-002](implementation.md#failed-readers-8) from incremental_git_8.
- <a id="r8-f-004"></a> [F-004 · P2](implementation.md#later-publications-8) from incremental_primary_8 and incremental_distribution_8.
- <a id="r8-f-005"></a> [F-005 · P2](implementation.md#later-publications-8) from incremental_primary_8 and incremental_distribution_8.
- <a id="r8-f-016"></a> [F-016 · P2](implementation.md#authority-index-8) from incremental_distribution_8.
- <a id="r8-f-017"></a> [F-017 · P3](implementation.md#empty-keys-8) from incremental_distribution_8.

<a id="round-9"></a>

### Round 9 — Incremental review

The primary reviewer `incremental_primary_9` and the separate specialists `incremental_lifetime_9`, `incremental_git_9` and `incremental_distribution_9_retry` examined the same target. The original distribution session was interrupted before producing a receipt. I checked the unchanged source and mirror before assigning that partition to a fresh specialist.

Reviewed fingerprint `sha256:eb4a7bf98fcd197f8e2fe64c520afbd5749acc99924322c9ca6b1cc30d1d2b8d`.

#### Verdict

**FAIL** — 发现 10 项缺陷，其中两项可能导致对错误的仓库执行删除。其余涉及旧评审的归属、缓存边界和正在使用的 Git 引用。

#### Scope

- 默认选择器 `default`。工作区为 `/Users/xiaoming/code/codexspec-codexspec-worktrees/2026-1214-0053m7-feature-cleanup`，分支为 `2026-1214-0053m7-feature-cleanup`。HEAD 为 `4f9a590e9044af4f74779da31c6a34f6082fd37e`，基线 `origin/main` 及合并基点为 `b5bd0e80a02458be1bf73f0a00608b3cbd66d25b`。没有单提交、父提交或额外关注项。
- 完整特性由 `--feature .codexspec/specs/2026-1214-0053m7-feature-cleanup` 指定。按上一份有效结果 `sha256:ac52cb300b243ec3b43a8c772addec6f96dd0d95a5daa1c3b43ddc766d1c1a39` 进行增量评审。决策模式为 `reviewer`。指纹为 `sha256:eb4a7bf98fcd197f8e2fe64c520afbd5749acc99924322c9ca6b1cc30d1d2b8d`。记录保存在 `/Users/xiaoming/.cache/codexspec/review/797fd308835574ea54a57974956066b8573c8b3d70922981ed7081842e60bc75/results/sha256-eb4a7bf98fcd197f8e2fe64c520afbd5749acc99924322c9ca6b1cc30d1d2b8d`。
- 共 146 项，含已提交 18 项、已暂存 0 项、未暂存 104 项和未跟踪 24 项。17 个变动涉及四个分区和八项约束，重新评审 84 项并沿用 60 项未变证据。按 `codexspec-process-records-v1` 单独保留 `.codexspec/specs/2026-1214-0053m7-feature-cleanup/implementation.md` 和 `.codexspec/specs/2026-1214-0053m7-feature-cleanup/review-code.md` 的清单信息。内容交由实现方独立核验。
- 主评审负责整体验证，三位独立专项评审分别检查评审目录和证据、Git 操作以及安装与发布。130 项直接检查，14 项核对生成依据。10 项缺陷涉及 9 组同类问题检查，另有 3 项维护建议。28 项复核要求中 9 项通过，O-5-002、O-6-001、O-6-016、O-7-006、O-7-007、O-7-008、O-7-015、O-8-001、O-8-002、O-8-003、O-8-006、O-8-007、O-8-008、O-8-009、O-8-010、O-8-011、O-8-012、O-8-013、O-8-014 仍有反例。两项既有维护建议都通过验证。
- 授权和信任涉及交接凭据与人工选择。进程执行、敏感信息和注入涉及 Git 子进程与配置。文件系统、持久化、并发和生命周期涉及目录身份、锁和消费方。解析和配置涉及请求、清单和项目设置。网络边界涉及指定远端、默认分支和租约。接口兼容、构建和依赖涉及两个宿主、升级、打包和发布标签。
- INDEX、COMMON 和 CHANGE 用于确认范围和证据。LOG、BUS 检查历史关系、依赖和授权。SEC、CON、ROB 检查物理位置、并发替换、失败和重试。PER、MAI 记录重复读取的次数与维护建议。Python 和 Shell 规范用于核对字节、路径、Git 调用和发布检查。

#### Findings

- [F-001][P2] `src/codexspec/cleanup_runtime.py:2091` — 尚未首次提交的分支会失去映射得到的第一个上游。观察工作树配置了从另一仓库拉取的上游，来源名不同，目标恰好是准备移除的引用。这个工作树还没有分支引用行，检查跳过了第一项映射。删除后，原先能够解析的上游不再存在。`unborn-branch-first-mapping` 在本地分支、客户端跟踪引用、接收端分支上均重现。事先配置或批准后配置的九次操作都删除了实际目标。（RC-001）已有分支和第二项映射受到保护。独立目标的上游在清理后仍可解析。依据为 NEED-005、CON-001、CON-002 及 S7、S8、S12b。
- [F-002][P2] `src/codexspec/cleanup_runtime.py:884` — 同路径的新仓库能删除只属于原仓库的评审结果。新仓库有相同的特性提交和合并基点，却没有清单另行记录的基线提交。新盘点仍将原报告列为可删除。使用此次盘点的授权和指纹即可把它删掉。`diverged-base-provenance` 用实际解析器生成分叉历史的清单。两个选择器在四种路径与特性组合下都删除了旧报告。把基线提交替换为文件对象也未被拒绝。（RC-002）两种对象格式都接受与提交图不一致的合并基点。同仓库的关联调用及保留原提交的基线推进均可正常操作。依据为 NEED-002、NEED-004、CON-002 及 S5b。
- [F-003][P3] `src/codexspec/cleanup_runtime.py:853` — 首次提交的有效评审结果无法清理。评审对象没有父提交，两个解析器都会把空树记作比较基准。历史检查要求比较基准必须是提交，导致这类已结束的评审一直无法进入授权清理。`root-parent-historical-comparison` 对真实首次提交运行 Bash 解析器。无论是否保留清单，空树都会遭到拒绝。（RC-003）普通父提交和合并提交的两个可选父提交均能通过。随意指定的树或缺失对象会被拦住。依据为 NEED-004 及 S5b。
- [F-004][P2] `src/codexspec/cleanup_runtime.py:852–853` — 存在的提交也可能是错误的父提交。把比较基准写成评审对象本身、首次提交的后继，或在合并记录里写错父提交序号。检查只确认对象存在，允许为相互矛盾的归属证据签发删除授权。`root-parent-historical-comparison` 在带清单和不带清单的样本中，提交自己和首次提交的后继这两种无效父项均可获准删除。清单中的错误序号也未被拒绝。（RC-003）两种对象格式下均可删除父提交关系不成立的报告。无清单时，实际合并父提交仍可使用。依据为 CON-002、NEED-004 及 S5b。
- [F-005][P2] `src/codexspec/cleanup_runtime.py:818` — 借用的 Git 对象会让旧副本和结果看起来属于新仓库。同路径的替代仓库可以从共享对象库读取旧提交，或在本地有孤立的旧对象，却没有相关的引用历史。仅按对象类型判断归属会把其他项目的旧结果和副本列为可清理，重新授权后即被删除。`file-backed-history-and-stale-copies` 对结果、常规副本、打包引用、分离提交和中断重试分别检查。借用与孤立对象的十个样本均可查询旧提交，本地引用和日志没有该提交，授权后仍被移除。（RC-005）对象不可读的五例均保留，五个关联工作树对照正常。依据为 NEED-002、CON-002 及 S5、S13a。
- [F-006][P2] `src/codexspec/cleanup_runtime.py:613` — 缓存位置可能落入其他仓库的 Git 数据目录。把缓存基目录设在另一个裸仓库、分离的 Git 目录或工作树管理目录内，路径上没有普通检出的标记。自动预留会写入其他仓库的存储。评审期间缓存路径变成此类目录后，原交接与手动清理也能继续删除。`foreign-repository-and-relocated-store` 比较操作前后的完整目录。五类受保护位置都创建了评审文件，后变更的两次移除也成功。`foreign-store-during-lock-contention` 另在等待锁期间改变缓存上级目录，预留、保留和完成三步分别修改了外部 Git 目录。（RC-006）只读盘点未写入。普通检出被拒绝，只有同名文本的独立位置可以使用。依据为 CON-002、NFR-001 及 S14a。
- [F-007][P1] `src/codexspec/cleanup_runtime.py:2373` — 实际指向本仓库的远端地址可能通过检查。另一个父路径经绑定挂载指向发送端，仓库目录自身并非挂载点。只比较路径文本会把同一份引用当成另一仓库的分支，远端删除授权可能被用来删除本地分支。`sender-storage-identity-through-local-transport` 在临时仓库中模拟父挂载及相同设备和目录身份。普通检出、裸目录和省略后缀三种路径都开始了传输并取得删除授权。（RC-007）同路径、大小写别名和直接挂载被拒绝，独立目标可用。此项用受控身份模拟，未实际挂载或执行自删除。依据为 CON-001、CON-002、DEC-002 及 S14。
- [F-008][P1] `src/codexspec/cleanup_runtime.py:1853` — 对端核验和实际删除可能指向两个不同的裸仓库。裸仓库内恰好有一个无效的 `.git` 子目录，相邻的同名带后缀仓库也有相同的分支尖端。Git 仍访问原裸仓库，工具却核验了旁边的仓库。即使实际接收方有引用依赖、属于浅克隆或在授权后才出现，也可能失去分支。`bare-receiver-with-inner-marker` 用唯一引用确认实际地址。六组带有私有符号引用的原仓库都失去分支，对照仓库仍在。`local-provider-change-since-approval` 还复现了六次凭原授权误删后来出现的目标。`reader-identity-across-sender-and-receiver` 还在五种读取方向上验证了 15 次失效的首项、后续项或精确拉取。（RC-008）普通裸仓库在授权后出现时会要求复查。没有仓库的普通目录仍能使用有效的后缀地址。依据为 CON-001、CON-002、DEC-002 及 S12b。
- [F-009][P2] `src/codexspec/cleanup_runtime.py:1732` — 配置的推送源可能依赖之前检出的分支。存活的工作树以 `@{-1}` 或更早的位置指定推送来源，之前检出过待清理的分支。解析时丢弃了整个来源。清理后，该推送原来能解析的分支名已不存在。`linked-and-bare-previous-checkout-push` 中，本地和接收方各五次试推由成功变为失败，包括旧授权和带修订后缀的来源。`checkout-context-and-source-suffix` 交叉核对了 45 个表达式和检出方式组合。（RC-009）独立分支、分离提交和普通日志位置对照仍可试推。两个短横线输入原本就不能推送，未计入。依据为 CON-002 及 S7、S8。
- [F-010][P2] `src/codexspec/cleanup_runtime.py:1738` — Git 从旧式远端文件读取的依赖未被识别。有效的命名拉取或推送由 Git 管理目录中的 `remotes` 或 `branches` 文件提供，普通配置中没有同名网址。工具可以删除仍在使用的地址、精确拉取源或推送源，导致原有命令失效。`named-remote-files-and-exact-sources` 在 Git 2.39.5 上记录了十次操作前可用、操作后失败的拉取或试推。`shared-and-individual-reader-files` 在关联工作树及地址重写中也复现了这一问题。`effective-files-and-configuration-precedence` 验证了普通地址、仅推送地址以及两个文件同时存在时的差别。（RC-010）独立仓库或同名常规地址优先时仍可拉取。两个空文件和不可用的名称在操作前已经失败。依据为 NEED-005、CON-002 及 S7、S8。

##### Maintenance Suggestions

- [M-001] src/codexspec/cleanup_runtime.py:513 — 一次身份核验中按父目录复用同一份条目清单。每核实一个证据文件就重新列出并读取同层所有条目的属性。在每次独立核验内按实际父目录建立身份索引，用于查找同一层的其他证据。减少结果文件和旧副本的重复目录读取。保留逐项的身份、重定向、硬链接、重复身份、挂载和恢复顺序检查。下一次核验、重新盘点及执行时必须重新读取。 涉及 `src/codexspec/cleanup_runtime.py`、`tests/test_cleanup_runtime.py`。依据为 `proof-sibling-identity-enumeration` 给完整结果增加 64 个普通文件后，三次证据核验共扫描同层目录九次，查看 621 个条目。旧副本的松散引用和打包引用各触发八次和九次扫描，十五种组合下，单项复查与全局盘点一致，晚到的证据变化均被拒绝。
- [M-002] src/codexspec/cleanup_runtime.py:1901 — 在一次盘点中复用被检查仓库的管理目录身份。每匹配一个来源都重新遍历同一批工作树管理目录。按被检查的仓库惰性复用已核实的管理目录身份，并保留失败结果和有效的短路判断。减少多个候选依赖相同本地提供者时重复读取工作树登记的开销。保留本地与独立提供者、关联工作树、异常输入和审批后的重新核验。不要在两次盘点之间共用检查结果。 涉及 `src/codexspec/cleanup_runtime.py`、`tests/test_cleanup_git.py`、`.codexspec/scripts/cleanup-helper.py`、`.claude/commands/codexspec/cleanup-helper.py`。依据为 `repeated-matching-of-local-sources` 中，1、4、8 个目标分别引发 1、4、8 次同一目录遍历和 2、8、16 次身份读取。相同配置的重新盘点得到相同结果，没有名称匹配时未遍历。独立提供者换成关联工作树后，执行均被拒绝。
- [M-003] src/codexspec/installations/upgrade.py:401 — 同一轮写入检查中按实际所属仓库合并查询。安装记录和多个脚本属于同一嵌套仓库时，每个文件都重新查询该仓库的顶层目录、索引、提交树和模式。先分清各文件由哪些仓库跟踪，再按仓库合并当前批次，复用现有的文件核验。减少重复启动 Git 的次数。逐个比对文件内容和模式，保留外层未跟踪文件的处理、缺失检查、单文件调用和每次发布前的重新检查。 涉及 `src/codexspec/installations/upgrade.py`、`tests/test_cleanup_workflow.py`。依据为 `measured-owner-queries-and-index-confirmation` 分别用 1、2、6 个文件验证。每轮对同一仓库的四类查询各执行 1、2、6 次，另一嵌套仓库的两个文件也各自触发整组检查，12 组重复观测一致，确认索引中有改动后均被拒绝。

#### Requirements Coverage

complete — 对照全部确认需求、三项决策、排除项以及 S1–S16。核对历史提交和比较关系、缓存以外的 Git 目录、上游映射、旧式远端文件、实际接收方和审批后新增的依赖。既有安装保护、旧调用方例外及分发检查符合本轮要求。旧结果归属、新的缓存位置和 Git 依赖仍有风险。

#### Verification Summary

- `bash .codexspec/scripts/review-context.sh --feature /Users/xiaoming/code/codexspec-codexspec-worktrees/2026-1214-0053m7-feature-cleanup/.codexspec/specs/2026-1214-0053m7-feature-cleanup` 在选定工作区以只读方式执行，退出码 0。解析器清单与 Git 分段、版本及保留文件摘要一致。
- `git diff --check b5bd0e80a02458be1bf73f0a00608b3cbd66d25b` 退出码 0，与合并基点相比，Git 空白检查通过。
- `./.venv/bin/python -B internal/command_template_fragments.py --check-distribution` 退出码 0，命令源、分发模板及安装副本符合分发检查。
- `./.venv/bin/python -B -m internal.maintainer_doc_skills --check` 退出码 0，维护命令的派生文件无需修改。
- `./.venv/bin/ruff check --no-cache <29 个选中 Python 文件>` 退出码 0，所选 Python 文件通过 Ruff 检查。
- `./.venv/bin/ruff format --no-cache --check <29 个选中 Python 文件>` 退出码 0，29 个 Python 文件格式正确。
- `./.venv/bin/python -B -m mkdocs build --strict --site-dir <work>/site` 退出码 0，八语言站点严格构建成功。
- `./.venv/bin/python -B -m tests.run_pytest -q -o addopts= -o tmp_path_retention_policy=failed -p no:cacheprovider --tb=short --durations=20 tests/test_package_contents.py::test_built_archives_contain_resolvers_and_all_current_command_templates tests/test_distill_review_packaging.py::test_built_archives_contain_complete_distill_review_runtime` 退出码 0，两个归档内容测试通过。
- `./.venv/bin/python -B -m tests.run_pytest -q -o addopts= -o tmp_path_retention_policy=failed -p no:cacheprovider --tb=short --durations=20 -n 0 --junitxml=<records>/review-resolver-suite.xml tests/test_runtime_reliability_installation.py tests/test_runtime_reliability_review_context.py` 退出码 0，安装及解析器组 21 项和 52 个子测试通过。
- `./.venv/bin/python -B -m tests.run_pytest -q -o addopts= -o tmp_path_retention_policy=failed -p no:cacheprovider --tb=short --durations=20 -n 2 --junitxml=<records>/review-suite.xml --ignore=tests/test_runtime_reliability_installation.py --ignore=tests/test_runtime_reliability_review_context.py` 退出码 0，其余 4,341 项和 8 个子测试通过，102 项跳过。
- `python -B - / owner-binding-on-replacement-and-retry` 退出码 0，原仓库的三种关联调用可以继续，更换仓库后活动或待恢复的原目录均保留。
- `python -B - / replacement-before-historical-inventory` 退出码 0，七种原仓库调用可清理。缺少原历史时，重新盘点仍保留七种结果与旧副本。
- `python -B - / identity-changed-during-lock-contention` 退出码 0，进入锁后发现身份变更，建立、保留和释放三个动作都停止。关联调用正常。
- `python -B - / repeat-origin-and-metadata-scan-counts` 退出码 0，1、4、8 个候选各只扫描一次公共目录。八个同源对象查询一次来源，混合两个来源查询两次。
- `python -B - / current-branch-and-record-traversals` 退出码 0，分支、记录和混合盘点使用相同的九次 Git 依赖查询。单项与批量结果相同，后增引用使旧授权失效。
- `python -B - / dependency-read-failure-cost-and-renewal` 退出码 0，读取失败的观察者和后续合并源各只发起一次失败查询，下一次盘点在恢复后正常。
- `python -B - / checkout-reader-renewal` 退出码 0，工作树及残余登记的六种引用阻止移除，两个独立地址不受影响。
- `python -B - / relative-inputs-and-admin-origins` 退出码 0，裸仓库与相对路径的十个依赖受保护。两个独立提供者在操作后仍可用。
- `python -B - / linked-source-identity-and-controls` 退出码 0，三种引用位置中的九个关联来源受保护，三个独立来源仍可拉取。
- `python -B - / client-source-and-independent-receivers` 退出码 0，六种实际使用客户端跟踪引用的配置阻止删除。三个不同来源对照正常。
- `python -B - / unmapped-symbol-and-endpoint-resolution` 退出码 0，可解析省略后缀的地址。没有对应映射时，独立符号跟踪引用仍在。有映射时拒绝删除。
- `python -B - / named-fetch-and-endpoint-lifetime` 退出码 0，未配置合并来源也能保住八种实际拉取端点，且后续拉取成功。
- `python -B - / exact-source-fetches-without-merge-inputs` 退出码 0，五类读写关系中的十个精确来源受保护，十五个独立或通配对照操作后仍可拉取。
- `python -B - / additional-required-fetch-inputs` 退出码 0，即使合并目标不同，额外的精确拉取来源和不指定目标的来源也不会丢失。
- `python -B - / receiver-consumes-client-tracking-source` 退出码 0，接收端依赖客户端跟踪引用的七种配置都阻止删除。三种对照的拉取仍成功。
- `python -B - / configured-push-endpoints-in-other-checkouts` 退出码 0，八种推送地址依赖使旧授权失效，独立地址正常。所有推送试运行保持可用。
- `python -B - / configured-exact-push-source-dry-runs` 退出码 0，明确指定的推送源在三个位置均受保护。通配与无关配置可以继续。
- `python -B - / explicit-push-expressions-and-related-names` 退出码 0，祖先、类型、完整引用与可用的日志选择表达式仍能试推。接收端一项日志选择在操作前已不可用。
- `python -B - / ancestry-at-a-shallow-receiver` 退出码 0，五种接收端历史不足或发生变化的情况都保留分支。完整历史和相同提交正常。
- `python -B - / sender-identity-on-remote-approval` 退出码 0，有无跟踪映射都拒绝替换仓库后的授权。原仓库和关联工作树正常。
- `python -B - / unborn-merge-readers` 退出码 0，尚未首次提交的分支仍保住了直接使用的十五个来源。五个独立配置正常。第一项异名映射另行验证。
- `python -B - / ordinary-path-before-suffixed-endpoint` 退出码 0，普通同名目录不妨碍有效的后缀地址。实际仓库优先，重定向受阻。
- `python -B - / exact-merge-supplier-with-suffix-fallback` 退出码 0，含 HEAD 文本的目录不再遮住客户端或接收端的实际来源，独立仓库仍可用。
- `python -B - / installed-destination-deletion-aliases` 退出码 0，四处安装目标各自的已暂存和未暂存删除都保留。
- `python -B - / pending-ownership-in-ordinary-upgrade` 退出码 0，五种后续写入或移除遇到暂存变化后中止并报告部分更新。正常对照完整应用。
- `python -B - / late-output-aliases` 退出码 0，七类后续写入遇到两种链接时均保留清理工具，普通安装成功。
- `python -B - / refresh-staging-inputs` 退出码 0，配置命令和直接更新均保留临时保存、删除、权限和清单变化，同时刷新未受影响的命令。
- `python -B - / codex-context-between-injections` 退出码 0，十八种项目说明写入中，十二次链接替换被拦截。六个普通对照成功，工具内容与权限未变。
- `python -B - / pending-standard-destination-substitution` 退出码 0，评审标准逐个复制时拒绝发生变化的目标。三个宿主组合下的独立写入均成功。
- `python -B - / mounted-secondary-output-observations` 退出码 0，模拟挂载表和挂载点后，相关写入停止。无关位置不阻塞安装。
- `python -B - / second-owner-staged-inventory-before-change` 退出码 0，内外两层仓库的清单变化都会阻止更新，其他暂存内容不受影响。
- `python -B - / nested-script-index-and-cleanup-comparison` 退出码 0，两层索引中对清理脚本、普通脚本或待移除文件的修改均保留，独立暂存对照正常升级。
- `python -B - / cli-explicit-empty-fields-in-current-checkout` 退出码 0，当前工作区的语言命令保持八个 YAML 样本的键、相邻字段和正文。
- `python -B - / paired-publication-and-language-controls` 退出码 0，再次检查双端普通复制、两层索引、无写入升级及翻译。合法输出和相邻内容保持完整。
- `python -B - / direct-address-and-push-revision-readers` 退出码 0，默认远端、无显式地址的远端和工作树推送来源受保护。没有访问网络，其他有效独立目标正常。
- `python -B - / resolver-and-ownership-evidence` 退出码 0，相同提交下的主工作树和关联工作树可用。六种来源、特性或解析器记录冲突均被保留。
- `python -B - / menu-classifications-and-boundaries` 退出码 0，四个内部命令不能进入插件菜单。两个兼容入口独立保留，策略模块只依赖标准库。
- `python -B - / unmounted-primary-and-bare-origins` 退出码 0，在主目录、公共目录和裸仓库模拟挂载时，原授权失效，普通和无关挂载对照正常。
- `python -B - / checkout-and-ref-history-retention` 退出码 0，只保存在工作树或引用元数据内的提交受保护。其他引用保留这些提交时可以继续。
- `python -B - / upgrades-through-parent-paths` 退出码 0，父路径及绝对路径可执行安装、更新和退役。重定向和未提交的修改阻止覆盖。
- `python -B - / literal-custom-directory-selections` 退出码 0，五种自定义目录名按字面处理。暂存变化保持原样，独立安装成功。
- `python -B - / separate-config-and-host-writes` 退出码 0，指向清理文件的配置链接不能写入，三个普通安装组合均可再次初始化。
- `python -B - / implicit-selection-of-merge-suppliers` 退出码 0，只有明确选择来源的观察者实际选中该合并输入。十个组合中没有丢失已有来源。
- `python -B - / empty-explicit-key-and-neighbor-frontmatter` 退出码 0，直接翻译保留八个样本的相邻限制和原始正文，无值标记的空键保持有效。
- `python -B - / unborn-branch-first-mapping` 退出码 0，本地分支、跟踪引用和接收端分支的第一项上游映射均可在清理后失效。
- `python -B - / diverged-base-provenance` 退出码 0，缺少原基线提交时，两个选择器仍可向新的仓库提供删除旧报告的授权。
- `python -B - / root-parent-historical-comparison` 退出码 0，合法的首次提交比较被拒绝。错误的父提交及不一致的父序号却可能得到删除许可。
- `python -B - / renewal-for-observers-of-uncertain-source` 退出码 0，同一供应目录被重定向时，1、4、8 个候选都只查询一次。恢复后重新可用，执行时再次变化则停止。
- `python -B - / file-backed-history-and-stale-copies` 退出码 0，旧提交仅存在于借用或孤立的对象中，五种历史记录各在两种情况下都能获得新删除授权。
- `python -B - / independent-git-directories-and-cache-root` 退出码 1，最后一项试验把结果放在默认的临时目录，改变缓存位置后未能找到该样本。已修正试验位置并重新执行全组。
- `python -B - / foreign-repository-and-relocated-store` 退出码 0，五种独立 Git 存储位置发生写入。批准后外层变成裸仓库，自动和手动移除也都成功。
- `python -B - / proof-sibling-identity-enumeration` 退出码 0，完整结果的三次独立身份核对共枚举同层条目九次。增加 64 个普通文件后，访问条目累计 621 次。
- `python -B - / shared-observations-in-mixed-inventory` 退出码 0，八个结果与八份旧副本混合时，公共目录和相同对象各只查一次，两个来源各自查一次。单项及执行均重新获取。
- `python -B - / commit-comparisons-and-object-formats` 退出码 0，SHA-1 和 SHA-256 都拒绝了首次提交，却接受矛盾的合并基点和无关的父提交。
- `python -B - / previous-checkout-configured-push` 退出码 1，首组试验完成了发送端对照。接收端的关联检出继承了裸仓库设置，无法切换分支。修正临时仓库设置后重跑。
- `python -B - / linked-and-bare-previous-checkout-push` 退出码 0，显式启用接收端的关联检出后，本地与接收端共有十个依赖先前分支名的推送在清理后失败。目标没有收到任何试推的引用。
- `python -B - / bare-receiver-with-inner-marker` 退出码 0，实际公告来自原裸仓库，工具检查的却是带后缀的仓库。六个私有引用用户失去实际目标。
- `python -B - / sender-storage-identity-through-local-transport` 退出码 0，父路径挂载模型中，设备号和目录身份与本地一致的三个目标仍能获得授权。独立和直接同路径对照行为正确。
- `python -B - / named-remote-files-and-exact-sources` 退出码 0，Git 2.39.5 可读取两种文件形式，十个此前成功的试推或拉取在清理后失败。
- `python -B - / repeated-matching-of-local-sources` 退出码 0，八次本地来源匹配遍历工作树管理目录八次，读取十六个目录身份。无匹配时不会遍历。
- `python -B - / local-provider-change-since-approval` 退出码 0，授权后出现相同尖端的新实际接收方，六次操作沿用先前授权移除了新目标的分支。
- `python -B - / shared-and-individual-reader-files` 退出码 0，两种文件形式在主目录、关联检出及地址重写下均有有效依赖。同名常规地址或独立来源对照没有受损。
- `python -B - / history-roots-and-alternate-visibility` 退出码 0，独立核对十种历史来源。借用或仅可读的孤立提交不在本地历史中，结果却获准删除。引用、标签、关联检出及其日志均可证明相关提交。浅历史边界仍有真实父提交。
- `python -B - / effective-files-and-configuration-precedence` 退出码 0，28 组本地样本中，普通地址能覆盖同名旧文件，单独的推送地址仍会留下旧文件的拉取依赖，两个文件同名时 Git 优先读取 remotes。
- `python -B - / checkout-context-and-source-suffix` 退出码 0，五种检出方式各检查九条表达式。关联工作树的管理目录可以解析先前检出的分支，附加修订后缀时需另查分支前缀。分离的提交只解析为对象。
- `python -B - / literal-provider-and-live-readers` 退出码 0，十组接收方与客户端读者中，同一路径经相同判断有时互相掩盖错误。普通目录、独立仓库和双层有效仓库的实际来源已单独确认。
- `python -B - / readers-of-an-admin-with-an-inner-marker` 退出码 0，直接从具有无效内层标记的 Git 目录读取时，本地和跟踪引用各有三组拉取从成功变为失败。正常目录、普通检出和独立来源保持可用。
- `python -B - / reader-identity-across-sender-and-receiver` 退出码 0，在本地分支、跟踪、接收、客户端读取接收端以及反向读取五种位置复现。首项、后续项和精确拉取共 15 次从成功变为失败，五个独立来源仍正常。
- `python -B - / foreign-store-during-lock-contention` 退出码 0，排队期间在上级目录初始化另一裸仓库，预留、保留和交接均仍成功。三个关联检出对照行为正常。
- `python -B - / per-owner-queries-in-a-publication-check` 退出码 1，首次用普通添加命令模拟外层暂存，在外层未跟踪嵌套仓库的情形中未建立索引项。该夹具断言失败，随后独立确认索引并重跑。
- `python -B - / measured-owner-queries-and-index-confirmation` 退出码 0，12 组复测在制造暂存变更后逐一确认索引。单个嵌套仓库的 1、2、6 个文件每轮分别查询 1、2、6 次顶层目录、索引、提交树和模式。第二所有者及未跟踪的外层目录对照有效。
- `Python 3.11 -IBS / SHA-256, git ls-tree, git show` 退出码 0，108 个安装文件与八语言目录一致。核对 v0.7.33 的 27 个命令、2 个兼容入口和新版 28 个命令。市场版本和依赖未变。
- `Python 3.11 -IBS / HTMLParser` 退出码 0，48 个页面的 4,596 个链接均能解析，其中 4,556 个含锚点。
- `Python 3.11 -IBS / ElementTree + SHA-256` 退出码 0，隔离运行的 4,464 项与项目基线逐项匹配，包括 1,298 个清理用例和全部跳过项。另有 60 个子测试通过。

上述变更试验全部在临时仓库内进行。每个命令前后比对源和隔离副本，试验退出码表示观察是否完成。首次针对外部 Git 目录的试验未找到最后一项临时数据，修正测试目录后整组重跑。接收端分支切换试验也在明确指定临时关联检出的属性后完整重跑。套件与基线的选择和结果逐项吻合。跳过项含 PowerShell、Windows 目录联接、文件系统差异及其他主机条件。挂载使用受控模拟。没有操作用户的项目或网络远端，也没有发布版本。 安装检查的首次试验中，外层仓库没有出现预期的暂存项。核对真实索引后已全量复测。安装评审首次调用中断且没有留下报告，重新核对输入后由独立评审完成。

#### Coverage Gaps

None.

#### Round 9 evidence and treatment

[Event 17](implementation.md#event-17) records the caller's disposition.

The primary, lifetime and Git reviewers independently identified
the first upstream mapping, missing base and root cases in
overlapping pairs. F-001 covers the first destination of a
configured fetch. F-002 through F-005 concern attribution of
previous reviews. In particular, a commit can be readable without
belonging to any local history. The successful alternate and
unreferenced object reproductions qualify the initial assessment
of O-8-009. F-006 covers storage within another Git directory.

F-007 used controlled directory identities for a mounted ancestor.
No self-deletion was attempted. F-008 used two actual repositories
with identical branch tips. I confirmed F-009 and F-010 by testing
fetches or dry-run pushes before and after removal in disposable
repositories. I excluded commands that failed in the initial state.
M-001 and M-002 concern distinct repeated directory traversals
within a single check.

The distribution specialist verified all seven applicable incoming
items and identified M-003. I confirmed the repeated Git queries
against two nested owners and an enclosing repository. A first
attempt to stage a previously untracked inner file in the outer
repository left the outer index empty. I repeated all cases after
independently checking that the requested staged entry existed.

- <a id="r9-f-001"></a> [F-001 · P2](implementation.md#mapped-upstreams-9) from incremental_primary_9 and incremental_git_9.
- <a id="r9-f-002"></a> [F-002 · P2](implementation.md#history-edges-9) from incremental_primary_9 and incremental_lifetime_9.
- <a id="r9-f-003"></a> [F-003 · P3](implementation.md#history-edges-9) from incremental_primary_9 and incremental_lifetime_9.
- <a id="r9-f-004"></a> [F-004 · P2](implementation.md#history-edges-9) from incremental_lifetime_9 and coordinator (PF-03 variant).
- <a id="r9-f-005"></a> [F-005 · P2](implementation.md#history-membership-9) from incremental_lifetime_9.
- <a id="r9-f-006"></a> [F-006 · P2](implementation.md#foreign-store-9) from incremental_lifetime_9.
- <a id="r9-m-001"></a> [M-001](implementation.md#proof-enumeration-9) from incremental_lifetime_9.
- <a id="r9-f-007"></a> [F-007 · P1](implementation.md#endpoint-identity-9) from incremental_git_9.
- <a id="r9-f-008"></a> [F-008 · P1](implementation.md#endpoint-identity-9) from incremental_git_9.
- <a id="r9-f-009"></a> [F-009 · P2](implementation.md#context-push-9) from incremental_git_9.
- <a id="r9-f-010"></a> [F-010 · P2](implementation.md#remote-records-9) from incremental_git_9.
- <a id="r9-m-002"></a> [M-002](implementation.md#provider-lookups-9) from incremental_git_9.
- <a id="r9-m-003"></a> [M-003](implementation.md#additional-owners-9) from incremental_distribution_9_retry.

<a id="round-10"></a>

### Round 10 — Incremental review

The primary reviewer `incremental_primary_10` and the separate specialists `incremental_lifetime_10_retry`, `incremental_git_10` and `incremental_distribution_10` examined the same target. The initial lifetime session stopped before a receipt. I verified that the source and isolated copies were unchanged before a fresh assessment.

Reviewed fingerprint `sha256:e059378c2bc4742890a811665293702e73ca6af2bb1fc81f6900432f80ed0cfe`.

#### Verdict

**FAIL** — 确认八项缺陷。旧式远端映射可能删除未披露的本地跟踪历史。其他问题涉及推送依赖、评审归属、共享目录和现有项目命令列表。

#### Scope

- 默认选择器 `default`。工作区为 `/Users/xiaoming/code/codexspec-codexspec-worktrees/2026-1214-0053m7-feature-cleanup`，分支为 `2026-1214-0053m7-feature-cleanup`。HEAD 为 `45f7cf57ae73265ecb9d702b3ef23f9efb6512af`，基线 `origin/main` 及合并基点为 `b5bd0e80a02458be1bf73f0a00608b3cbd66d25b`。没有单提交、父提交或额外关注项。
- 完整特性由 `--feature .codexspec/specs/2026-1214-0053m7-feature-cleanup` 指定。按上一份有效结果 `sha256:eb4a7bf98fcd197f8e2fe64c520afbd5749acc99924322c9ca6b1cc30d1d2b8d` 进行增量评审。决策模式为 `reviewer`。指纹为 `sha256:e059378c2bc4742890a811665293702e73ca6af2bb1fc81f6900432f80ed0cfe`。记录保存在 `/Users/xiaoming/.cache/codexspec/review/797fd308835574ea54a57974956066b8573c8b3d70922981ed7081842e60bc75/results/sha256-e059378c2bc4742890a811665293702e73ca6af2bb1fc81f6900432f80ed0cfe`。
- 共 146 项，含已提交 18 项、已暂存 0 项、未暂存 104 项和未跟踪 24 项。10 个变动影响四个分区和八项约束。重新检查 84 项，沿用 60 项未变证据。按 `codexspec-process-records-v1` 单独保留 `.codexspec/specs/2026-1214-0053m7-feature-cleanup/implementation.md` 和 `.codexspec/specs/2026-1214-0053m7-feature-cleanup/review-code.md` 的清单信息。内容交由实现方独立核验。
- 主评审覆盖全部接口，三位独立专项评审检查评审目录与归属、Git 操作、安装与分发。最初的目录评审没有形成回执，核实源和副本未变后由新的独立评审完成。130 项直接检查，14 项核对生成依据。8 个不同原因中有 1 项 P1、5 项 P2、2 项 P3，另有 3 项维护建议。29 项复核中 15 项通过，O-5-002、O-7-007、O-7-008、O-8-002、O-8-003、O-8-007、O-8-008、O-8-010、O-8-011、O-9-001、O-9-004、O-9-006、O-9-009、O-9-010 仍有反例。三项既有维护改进均经独立计量确认。
- 授权和信任涉及交接凭据与人工选择。进程执行、敏感信息和注入涉及 Git 子进程与配置。文件系统、持久化、并发和生命周期涉及目录身份、锁和消费方。解析和配置涉及请求、清单和项目设置。网络边界涉及指定远端、默认分支和租约。接口兼容、构建和依赖涉及两个宿主、升级、打包和发布标签。
- INDEX、COMMON 和 CHANGE 用于核对范围、差异与证据。LOG、BUS 检查历史、有效引用与许可。SEC、CON、ROB 检查独立仓库、目录替换和异常。PER、MAI 实测三类重复查询。Python 和 Shell 规范用于核对两种解析器、命令行、文件读取与分发条件。

#### Findings

- [F-001][P2] `src/codexspec/cleanup_runtime.py:985–989` — 明确指定的父提交与记录冲突时仍可删除结果。评审记录对比的是合并提交与第一个父提交，解析器却同时记录了用户选择第二个父提交。两个目标字段彼此相符，工具未核对明确选择。重新查看后仍能授权删除这份归属存疑的结果。`merge-parent-arguments-and-historical-results` 实际生成合并记录。改写参数后旧授权失效，重新取得授权却能删除冲突项。`typed-parent-values-and-legacy-arguments` 还确认了布尔、字符串、数组和浮点序号。（RC-001）合法的第一、第二父提交、默认首项、未指定父项的根提交以及缺失旧字段的结果仍可处理。已记录的完整提交输入与目标冲突也会漏报。依据为 NEED-004、CON-002 和 S5b。
- [F-002][P2] `src/codexspec/cleanup_runtime.py:993–997` — 未能确定特性的记录可能进入指定特性的删除清单。结果声明属于特性 F，同一目录内的解析记录却明确写着未解析到特性，路径为空。检查只比对非空路径，导致这份记录被列入 F 的清单，并能通过新的授权删除。`explicit-feature-resolution-against-scope` 对同一提交生成有特性及无特性的记录，混用后指定清单仍有一项。与状态或来源矛盾的非空路径也被接受。（RC-002）无归属且相互一致的记录只出现在整仓清单。路径和所选特性一致的记录可处理。旧记录省略可选信息是独立对照。依据为 CON-002、NEED-004、S4a 和 S5b。
- [F-003][P2] `src/codexspec/cleanup_runtime.py:1851–1854` — 推送表达式可能在远端清理后失去实际读取的跟踪引用。其他工作树使用 `reader@{push}` 将推送目的地对应的本地跟踪引用作为导出的输入，分支没有配置上游。检查只保留表达式前的分支名。获准删除远端分支时连带删除了当前导出操作依赖的跟踪引用。`symbolic-push-reader-expressions` 用 Git 确认符号目标，在本地空仓库试推。12 个原本可用的表达式在操作后全部失效。独立目标仍可用，导出仓库没有写入。`push-default-current-and-named-export-control` 又复现了五个原本可用的默认推送写法。（RC-003）影响主工作树和关联工作树，也影响无名称、带修订后缀、前次检出和旧式配置文件的写法。普通上游和单独的前次检出已有检查。依据为 CON-002 和 S12b。
- [F-004][P2] `src/codexspec/cleanup_runtime.py:626–638` — 评审轮次的共享目录自身可以是另一个仓库。缓存根目录安全，但其下的 `rounds` 是另一仓库的工作区、裸仓库或独立 Git 管理目录。分配、保留、结束或人工解除保留时仍能写入或删除该目录内的内容。`shared-round-directory-metadata-and-handoff` 复现三类外部目录和五种操作。`foreign-rounds-while-waiting-on-lock` 在等待锁时引入仓库，分配、保留及结束仍生效。（RC-004）普通独立缓存、关联调用方及轮次工作区内的验证仓库是对照。需要区分管理目录与本轮拥有的工作内容。依据为 CON-002 和 S14a。
- [F-005][P2] `src/codexspec/cleanup_runtime.py:640–656` — 挂载的上级目录可以把缓存指向其他仓库。Linux 挂载点位于缓存基目录之上，仅露出另一个仓库内的子目录，外层的 Git 标记在当前路径上不可见。物理来源只和调用仓库的已知目录比较。通过本机其他路径仍能确认来源归属时，工具依然在该存储内建立或释放轮次。`cache-root-above-a-linux-bind-fixture` 使用模拟挂载表，当前仓库被拦截，另一个仓库的对象目录、工作区、关联及独立管理目录仍允许创建。保留区出现相同变化时仍可移除。（RC-005）真实目录用作来源，挂载关系仅由测试数据模拟。普通外部目录和同名文本文件是独立对照。依据为 CON-002 和 S14a。
- [F-006][P1] `src/codexspec/cleanup_runtime.py:2671` — 旧式拉取映射会连带移除未披露的本地引用与日志。远端地址来自 Git 的命名文件。该文件包含有效的 `Pull:` 通配映射，普通配置没有对应的拉取规则。工具把端点识别为没有跟踪映射。删除指定远端分支时，Git 也会清除本地映射目标，其上可能存在独立提交。`effective-pull-mapping-on-requested-remote-deletion` 复现七次未披露的本地移除，其中五个引用指向独立历史。晚到的映射未使授权失效。`cross-checkout-consumers-of-file-mapping` 中十二个可用的拉取随后失败。（RC-006）首个映射上游也失去目标。真正没有映射和已覆盖文件地址的对照均保留本地引用。普通配置中的非标准映射和未合入的跟踪历史会被拒绝。依据为 CON-001、CON-002、S8 和 S12b。
- [F-007][P3] `src/codexspec/commands/installer.py:246` — 已有的同名目录或无效描述会中断命令列表。旧项目在 `.claude/commands/codexspec/cleanup.md` 已有目录、管道或无法解码的文件，新版现在也会读取这一路径。运行 `list-commands` 时，尚未安装或升级就会抛出异常或停在读取管道的操作上。`list-commands-with-existing-unmanaged-destinations` 用实际 CLI 复现了两种异常和管道超时。链接和链接祖先还能引入目录之外的说明。（RC-007）无说明、空文件、有效译文均能列出 28 项，另一条命令的同类目录也会引发失败。依据为 NEED-001 和现有安装的兼容性约定。
- [F-008][P3] `src/codexspec/__init__.py:1106` — 译文中的方括号可能让列表只显示一部分。本地 `cleanup.md` 的说明含有普通文本 `Example [/bold] in prose`。列表把说明当作终端排版指令。前面的命令已打印，读到这行就退出。`list-commands-with-existing-unmanaged-destinations` 中同一条正常译文可列出全部条目，插入上述文本后触发 `MarkupError`，只输出 25 条。（RC-008）这份说明本身是有效文本，读取成功，问题发生在终端输出阶段。依据为 NEED-001 和命令列表兼容性约定。

##### Maintenance Suggestions

- [M-001] src/codexspec/cleanup_runtime.py:1004 — 合并一次观察中分批加入的证明文件检查。核对结果时，基础记录和两份可选记录各触发一次完整扫描。检查旧副本时也会再次枚举已核实的父目录。在读取内容前一次核对当前已知的结果文件。旧副本的分支依赖于已核实的头指针，后续只检查新增的引用位置，同时复核其父目录身份。减少与证明文件同层的无关内容被重复读取的次数。保留挂载、实际名称、硬链接、身份和恢复顺序检查。每次盘点、加锁复查和移除前都需要独立验证。 涉及 `src/codexspec/cleanup_runtime.py`、`tests/test_cleanup_runtime.py`。依据为 `proof-sibling-identity-enumeration` 中同一结果目录内有 64 个额外文件时，三次分别调用核对函数仍需扫描 207 个条目，`replaced-proof-directories-and-full-layout-cost` 对单个可选文件、两份文件、松散及打包引用和分离头指针分别测量。替换结果目录或移动证明父目录后均无法沿用旧授权。
- [M-002] src/codexspec/installations/upgrade.py:418 — 以外层仓库为单位查询文件归属。同一批文件由外层仓库跟踪时，内容已经合并检查，但判断每个文件是否归属该仓库仍分别读取索引和暂存差异。合并一次检查中同一外层仓库的两类查询，再逐个判断各路径是否命中。减少多文件升级在一个外层仓库内启动的 Git 子进程。保留逐个路径的字面匹配、大小写处理、暂存删除、未跟踪项、内容比对与发布前复查。 涉及 `src/codexspec/installations/upgrade.py`、`tests/test_cleanup_workflow.py`。依据为 `per-owner-membership-and-staged-only-paths` 中六个文件分别引出六次归属查询和六次暂存差异查询。内容只需一次树查询，混合归属、暂存新增、暂存删除、修改、拼写别名和无关文件都有对照，检查未改变索引。
- [M-003] src/codexspec/cleanup_runtime.py:1600 — 同一轮工作树盘点只读取一遍登记指针。每个候选工作树都重新遍历全部登记目录，并解析每个目录的 `gitdir` 指针。按需在本轮内建立从已核实指针到所有匹配目录的映射，统一发现重复项。避免工作树数和登记目录数相乘的重复读取。保留单项分支、索引、操作、双向登记和缺失目录检查。每次新盘点和锁内执行重新建立映射。 涉及 `src/codexspec/cleanup_runtime.py`、`tests/test_cleanup_git.py`。依据为 `actual-registration-reading-cost-and-renewal` 实测一、四、八个工作树分别读取一、十六、六十四次指针。缺失和混合工作树的结果一致，单项复查分别需要一、四、八次读取。重复或不可读指针仍阻止操作，恢复后重新检查，批准后更换指针也会被拒绝。

#### Requirements Coverage

complete — 已核对七项需求、五项约束、三项决定、排除项和 S1 至 S16。默认盘点、局部选择、独立远端授权和评审私有交接分别检查。真实历史、关联检出、普通映射和分发对照通过。上述八项有可复现的功能缺陷。

#### Verification Summary

- `bash .codexspec/scripts/review-context.sh --feature /Users/xiaoming/code/codexspec-codexspec-worktrees/2026-1214-0053m7-feature-cleanup/.codexspec/specs/2026-1214-0053m7-feature-cleanup` 在选定工作区以只读方式执行，退出码 0。解析器清单与 Git 分段、版本及保留文件摘要一致。
- `git diff --check b5bd0e80a02458be1bf73f0a00608b3cbd66d25b` 退出码 0，与合并基点相比，Git 空白检查通过。
- `./.venv/bin/python -B internal/command_template_fragments.py --check-distribution` 退出码 0，命令源、分发模板及安装副本符合分发检查。
- `./.venv/bin/python -B -m internal.maintainer_doc_skills --check` 退出码 0，维护命令的派生文件无需修改。
- `./.venv/bin/ruff check --no-cache <29 个选中 Python 文件>` 退出码 0，所选 Python 文件通过 Ruff 检查。
- `./.venv/bin/ruff format --no-cache --check <29 个选中 Python 文件>` 退出码 0，29 个 Python 文件格式正确。
- `./.venv/bin/python -B -m mkdocs build --strict --site-dir <work>/site` 退出码 0，八语言站点严格构建成功。
- `./.venv/bin/python -B -m tests.run_pytest -q -o addopts= -o tmp_path_retention_policy=failed -p no:cacheprovider --tb=short --durations=20 tests/test_package_contents.py::test_built_archives_contain_resolvers_and_all_current_command_templates tests/test_distill_review_packaging.py::test_built_archives_contain_complete_distill_review_runtime` 退出码 0，两个归档内容测试通过。
- `./.venv/bin/python -B -m tests.run_pytest -q -o addopts= -o tmp_path_retention_policy=failed -p no:cacheprovider --tb=short --durations=20 -n 0 --junitxml=<records>/review-resolver-suite.xml tests/test_runtime_reliability_installation.py tests/test_runtime_reliability_review_context.py` 退出码 0，安装及解析器组 21 项和 52 个子测试通过。
- `./.venv/bin/python -B -m tests.run_pytest -q -o addopts= -o tmp_path_retention_policy=failed -p no:cacheprovider --tb=short --durations=20 -n 2 --junitxml=<records>/review-suite.xml --ignore=tests/test_runtime_reliability_installation.py --ignore=tests/test_runtime_reliability_review_context.py` 退出码 0，其余 4,552 项和 8 个子测试通过，102 项跳过。
- `python -B - / owner-binding-on-replacement-and-retry` 退出码 0，原仓库的三种关联调用可以继续，更换仓库后活动或待恢复的原目录均保留。
- `python -B - / replacement-before-historical-inventory` 退出码 0，七种原仓库调用可清理。缺少原历史时，重新盘点仍保留七种结果与旧副本。
- `python -B - / identity-changed-during-lock-contention` 退出码 0，进入锁后发现身份变更，建立、保留和释放三个动作都停止。关联调用正常。
- `python -B - / repeat-origin-and-metadata-scan-counts` 退出码 0，1、4、8 个候选各只扫描一次公共目录。八个同源对象查询一次来源，混合两个来源查询两次。
- `python -B - / resolver-and-ownership-evidence` 退出码 0，相同提交下的主工作树和关联工作树可用。六种来源、特性或解析器记录冲突均被保留。
- `python -B - / unmounted-primary-and-bare-origins` 退出码 0，在主目录、公共目录和裸仓库模拟挂载时，原授权失效，普通和无关挂载对照正常。
- `python -B - / diverged-base-provenance` 退出码 0，两个选择器都保留缺失原基线或以普通文件代替提交的结果，关联检出和可核实的历史前移不受阻。
- `python -B - / root-parent-historical-comparison` 退出码 0，根、普通提交和合并的两项合法比较均可清理。错误的父对象、顺序证据和非根空树比较被拒绝。
- `python -B - / file-backed-history-and-stale-copies` 退出码 0，五种历史样本都能区分借用、不可达或缺失对象与真实可达提交。关联检出及中断后重试按同一规则处理。
- `python -B - / foreign-repository-and-relocated-store` 退出码 0，独立 Git 存储的祖先使盘点和预留在写入前停止。自动与人工释放复核有效，外部目录与普通文本未被误判。
- `python -B - / proof-sibling-identity-enumeration` 退出码 0，完整结果在 64 个旁项下，三次核对各枚举一遍，共访问 207 项。松散和打包引用各枚举两遍。批准后的变化使操作失效。
- `python -B - / shared-observations-in-mixed-inventory` 退出码 0，八个结果和八份旧副本只遍历一次公共目录。同源查询一次，两个来源各查一次。单项及执行阶段重新获取。
- `python -B - / commit-comparisons-and-object-formats` 退出码 0，SHA-1 和 SHA-256 都能识别真实首次提交，拒绝错误合并基点、基线或无关父项。普通比较、关联检出和空仓库对照通过。
- `python -B - / history-roots-and-alternate-visibility` 退出码 0，借用或仅可读的孤立提交不能证明本地历史。引用、标签、日志和关联检出可提供证据。浅历史边界另测。
- `python -B - / foreign-store-during-lock-contention` 退出码 0，等待期间上级目录成为独立裸仓库，预留、保留和结束均停止。关联调用正常。
- `python -B - / current-branch-and-record-traversals` 退出码 0，分支、记录和混合盘点使用相同的九次 Git 依赖查询。单项与批量结果相同，后增引用使旧授权失效。
- `python -B - / dependency-read-failure-cost-and-renewal` 退出码 0，读取失败的观察者和后续合并源各只发起一次失败查询，下一次盘点在恢复后正常。
- `python -B - / checkout-reader-renewal` 退出码 0，工作树及残余登记的六种引用阻止移除，两个独立地址不受影响。
- `python -B - / relative-inputs-and-admin-origins` 退出码 0，裸仓库与相对路径的十个依赖受保护。两个独立提供者在操作后仍可用。
- `python -B - / linked-source-identity-and-controls` 退出码 0，三种引用位置中的九个关联来源受保护，三个独立来源仍可拉取。
- `python -B - / client-source-and-independent-receivers` 退出码 0，六种实际使用客户端跟踪引用的配置阻止删除。三个不同来源对照正常。
- `python -B - / unmapped-symbol-and-endpoint-resolution` 退出码 0，可解析省略后缀的地址。没有对应映射时，独立符号跟踪引用仍在。有映射时拒绝删除。
- `python -B - / named-fetch-and-endpoint-lifetime` 退出码 0，未配置合并来源也能保住八种实际拉取端点，且后续拉取成功。
- `python -B - / exact-source-fetches-without-merge-inputs` 退出码 0，五类读写关系中的十个精确来源受保护，十五个独立或通配对照操作后仍可拉取。
- `python -B - / additional-required-fetch-inputs` 退出码 0，即使合并目标不同，额外的精确拉取来源和不指定目标的来源也不会丢失。
- `python -B - / receiver-consumes-client-tracking-source` 退出码 0，接收端依赖客户端跟踪引用的七种配置都阻止删除。三种对照的拉取仍成功。
- `python -B - / configured-push-endpoints-in-other-checkouts` 退出码 0，八种推送地址依赖使旧授权失效，独立地址正常。所有推送试运行保持可用。
- `python -B - / configured-exact-push-source-dry-runs` 退出码 0，明确指定的推送源在三个位置均受保护。通配与无关配置可以继续。
- `python -B - / explicit-push-expressions-and-related-names` 退出码 0，祖先、类型、完整引用与可用的日志选择表达式仍能试推。接收端一项日志选择在操作前已不可用。
- `python -B - / ancestry-at-a-shallow-receiver` 退出码 0，五种接收端历史不足或发生变化的情况都保留分支。完整历史和相同提交正常。
- `python -B - / sender-identity-on-remote-approval` 退出码 0，有无跟踪映射都拒绝替换仓库后的授权。原仓库和关联工作树正常。
- `python -B - / unborn-merge-readers` 退出码 0，尚未首次提交的分支仍保住了直接使用的十五个来源。五个独立配置正常。第一项异名映射另行验证。
- `python -B - / ordinary-path-before-suffixed-endpoint` 退出码 0，普通同名目录不妨碍有效的后缀地址。实际仓库优先，重定向受阻。
- `python -B - / merge-parent-arguments-and-historical-results` 退出码 0，正确的合并顺序和根比较可用。解析器的明确选择与实际提交不符时，新授权仍允许清除。另用原始类型重新检查。
- `python -B - / explicit-feature-resolution-against-scope` 退出码 0，使用同一历史时，无归属结果通常只列入整仓清单。记录明确未解析到特性时，仍可进入具名清单。
- `python -B - / symbolic-push-reader-expressions` 退出码 0，十二个原本能试推的表达式失去本地跟踪来源，独立配置保持可用。
- `python -B - / exact-merge-supplier-with-suffix-fallback` 退出码 0，含 HEAD 文本的目录不再遮住客户端或接收端的实际来源，独立仓库仍可用。
- `python -B - / direct-address-and-push-revision-readers` 退出码 0，默认远端、无显式地址的远端和工作树推送来源受保护。没有访问网络，其他有效独立目标正常。
- `python -B - / checkout-and-ref-history-retention` 退出码 0，只保存在工作树或引用元数据内的提交受保护。其他引用保留这些提交时可以继续。
- `python -B - / implicit-selection-of-merge-suppliers` 退出码 0，只有明确选择来源的观察者实际选中该合并输入。十个组合中没有丢失已有来源。
- `python -B - / unborn-branch-first-mapping` 退出码 0，三处普通映射的首次上游、后增依赖和独立目标均符合预期。由旧式文件决定的副作用另测。
- `python -B - / renewal-for-observers-of-uncertain-source` 退出码 0，同一供应目录被重定向时，1、4、8 个候选各只查询一次。恢复后可用，批准后再次变化时停止。
- `python -B - / linked-and-bare-previous-checkout-push` 退出码 0，发送端和接收端的先前检出表达式用试推确认。有效依赖保留，独立、分离和日志对照可用。无效表达式未计入失败。
- `python -B - / bare-receiver-with-inner-marker` 退出码 0，Git 选中的裸仓库与核对位置相符。有效同名目录优先，内层标记不再遮蔽裸仓库或私有引用。
- `python -B - / sender-storage-identity-through-local-transport` 退出码 0，三种父级挂载模型和直接同源判断均在联络前停止。独立仓库仍可正常查询。
- `python -B - / named-remote-files-and-exact-sources` 退出码 0，有效的旧式文件地址、拉取和推送依赖仍可使用。独立和已覆盖来源不受影响。原本不可用的命令单独记录。
- `python -B - / repeated-matching-of-local-sources` 退出码 0，八个本地候选共遍历一次目标目录并查两次身份。新一轮重新查询，无本地匹配时跳过，新增依赖受保护。
- `python -B - / local-provider-change-since-approval` 退出码 0，同一尖端改由另一实际仓库提供时不能沿用旧授权。不存在有效同名仓库的后缀对照仍可用。
- `python -B - / shared-and-individual-reader-files` 退出码 0，主目录、关联检出和地址改写下的两类有效文件来源都保留。独立及无效配置对照保持原始结果。
- `python -B - / effective-files-and-configuration-precedence` 退出码 0，普通地址、单独推送地址、两个文件共存和空设置逐一与实际 Git 解析和拉取核对。拉取和推送可能选择不同地址。
- `python -B - / checkout-context-and-source-suffix` 退出码 0，在观察者目录内解析前次检出、日志及修订后缀。独立或分离提交与同名分支分别比较，不可用表达式不计为功能回退。
- `python -B - / literal-provider-and-live-readers` 退出码 0，直接和相对地址的实际依赖均阻止删除。可用的拉取仍成功。
- `python -B - / readers-of-an-admin-with-an-inner-marker` 退出码 0，实际管理目录内层标记无效时，本地及跟踪引用的读取仍受保护。两种独立来源均正常。
- `python -B - / reader-identity-across-sender-and-receiver` 退出码 0，五种方向各三种实际读取均受保护。五个独立来源可清理，后续拉取成功。
- `python -B - / paired-remote-override-recheck` 退出码 0，普通地址覆盖旧文件后独立拉取不受影响。仍读取目标的有效配置受保护。
- `python -B - / provider-check-failure-and-recovery` 退出码 0，观察失败只影响相关项目，重复查询受限。下一轮刷新后恢复，独立目标可用。
- `python -B - / remote-file-input-proof-and-precedence` 退出码 0，比较有效地址、命名文件及相对路径的真实拉取结果，区分同名覆盖、缺失与有效提供者。
- `python -B - / typed-parent-values-and-legacy-arguments` 退出码 0，按 JSON 类型区分布尔、字符串、浮点、数组、空值和缺失。畸形的显式选择仍可重新获准。实际父对象与目标相符。
- `python -B - / cache-root-above-a-linux-bind-fixture` 退出码 0，挂载表模型下，本仓库来源被拒绝，其他仓库的工作区和管理目录仍允许预留，批准后出现相同变化仍可移除。
- `python -B - / shared-round-directory-metadata-and-handoff` 退出码 0，共享轮次目录本身由外部 Git 仓库使用时，预留、保留、结束和手动清理未停止。独立对照正常。
- `python -B - / per-owner-membership-and-staged-only-paths` 退出码 0，外层仓库的六个候选触发七次索引和六次暂存差异查询。混合、别名、暂存的新增或删除和无关变更分别核对。
- `python -B - / installed-destination-deletion-aliases` 退出码 0，四处安装目标各自的已暂存和未暂存删除都保留。
- `python -B - / pending-ownership-in-ordinary-upgrade` 退出码 0，五种后续写入或移除遇到暂存变化后中止并报告部分更新。正常对照完整应用。
- `python -B - / late-output-aliases` 退出码 0，七类后续写入遇到两种链接时均保留清理工具，普通安装成功。
- `python -B - / refresh-staging-inputs` 退出码 0，配置命令和直接更新均保留临时保存、删除、权限和清单变化，同时刷新未受影响的命令。
- `python -B - / codex-context-between-injections` 退出码 0，十八种项目说明写入中，十二次链接替换被拦截。六个普通对照成功，工具内容与权限未变。
- `python -B - / pending-standard-destination-substitution` 退出码 0，评审标准逐个复制时拒绝发生变化的目标。三个宿主组合下的独立写入均成功。
- `python -B - / mounted-secondary-output-observations` 退出码 0，模拟挂载表和挂载点后，相关写入停止。无关位置不阻塞安装。
- `python -B - / second-owner-staged-inventory-before-change` 退出码 0，内外两层仓库的清单变化都会阻止更新，其他暂存内容不受影响。
- `python -B - / nested-script-index-and-cleanup-comparison` 退出码 0，两层索引中对清理脚本、普通脚本或待移除文件的修改均保留，独立暂存对照正常升级。
- `python -B - / cli-explicit-empty-fields-in-current-checkout` 退出码 0，当前工作区的语言命令保持八个 YAML 样本的键、相邻字段和正文。
- `python -B - / paired-publication-and-language-controls` 退出码 0，再次检查双端普通复制、两层索引、无写入升级及翻译。合法输出和相邻内容保持完整。
- `python -B - / menu-classifications-and-boundaries` 退出码 0，四个内部命令不能进入插件菜单。两个兼容入口独立保留，策略模块只依赖标准库。
- `python -B - / upgrades-through-parent-paths` 退出码 0，父路径及绝对路径可执行安装、更新和退役。重定向和未提交的修改阻止覆盖。
- `python -B - / literal-custom-directory-selections` 退出码 0，五种自定义目录名按字面处理。暂存变化保持原样，独立安装成功。
- `python -B - / separate-config-and-host-writes` 退出码 0，指向清理文件的配置链接不能写入，三个普通安装组合均可再次初始化。
- `python -B - / empty-explicit-key-and-neighbor-frontmatter` 退出码 0，直接翻译保留八个样本的相邻限制和原始正文，无值标记的空键保持有效。
- `python -B - / measured-owner-queries-and-index-confirmation` 退出码 0，六个文件在嵌套仓库内共用一次索引和树查询。外层已跟踪的文件仍分别查询归属。另一个仓库及无归属对照正常。
- `python -B - / foreign-rounds-while-waiting-on-lock` 退出码 0，等锁期间共享轮次目录成为另一仓库时，三个动作均继续执行。关联工作树对照正常。
- `python -B - / replaced-proof-directories-and-full-layout-cost` 退出码 0，替换或移动证明目录会中止操作。完整结果仍需三次同层扫描，松散和打包引用两次，分离头指针一次。
- `python -B - / effective-pull-mapping-on-requested-remote-deletion` 退出码 0，十五种映射中有七次未披露的本地移除，其中五个引用含独立历史。配置覆盖和无映射对照保留本地数据。
- `python -B - / actual-registration-reading-cost-and-renewal` 退出码 0，一、四、八个候选分别读取一、十六、六十四次登记指针。重复登记和批准后变化均阻止操作。
- `python -B - / cross-checkout-consumers-of-file-mapping` 退出码 0，两端工作树中有十二个可用的拉取在删除后失败。独立来源和另有受保护依赖的对照均可继续拉取。
- `python -B - / first-upstream-at-file-backed-tracking-destination` 退出码 0，未首次提交的分支可失去映射的第一个上游，批准后增加的依赖也受影响。无映射和独立对照保持可用。
- `python -B - / push-default-current-and-named-export-control` 退出码 0，五个有效的推送选择在清理后不可解析。两个独立对照仍可试推，另两种在清理前已不可用。
- `python -B - / list-commands-with-existing-unmanaged-destinations` 退出码 0，正常译文、缺失及空描述均可列出 28 项。目录和无效编码导致异常，管道超时，重定向引入外部描述，方括号文本中断输出。
- `Python 3.11 -IBS / SHA-256, git ls-tree, git show` 退出码 0，108 个安装文件与八语言目录一致。核对 v0.7.33 的 27 个命令、2 个兼容入口和新版 28 个命令。市场版本和依赖未变。
- `Python 3.11 -IBS / HTMLParser` 退出码 0，48 个页面的 4,596 个链接均能解析，其中 4,556 个含锚点。
- `Python 3.11 -IBS / ElementTree + SHA-256` 退出码 0，4,675 项与另一次完整运行的测试名及结果逐一相符，含 1,509 个清理用例和 102 个跳过项。另有 60 个子测试通过。

其中 86 组补充试验的退出码表示完成观察。Git 实际结果、引用和前后文件均独立核对，反例没有算作功能通过。测试使用可丢弃目录和本机 Git 端点，挂载关系由受控数据模拟。未改动实际挂载、用户项目或发布渠道。原生 PowerShell 和 Windows 专属行为沿用平台条件说明。

#### Coverage Gaps

None.

#### Round 10 evidence and treatment

[Event 19](implementation.md#event-19) records the caller's disposition.

The primary reviewer and specialists independently found conflicts
in explicit resolver arguments, feature resolution and symbolic
push inputs. I checked the typed arguments against actual resolver
output. The first selector probe treated a Boolean and the integer
one as equal. A second probe wrote each JSON type explicitly.

A mapped remote deletion removed an undisclosed client reference
in seven cases. In five, the local tip carried independent history.
I also confirmed the loss of an unborn branch's upstream, a
previous-checkout push source and an owner change at the shared
rounds directory while the lock was held. These cases extend the
specialists' narrower controls. I retained the four affected
obligations alongside the other ten open follow-ups.

The command list failed on a directory and on invalid encoding
before the user ran an upgrade. In a separate rendering test,
a readable description containing literal brackets stopped output.
The three earlier improvements held. Further measurements isolate
different repeated calls within one observation.

- <a id="r10-f-001"></a> [F-001 · P2](implementation.md#resolver-inputs-10) from incremental_primary_10 and incremental_lifetime_10_retry.
- <a id="r10-f-002"></a> [F-002 · P2](implementation.md#resolver-scope-10) from incremental_primary_10 and incremental_lifetime_10_retry.
- <a id="r10-f-003"></a> [F-003 · P2](implementation.md#push-tracking-10) from incremental_primary_10 and incremental_git_10.
- <a id="r10-f-004"></a> [F-004 · P2](implementation.md#shared-rounds-10) from incremental_lifetime_10_retry.
- <a id="r10-f-005"></a> [F-005 · P2](implementation.md#shared-rounds-10) from incremental_lifetime_10_retry.
- <a id="r10-f-006"></a> [F-006 · P1](implementation.md#mapped-effects-10) from incremental_git_10.
- <a id="r10-f-007"></a> [F-007 · P3](implementation.md#list-descriptions-10) from incremental_distribution_10.
- <a id="r10-f-008"></a> [F-008 · P3](implementation.md#list-descriptions-10) from coordinator.
- <a id="r10-m-001"></a> [M-001](implementation.md#proof-layout-10) from incremental_primary_10 and incremental_lifetime_10_retry.
- <a id="r10-m-002"></a> [M-002](implementation.md#enclosing-owner-10) from incremental_primary_10 and incremental_distribution_10.
- <a id="r10-m-003"></a> [M-003](implementation.md#registration-index-10) from incremental_git_10.

<a id="round-11"></a>

### Round 11 — Incremental review

The reviewers were incremental_primary_11, incremental_lifetime_11, incremental_git_11, incremental_distribution_11.

#### Verdict

**FAIL** — One P1 and eight P2 findings remain in cleanup and installation.

#### Scope

The default selector covers the entire feature in /Users/xiaoming/code/codexspec-codexspec-worktrees/2026-1214-0053m7-feature-cleanup on 2026-1214-0053m7-feature-cleanup at 0c4fa0b2386be0e65b7e5bf9e42cbb89ef17735f.
The base origin/main and merge base are both b5bd0e80a02458be1bf73f0a00608b3cbd66d25b.
No single commit, parent or focus was selected. The explicit feature is .codexspec/specs/2026-1214-0053m7-feature-cleanup.
This incremental review uses reviewer decision mode since sha256:e059378c2bc4742890a811665293702e73ca6af2bb1fc81f6900432f80ed0cfe.
The review used sha256:36631c639a48c84bde39f613709c9afa7b64ded9067d4c0b9bb132d3e0b07237 and stored records in /Users/xiaoming/.cache/codexspec/review/797fd308835574ea54a57974956066b8573c8b3d70922981ed7081842e60bc75/results/sha256-36631c639a48c84bde39f613709c9afa7b64ded9067d4c0b9bb132d3e0b07237.
Of 146 paths, 18 are committed, 0 staged, 104 unstaged and 24 untracked.
There are 130 reviewed paths and 14 checked by tools or generators.
Only this feature's implementation.md and review-code.md were excluded under codexspec-process-records-v1.
The review carried 60 entries and covered 84 afresh.

The isolated primary and independent lifetime, Git and distribution specialists completed all five passes.
All 8 contracts and 4 fresh partitions were assessed.
The index, common rules and change protocol applied throughout.
LOG and BUS covered state transitions, feature identity and authorization.
SEC traced command execution, data protection and provider side effects.
CON and ROB covered shared ownership, interruptions and retry.
PER and MAI covered repeated Git and filesystem observations and documentation clarity.
All seven assessments are complete. Python and shell rules apply to helper execution, arguments, failure and installation.
No other runtime or UI framework participates.
The risk profiles cover trust and authorization for deletion, execution of Git processes, filesystem paths, parsing and configuration,
stored results, remote providers, concurrent handoff, CLI compatibility, private values and build dependencies.

#### Findings

- [F-001][P1] src/codexspec/cleanup_runtime.py:1375 — **Git ownership of cache containers**. A checkout starts tracking saved results after inspection, or a bare Git directory encloses a result or an older clone. The unchanged child still qualifies for deletion, including files tracked in the other checkout. RC-001 covers cache_nodes, Repository.store, mirror_facts, cache_inventory and locked apply. Discovery checks the store and rounds but passes through other Git-owned containers. The bounded search is complete.
- [F-002][P2] src/codexspec/cleanup_runtime.py:1130 — **Contradictory result attribution**. The envelope associates not_evaluated with a feature, or branch attribution conflicts with the envelope checkout while the resolver path is relative or omitted. An ambiguous result enters scoped or unscoped removal. RC-002 covers result_facts, resolver_feature, result_feature, scoped inventory and reinspection. Only part of the envelope participates in the resolver consistency check. The bounded search is complete.
- [F-003][P2] src/codexspec/cleanup_runtime.py:962 — **Missing immutable comparison base**. A saved base_ref is a full object ID. A replacement repository has the same merge base but lacks the divergent base and there is no optional manifest. The new repository can remove a result belonging to the previous history. RC-003 covers comparison_base and verify_comparison for default and committed selectors. The immutable comparison input is checked only when base_sha also exists. The bounded search is complete.
- [F-004][P2] src/codexspec/cleanup_runtime.py:941 — **Conflicting fixed revisions**. A full object ID with a peeling suffix or an expression based on recorded HEAD disagrees with the comparison commit. The helper treats incompatible history as sufficient evidence of ownership. RC-004 covers selected_commit, both commit and base callers, annotated tags and moving names. Literal-only comparison ignores equivalent anchored Git revisions. The bounded search is complete.
- [F-005][P2] src/codexspec/cleanup_runtime.py:1166 — **Origin of reflog history**. A redirected primary reflog supplies the only reachability for an otherwise unowned commit. The ownership check accepts both earlier copies and saved results using that history. RC-005 covers check_git_mounts, HistorySources.commit, live_origin, primary and linked history. The Git metadata walk omits the primary logs used by rev-list. The bounded search is complete.
- [F-006][P2] src/codexspec/cleanup_runtime.py:2575 — **Ownership in an enclosing index**. A separate checkout tracks files inside an ordinary linked worktree, including after approval. Removing that worktree leaves unexpected deletions in the enclosing checkout. RC-006 covers registration, worktree, missing checkout, branch and record operations. The worktree comparison covers only its own registration and index. The bounded search is complete.
- [F-007][P2] src/codexspec/cleanup_runtime.py:2222 — **Local Git address inside a worktree**. A surviving checkout uses a tracked gitfile in the target as its remote address. The provider itself is elsewhere. After removal the same local ls-remote changed from exit 0 to 128. A pointer outside the target remained usable. RC-007 covers local_repository, fetch_locations, effective fetch and push URLs, registration_targets and GitReaders. Only the resolved Git directory identifies readers of a registration. The bounded search is complete.
- [F-008][P2] src/codexspec/installations/upgrade.py:263 — **Forced direct installation in managed projects**. A prior installation lists no cleanup command. A direct forced refresh finds a differing custom cleanup helper, command or skill. All three original files were replaced. The legacy upgrade exception does not cover current direct callers. RC-008 covers Claude and Codex direct calls, independent custom folders, init, upgrade and translation. Direct installation snapshots metadata but does not use it to verify ownership under force. The bounded search is complete.
- [F-009][P2] src/codexspec/installations/upgrade.py:142 — **Deleted parent of an installation file**. A tracked file at the future skill directory is locally deleted in the index or working tree. Upgrade creates a directory over that deletion. Restoring the file then conflicts with the installed skill. RC-009 covers Missing-destination inspection, enclosing repositories, upgrade preflight, pending writes and direct installation. The query for a missing leaf cannot find a tracked parent file. The bounded search is complete.

##### Maintenance Suggestions

- [M-001] .codexspec/specs/2026-1214-0053m7-feature-cleanup/review-spec.md:32 — The report covers fifteen decisions while the current specification also includes DEC-003. Add a dated scope note outside the original review and link the current mapping. Readers can distinguish the original review from the later upgrade decision. The review table ends at CON-005. The current specification maps DEC-003 to NFR-002. Preserve the original verdict, wording and score.
- [M-002] src/codexspec/cleanup_runtime.py:2438 — In a mixed inventory the two reader paths query each Git directory twice. Share ref rows and configuration for the same admin and branch set within one inspection. This removes duplicate subprocesses and keeps both consumers consistent. Two checkouts and a branch-only candidate produced six row scans and six config queries for three admins. Keep immediate and recursive symbolic lookup distinct and renew observations for each inspection and apply.

#### Requirements Coverage

Complete. All seven needs, five constraints, three decisions and the exclusion were assessed through REQ-001–009 and NFR-001–003.
17 of 22 incoming obligations were verified.
O-8-008, O-9-006, O-9-010, O-10-001 and O-10-002 remain unresolved. Nine new checks are required. There are no pending scenario decisions.

#### Verification Summary

The installed Bash resolver succeeded in the selected checkout. The detached mirror passed git diff --check, Ruff check and format checks,
the command distribution and maintainer checks, both archive tests, strict MkDocs and 4,596 local links across 48 pages.
Python tests.run_pytest ran the two resolver modules serially and the remainder with two workers.
Together they matched all 4,915 cases with 4,813 passes, 102 skips and 60 passing subtests.
Both helper copies and the released selection were checked separately. The Python fixture probes used disposable repositories and local remotes only.
The first coverage attribution probe assumed an incorrect base selection and exited at setup. The corrected topic branch probe completed.
Controlled observations of file mounts verified the reachability issue without mounting a filesystem.
All other probes completed. Command arguments, individual exit codes and logs accompany the result.
The distribution reviewer completed before the interruption. A resumed check verified source and mirror identities before handoff.

#### Coverage Gaps

No native Windows or PowerShell run. Portable cases and controlled mount observations supplement macOS verification. This limits platform evidence without leaving a mandatory local check incomplete.

#### Round 11 evidence and treatment

[Event 21](implementation.md#event-21) records the caller’s checks and disposition.

- <a id="r11-f-001"></a> [F-001 · P1](implementation.md#storage-11) from incremental_primary_11 and incremental_lifetime_11.
- <a id="r11-f-005"></a> [F-005 · P2](implementation.md#storage-11) from incremental_lifetime_11.
- <a id="r11-f-002"></a> [F-002 · P2](implementation.md#attribution-11) from incremental_primary_11 and incremental_lifetime_11.
- <a id="r11-f-003"></a> [F-003 · P2](implementation.md#attribution-11) from incremental_lifetime_11.
- <a id="r11-f-004"></a> [F-004 · P2](implementation.md#attribution-11) from incremental_primary_11 and incremental_lifetime_11.
- <a id="r11-f-006"></a> [F-006 · P2](implementation.md#readers-11) from incremental_git_11.
- <a id="r11-f-007"></a> [F-007 · P2](implementation.md#readers-11) from incremental_git_11.
- <a id="r11-f-008"></a> [F-008 · P2](implementation.md#installation-11) from incremental_distribution_11.
- <a id="r11-f-009"></a> [F-009 · P2](implementation.md#installation-11) from incremental_distribution_11.
- <a id="r11-m-001"></a> [M-001](implementation.md#maintenance-11) from incremental_primary_11.
- <a id="r11-m-002"></a> [M-002](implementation.md#maintenance-11) from incremental_git_11.

<a id="round-12"></a>

### Round 12 — Incremental review

The reviewers were incremental_primary_12, incremental_lifetime_12, incremental_git_12, incremental_distribution_12.

#### Verdict

**FAIL** — An independent Git index and a project customization can be lost. A contradictory single-commit result also remains eligible for removal.

#### Scope

The default selector covers the entire feature in /Users/xiaoming/code/codexspec-codexspec-worktrees/2026-1214-0053m7-feature-cleanup on 2026-1214-0053m7-feature-cleanup at 0c4fa0b2386be0e65b7e5bf9e42cbb89ef17735f.
The base origin/main and merge base are both b5bd0e80a02458be1bf73f0a00608b3cbd66d25b.
No single commit, parent or focus was selected. The explicit feature is .codexspec/specs/2026-1214-0053m7-feature-cleanup.
This incremental review uses reviewer decision mode since sha256:36631c639a48c84bde39f613709c9afa7b64ded9067d4c0b9bb132d3e0b07237.
The review used sha256:d6a4a50b27a294586e8b4840dab6d18e9359de059f520f5f6ccdb7f6d303c4c6 and stored records in /Users/xiaoming/.cache/codexspec/review/797fd308835574ea54a57974956066b8573c8b3d70922981ed7081842e60bc75/results/sha256-d6a4a50b27a294586e8b4840dab6d18e9359de059f520f5f6ccdb7f6d303c4c6.
Of 146 paths, 18 are committed, 0 staged, 104 unstaged and 24 untracked.
There are 130 reviewed paths and 14 checked by tools or generators.
Only this feature's implementation.md and review-code.md were excluded under codexspec-process-records-v1.
The review carried 60 entries and covered 84 afresh.

The isolated primary and independent lifetime, Git and distribution specialists completed all five passes.
All 8 contracts and 4 fresh partitions were assessed.
The index, common rules and change protocol applied throughout.
LOG and BUS covered state transitions, feature identity and authorization.
SEC traced command execution, data protection and provider side effects.
CON and ROB covered shared ownership, interruptions and retry.
PER and MAI covered repeated Git and filesystem observations and documentation clarity.
All seven assessments are complete. Python and shell rules apply to helper execution, arguments, failure and installation.
No other runtime or UI framework participates.
The risk profiles cover trust and authorization for deletion, execution of Git processes, filesystem paths, parsing and configuration,
stored results, remote providers, concurrent handoff, CLI compatibility, private values and build dependencies.

#### Findings

- [F-001][P2] src/codexspec/cleanup_runtime.py:1507 — **Removing an external result also removes an independent checkout at its root**. Initialize a repository in a finished result and stage its report. Inventory still offers removal. Approving deletion of the result also deletes the independent index and repository. RC-001 covers result identity, the containing Git index, bare storage, legacy clones and manual renewal. The resource check stops at the containing directory. The bounded search is complete.
- [F-002][P3] src/codexspec/cleanup_runtime.py:1147 — **A single-commit result can claim whole-feature coverage**. A valid commit and parent with both completeness claims set to true still qualify for removal. A result with contradictory scope receives a new grant and can be deleted. RC-002 covers commit and uncommitted selectors, manifest comparison, legacy fields and valid partial coverage. The two claims agree with each other but the selector rules out complete coverage. The bounded search is complete.
- [F-003][P2] src/codexspec/commands/installer.py:451 — **An alternate spelling of the Claude directory bypasses managed installation checks**. On a case-insensitive volume, direct forced installation into .claude/commands/CodexSpec selects custom mode for the same directory. A differing project command that is absent from the managed inventory is overwritten. RC-003 covers canonical and alternate Claude command and helper destinations, custom directories, host adapters and Codex. The destination classification uses the path spelling alone. The bounded search is complete.

##### Maintenance Suggestions

None.

#### Requirements Coverage

Complete. All seven needs, five constraints, three decisions and the exclusion were assessed through REQ-001–009 and NFR-001–003.
11 of 14 incoming obligations were verified.
Three incoming obligations need further work. Both previous maintenance changes were verified. The new obligations cover these specific residual cases.

#### Verification Summary

Project whitespace, distribution consistency, maintainer generation, Ruff checks, formatting, strict site generation and both archive tests passed. The two isolated test groups matched the project test population exactly, with 4,840 passes, 102 skips and 60 passing subtests. All commands ran with independent Git metadata and copied dependencies. The checkout and selected mirror remained unchanged. The first single-commit fixture used a null parent for a root, so it tested invalid parentage. A second fixture supplied the real commit and parent. It reproduced deletion with contradictory completeness. The result ownership and directory spelling controls reproduced both losses on macOS.

- `bash .codexspec/scripts/review-context.sh --feature /Users/xiaoming/code/codexspec-codexspec-worktrees/2026-1214-0053m7-feature-cleanup/.codexspec/specs/2026-1214-0053m7-feature-cleanup (selected checkout, exit 0)`
- `python -B - < installation-alias-and-commit-parent.py (isolated mirror, exit 0, installation-alias-and-commit-parent.log)`
- `python -B - < result-ownership-check.py (isolated mirror, exit 0, result-ownership-check.log)`
- `./.venv/bin/python -B -m tests.run_pytest -q -o addopts= -o tmp_path_retention_policy=failed -p no:cacheprovider --tb=short --durations=20 tests/test_package_contents.py::test_built_archives_contain_resolvers_and_all_current_command_templates tests/test_distill_review_packaging.py::test_built_archives_contain_complete_distill_review_runtime (isolated mirror, exit 0, review-archives.log)`
- `git diff --check b5bd0e80a02458be1bf73f0a00608b3cbd66d25b (isolated mirror, exit 0, review-diff.log)`
- `./.venv/bin/python -B internal/command_template_fragments.py --check-distribution (isolated mirror, exit 0, review-distribution.log)`
- `./.venv/bin/python -B -m mkdocs build --strict --site-dir '<work>/site' (isolated mirror, exit 0, review-docs.log)`
- `./.venv/bin/ruff format --no-cache --check internal/ci_policy.py internal/command_template_fragments.py internal/release.py src/codexspec/__init__.py src/codexspec/commands/installer.py src/codexspec/installations/cli.py src/codexspec/installations/metadata.py src/codexspec/installations/render.py src/codexspec/installations/upgrade.py src/codexspec/integrations/base.py src/codexspec/integrations/claude.py src/codexspec/integrations/codex.py src/codexspec/review_standards.py tests/commands/test_installer.py tests/test_ci_policy.py tests/test_cli.py tests/test_command_retirement.py tests/test_installation_upgrade.py tests/test_maintainer_doc_tools.py tests/test_package_contents.py tests/test_release.py tests/test_translation_files.py .claude/commands/codexspec/cleanup-helper.py .codexspec/scripts/cleanup-helper.py src/codexspec/cleanup_runtime.py tests/cleanup_support.py tests/test_cleanup_git.py tests/test_cleanup_runtime.py tests/test_cleanup_workflow.py (isolated mirror, exit 0, review-format.log)`
- `./.venv/bin/ruff check --no-cache internal/ci_policy.py internal/command_template_fragments.py internal/release.py src/codexspec/__init__.py src/codexspec/commands/installer.py src/codexspec/installations/cli.py src/codexspec/installations/metadata.py src/codexspec/installations/render.py src/codexspec/installations/upgrade.py src/codexspec/integrations/base.py src/codexspec/integrations/claude.py src/codexspec/integrations/codex.py src/codexspec/review_standards.py tests/commands/test_installer.py tests/test_ci_policy.py tests/test_cli.py tests/test_command_retirement.py tests/test_installation_upgrade.py tests/test_maintainer_doc_tools.py tests/test_package_contents.py tests/test_release.py tests/test_translation_files.py .claude/commands/codexspec/cleanup-helper.py .codexspec/scripts/cleanup-helper.py src/codexspec/cleanup_runtime.py tests/cleanup_support.py tests/test_cleanup_git.py tests/test_cleanup_runtime.py tests/test_cleanup_workflow.py (isolated mirror, exit 0, review-lint.log)`
- `./.venv/bin/python -B -m internal.maintainer_doc_skills --check (isolated mirror, exit 0, review-maintainer.log)`
- `./.venv/bin/python -B -m tests.run_pytest -q -o addopts= -o tmp_path_retention_policy=failed -p no:cacheprovider --tb=short --durations=20 -n 0 '--junitxml=<records>/review-resolver-suite.xml' tests/test_runtime_reliability_installation.py tests/test_runtime_reliability_review_context.py (isolated mirror, exit 0, review-resolver-suite.log)`
- `./.venv/bin/python -B -m tests.run_pytest -q -o addopts= -o tmp_path_retention_policy=failed -p no:cacheprovider --tb=short --durations=20 -n 4 --dist worksteal '--junitxml=<records>/review-suite.xml' --ignore=tests/test_runtime_reliability_installation.py --ignore=tests/test_runtime_reliability_review_context.py (isolated mirror, exit 0, review-suite.log)`

#### Coverage Gaps

G-001. Native Windows and PowerShell were unavailable. macOS provided the filesystem and Git checks. Platform-specific substitutes covered mount handling and byte conversion. This limits platform evidence without blocking the required local checks.

#### Round 12 evidence and treatment

[Event 23](implementation.md#event-23) records the caller’s checks and disposition.

- <a id="r12-f-001"></a> [F-001 · P2](implementation.md#result-root-12) from incremental_primary_12 and incremental_lifetime_12.
- <a id="r12-f-002"></a> [F-002 · P3](implementation.md#limited-scope-12) from incremental_primary_12.
- <a id="r12-f-003"></a> [F-003 · P2](implementation.md#managed-spelling-12) from incremental_primary_12 and incremental_distribution_12.

<a id="round-13"></a>

### Round 13 — Incremental review

The reviewers were incremental_primary_13, incremental_lifetime_13, incremental_git_13, incremental_distribution_13.

#### Verdict

**PASS** — All six follow-ups were verified for the supported workflows. The independent checks found no defect requiring repair before merge.

#### Scope

The default selector covers the entire feature in /Users/xiaoming/code/codexspec-codexspec-worktrees/2026-1214-0053m7-feature-cleanup on 2026-1214-0053m7-feature-cleanup at 0c4fa0b2386be0e65b7e5bf9e42cbb89ef17735f.
The base origin/main and merge base are both b5bd0e80a02458be1bf73f0a00608b3cbd66d25b.
No single commit, parent or focus was selected. The explicit feature is .codexspec/specs/2026-1214-0053m7-feature-cleanup.
This incremental review uses reviewer decision mode since sha256:d6a4a50b27a294586e8b4840dab6d18e9359de059f520f5f6ccdb7f6d303c4c6.
The review used sha256:5b44f98aa299471e01e635a20b638a3c6e05aa81bd9cdde1c6dd12d242e95fbb and stored records in /Users/xiaoming/.cache/codexspec/review/797fd308835574ea54a57974956066b8573c8b3d70922981ed7081842e60bc75/results/sha256-5b44f98aa299471e01e635a20b638a3c6e05aa81bd9cdde1c6dd12d242e95fbb.
Of 146 paths, 18 are committed, 0 staged, 104 unstaged and 24 untracked.
There are 130 reviewed paths and 14 checked by tools or generators.
Only this feature's implementation.md and review-code.md were excluded under codexspec-process-records-v1.
The review carried 60 entries and covered 84 afresh.

The isolated primary and independent lifetime, Git and distribution specialists completed all five passes.
All 8 contracts and 4 fresh partitions were assessed.
The index, common rules and change protocol applied throughout.
LOG and BUS covered state transitions, feature identity and authorization.
SEC traced command execution, data protection and provider side effects.
CON and ROB covered shared ownership, interruptions and retry.
PER and MAI covered repeated Git and filesystem observations and documentation clarity.
All seven assessments are complete. Python and shell rules apply to helper execution, arguments, failure and installation.
No other runtime or UI framework participates.
The risk profiles cover trust and authorization for deletion, execution of Git processes, filesystem paths, parsing and configuration,
stored results, remote providers, concurrent handoff, CLI compatibility, private values and build dependencies.

#### Findings

None.

##### Maintenance Suggestions

None.

#### Requirements Coverage

Complete. All seven needs, five constraints, three decisions and the exclusion were assessed through REQ-001–009 and NFR-001–003.
6 of 6 incoming obligations were verified.
Both direct installation files, the actual result directory and the restricted comparison controls passed. No maintenance item or scenario decision remains. A fresh complete review is still required for acceptance.

#### Verification Summary

Project whitespace, distribution consistency, maintainer generation, Ruff checks, formatting, strict site generation and both archive tests passed. The two isolated test groups matched the project test population exactly, with 4,847 passes, 102 skips and 60 passing subtests. All commands ran with independent Git metadata and copied dependencies. The checkout and selected mirror remained unchanged. In six separate filesystem checks the helper and command each stayed intact through both names of a managed directory. A distinct custom directory installed normally. A separate probe on this volume substituted U+017F for the ASCII s in the directory name. The external Python installer with force enabled can then overwrite an unrecorded command or helper. The CLI, adapters and release renderer supply fixed ASCII names. No supplied caller or documented workflow uses that substitution. The specialist assessed it outside the pre-merge threshold. The result applies to the supported entry points.

- `bash .codexspec/scripts/review-context.sh --feature /Users/xiaoming/code/codexspec-codexspec-worktrees/2026-1214-0053m7-feature-cleanup/.codexspec/specs/2026-1214-0053m7-feature-cleanup (selected checkout, exit 0)`
- `python -B - < managed-command-and-helper.py (isolated mirror, exit 0, managed-command-and-helper.log)`
- `python -B - < physical-directory-check.py (isolated mirror, exit 0, physical-directory-check.log)`
- `./.venv/bin/python -B -m tests.run_pytest -q -o addopts= -o tmp_path_retention_policy=failed -p no:cacheprovider --tb=short --durations=20 tests/test_package_contents.py::test_built_archives_contain_resolvers_and_all_current_command_templates tests/test_distill_review_packaging.py::test_built_archives_contain_complete_distill_review_runtime (isolated mirror, exit 0, review-archives.log)`
- `git diff --check b5bd0e80a02458be1bf73f0a00608b3cbd66d25b (isolated mirror, exit 0, review-diff.log)`
- `./.venv/bin/python -B internal/command_template_fragments.py --check-distribution (isolated mirror, exit 0, review-distribution.log)`
- `./.venv/bin/python -B -m mkdocs build --strict --site-dir '<work>/site' (isolated mirror, exit 0, review-docs.log)`
- `./.venv/bin/ruff format --no-cache --check internal/ci_policy.py internal/command_template_fragments.py internal/release.py src/codexspec/__init__.py src/codexspec/commands/installer.py src/codexspec/installations/cli.py src/codexspec/installations/metadata.py src/codexspec/installations/render.py src/codexspec/installations/upgrade.py src/codexspec/integrations/base.py src/codexspec/integrations/claude.py src/codexspec/integrations/codex.py src/codexspec/review_standards.py tests/commands/test_installer.py tests/test_ci_policy.py tests/test_cli.py tests/test_command_retirement.py tests/test_installation_upgrade.py tests/test_maintainer_doc_tools.py tests/test_package_contents.py tests/test_release.py tests/test_translation_files.py .claude/commands/codexspec/cleanup-helper.py .codexspec/scripts/cleanup-helper.py src/codexspec/cleanup_runtime.py tests/cleanup_support.py tests/test_cleanup_git.py tests/test_cleanup_runtime.py tests/test_cleanup_workflow.py (isolated mirror, exit 0, review-format.log)`
- `./.venv/bin/ruff check --no-cache internal/ci_policy.py internal/command_template_fragments.py internal/release.py src/codexspec/__init__.py src/codexspec/commands/installer.py src/codexspec/installations/cli.py src/codexspec/installations/metadata.py src/codexspec/installations/render.py src/codexspec/installations/upgrade.py src/codexspec/integrations/base.py src/codexspec/integrations/claude.py src/codexspec/integrations/codex.py src/codexspec/review_standards.py tests/commands/test_installer.py tests/test_ci_policy.py tests/test_cli.py tests/test_command_retirement.py tests/test_installation_upgrade.py tests/test_maintainer_doc_tools.py tests/test_package_contents.py tests/test_release.py tests/test_translation_files.py .claude/commands/codexspec/cleanup-helper.py .codexspec/scripts/cleanup-helper.py src/codexspec/cleanup_runtime.py tests/cleanup_support.py tests/test_cleanup_git.py tests/test_cleanup_runtime.py tests/test_cleanup_workflow.py (isolated mirror, exit 0, review-lint.log)`
- `./.venv/bin/python -B -m internal.maintainer_doc_skills --check (isolated mirror, exit 0, review-maintainer.log)`
- `./.venv/bin/python -B -m tests.run_pytest -q -o addopts= -o tmp_path_retention_policy=failed -p no:cacheprovider --tb=short --durations=20 -n 0 '--junitxml=<records>/review-resolver-suite.xml' tests/test_runtime_reliability_installation.py tests/test_runtime_reliability_review_context.py (isolated mirror, exit 0, review-resolver-suite.log)`
- `./.venv/bin/python -B -m tests.run_pytest -q -o addopts= -o tmp_path_retention_policy=failed -p no:cacheprovider --tb=short --durations=20 -n 4 --dist worksteal '--junitxml=<records>/review-suite.xml' --ignore=tests/test_runtime_reliability_installation.py --ignore=tests/test_runtime_reliability_review_context.py (isolated mirror, exit 0, review-suite.log)`

#### Coverage Gaps

G-001. Native Windows and PowerShell were unavailable. macOS provided the filesystem and Git checks. Platform-specific substitutes covered mount handling and byte conversion. This limits platform evidence without blocking the required local checks.

#### Round 13 evidence and treatment

[Event 25](implementation.md#event-25) records the caller’s checks and disposition.

<a id="round-14"></a>

### Round 14 — Complete feature review

The reviewers were complete_primary_14, complete_lifetime_14, complete_git_14, complete_distribution_14.

#### Verdict

**FAIL** — A supported uncommitted review lacks a required ownership record. Two tests cannot read the translated files on a CP1252 host.

#### Scope

The default selector covers the entire feature in /Users/xiaoming/code/codexspec-codexspec-worktrees/2026-1214-0053m7-feature-cleanup on 2026-1214-0053m7-feature-cleanup at 0c4fa0b2386be0e65b7e5bf9e42cbb89ef17735f.
The base origin/main and merge base are both b5bd0e80a02458be1bf73f0a00608b3cbd66d25b.
No single commit, parent or focus was selected. The explicit feature is .codexspec/specs/2026-1214-0053m7-feature-cleanup.
This complete review uses reviewer decision mode.
The review used sha256:5b44f98aa299471e01e635a20b638a3c6e05aa81bd9cdde1c6dd12d242e95fbb and stored records in /Users/xiaoming/.cache/codexspec/review/797fd308835574ea54a57974956066b8573c8b3d70922981ed7081842e60bc75/results/sha256-5b44f98aa299471e01e635a20b638a3c6e05aa81bd9cdde1c6dd12d242e95fbb.
Of 146 paths, 18 are committed, 0 staged, 104 unstaged and 24 untracked.
There are 130 reviewed paths and 14 checked by tools or generators.
Only this feature's implementation.md and review-code.md were excluded under codexspec-process-records-v1.
The review carried 0 entries and covered 144 afresh.

The isolated primary and independent lifetime, Git and distribution specialists completed all five passes.
All 8 contracts and 5 fresh partitions were assessed.
The index, common rules and change protocol applied throughout.
LOG and BUS covered state transitions, feature identity and authorization.
SEC traced command execution, data protection and provider side effects.
CON and ROB covered shared ownership, interruptions and retry.
PER and MAI covered repeated Git and filesystem observations and documentation clarity.
All seven assessments are complete. Python and shell rules apply to helper execution, arguments, failure and installation.
No other runtime or UI framework participates.
The risk profiles cover trust and authorization for deletion, execution of Git processes, filesystem paths, parsing and configuration,
stored results, remote providers, concurrent handoff, CLI compatibility, private values and build dependencies.

#### Findings

- [F-001][P3] templates/review-code/change-review.md:70 — **A finished uncommitted review can lose its cleanup attribution**. Follow the result storage instructions after a standalone --uncommitted review with an explicit feature. The envelope carries no commit or base object and the checklist omits the validated manifest. Feature-filtered inspection finds no result. Unfiltered inventory keeps it as unknown. Adding the exact resolver manifest makes the same finished result selectable. RC-001 covers template and installed review instructions, both resolvers, result_history, cache inventory and other selectors with recorded commit evidence. The producer omits the only required origin evidence for this selector. The bounded search is complete.
- [F-002][P2] tests/test_cleanup_workflow.py:1645 — **Translated command assertions depend on the machine encoding**. Run the separate and owned-link Chinese refresh cases with the CP1252 default used by Windows Python installations. The two assertions at lines 1645 and 1649 fail to read correctly written UTF-8 command files. The same tests pass with a UTF-8 default. RC-002 covers the two refresh assertions, installer output, English-only and other localized command tests. The assertions use the locale default instead of the encoding used by the installer. The bounded search is complete.

##### Maintenance Suggestions

- [M-001] src/codexspec/cleanup_runtime.py:1836 — The permitted registration metadata and the reachability scan list four identical history paths in different places. Share one immutable sequence between the permitted files and the scan. Readers can identify the admitted files that need a history check and verify their scope at one declaration. registration_evidence at lines 1836–1846 and branch_facts at lines 2654–2655 independently name both logs and two recovery pointers. Keep all four paths, other permitted metadata, both reflog columns and the private-ref checks unchanged.

#### Requirements Coverage

Complete. All seven needs, five constraints, three decisions and the exclusion were assessed through REQ-001–009 and NFR-001–003.
There were no incoming obligations.
Two targeted checks are required. The one maintenance suggestion concerns the relationship between accepted worktree metadata and the recovery scan.

#### Verification Summary

Project whitespace, distribution consistency, maintainer generation, Ruff checks, formatting, strict site generation and both archive tests passed. The two isolated test groups matched the project test population exactly, with 4,847 passes, 102 skips and 60 passing subtests. All commands ran with independent Git metadata and copied dependencies. The checkout and selected mirror remained unchanged. An uncommitted review fixture produced zero scoped results without the resolver manifest and one with the exact manifest. A separate codec probe ran both translation scenarios. Each failed under the simulated CP1252 default and passed under UTF-8. The probe confirmed the failed assertions independently of the macOS test run.

- `bash .codexspec/scripts/review-context.sh --feature /Users/xiaoming/code/codexspec-codexspec-worktrees/2026-1214-0053m7-feature-cleanup/.codexspec/specs/2026-1214-0053m7-feature-cleanup (selected checkout, exit 0)`
- `./.venv/bin/python -B -m tests.run_pytest -q -o addopts= -o tmp_path_retention_policy=failed -p no:cacheprovider --tb=short --durations=20 tests/test_package_contents.py::test_built_archives_contain_resolvers_and_all_current_command_templates tests/test_distill_review_packaging.py::test_built_archives_contain_complete_distill_review_runtime (isolated mirror, exit 0, review-archives.log)`
- `git diff --check b5bd0e80a02458be1bf73f0a00608b3cbd66d25b (isolated mirror, exit 0, review-diff.log)`
- `./.venv/bin/python -B internal/command_template_fragments.py --check-distribution (isolated mirror, exit 0, review-distribution.log)`
- `./.venv/bin/python -B -m mkdocs build --strict --site-dir '<work>/site' (isolated mirror, exit 0, review-docs.log)`
- `./.venv/bin/ruff format --no-cache --check internal/ci_policy.py internal/command_template_fragments.py internal/release.py src/codexspec/__init__.py src/codexspec/commands/installer.py src/codexspec/installations/cli.py src/codexspec/installations/metadata.py src/codexspec/installations/render.py src/codexspec/installations/upgrade.py src/codexspec/integrations/base.py src/codexspec/integrations/claude.py src/codexspec/integrations/codex.py src/codexspec/review_standards.py tests/commands/test_installer.py tests/test_ci_policy.py tests/test_cli.py tests/test_command_retirement.py tests/test_installation_upgrade.py tests/test_maintainer_doc_tools.py tests/test_package_contents.py tests/test_release.py tests/test_translation_files.py .claude/commands/codexspec/cleanup-helper.py .codexspec/scripts/cleanup-helper.py src/codexspec/cleanup_runtime.py tests/cleanup_support.py tests/test_cleanup_git.py tests/test_cleanup_runtime.py tests/test_cleanup_workflow.py (isolated mirror, exit 0, review-format.log)`
- `./.venv/bin/ruff check --no-cache internal/ci_policy.py internal/command_template_fragments.py internal/release.py src/codexspec/__init__.py src/codexspec/commands/installer.py src/codexspec/installations/cli.py src/codexspec/installations/metadata.py src/codexspec/installations/render.py src/codexspec/installations/upgrade.py src/codexspec/integrations/base.py src/codexspec/integrations/claude.py src/codexspec/integrations/codex.py src/codexspec/review_standards.py tests/commands/test_installer.py tests/test_ci_policy.py tests/test_cli.py tests/test_command_retirement.py tests/test_installation_upgrade.py tests/test_maintainer_doc_tools.py tests/test_package_contents.py tests/test_release.py tests/test_translation_files.py .claude/commands/codexspec/cleanup-helper.py .codexspec/scripts/cleanup-helper.py src/codexspec/cleanup_runtime.py tests/cleanup_support.py tests/test_cleanup_git.py tests/test_cleanup_runtime.py tests/test_cleanup_workflow.py (isolated mirror, exit 0, review-lint.log)`
- `./.venv/bin/python -B -m internal.maintainer_doc_skills --check (isolated mirror, exit 0, review-maintainer.log)`
- `./.venv/bin/python -B -m tests.run_pytest -q -o addopts= -o tmp_path_retention_policy=failed -p no:cacheprovider --tb=short --durations=20 -n 0 '--junitxml=<records>/review-resolver-suite.xml' tests/test_runtime_reliability_installation.py tests/test_runtime_reliability_review_context.py (isolated mirror, exit 0, review-resolver-suite.log)`
- `./.venv/bin/python -B -m tests.run_pytest -q -o addopts= -o tmp_path_retention_policy=failed -p no:cacheprovider --tb=short --durations=20 -n 4 --dist worksteal '--junitxml=<records>/review-suite.xml' --ignore=tests/test_runtime_reliability_installation.py --ignore=tests/test_runtime_reliability_review_context.py (isolated mirror, exit 0, review-suite.log)`
- `python -B - < standalone-uncommitted-result.py (isolated mirror, exit 0, standalone-uncommitted-result.log)`
- `python -B - < translated-command-default-codec.py (isolated mirror, exit 0, translated-command-default-codec.log)`

#### Coverage Gaps

G-001. Native Windows and PowerShell were unavailable. macOS provided the filesystem and Git checks. Platform-specific substitutes covered mount handling and byte conversion. This limits platform evidence without blocking the required local checks.

#### Round 14 evidence and treatment

[Event 27](implementation.md#event-27) records the caller’s checks and disposition.

- <a id="r14-f-001"></a> [F-001 · P3](implementation.md#resolver-proof-14) from complete_lifetime_14.
- <a id="r14-f-002"></a> [F-002 · P2](implementation.md#command-codec-14) from complete_distribution_14.
- <a id="r14-m-001"></a> [M-001](implementation.md#worktree-history-14) from complete_git_14.

<a id="round-15"></a>

### Round 15 — Complete feature review

The reviewers were complete_primary_15, complete_lifetime_15, complete_git_15, complete_distribution_15.

#### Verdict

**PASS** — The review covered all 144 selected files afresh. The verification suite covered all 24 scenario variants. No defect requiring repair before merge remains.

#### Scope

The default selector covers the entire feature in /Users/xiaoming/code/codexspec-codexspec-worktrees/2026-1214-0053m7-feature-cleanup on 2026-1214-0053m7-feature-cleanup at 0c4fa0b2386be0e65b7e5bf9e42cbb89ef17735f.
The base origin/main and merge base are both b5bd0e80a02458be1bf73f0a00608b3cbd66d25b.
No single commit, parent or focus was selected. The explicit feature is .codexspec/specs/2026-1214-0053m7-feature-cleanup.
This complete review uses reviewer decision mode.
The review used sha256:728d7034533329d8cdc01aa0057d00a52c0da369ba29932ab3a5b84271f80856 and stored records in /Users/xiaoming/.cache/codexspec/review/797fd308835574ea54a57974956066b8573c8b3d70922981ed7081842e60bc75/results/sha256-728d7034533329d8cdc01aa0057d00a52c0da369ba29932ab3a5b84271f80856.
Of 146 paths, 18 are committed, 0 staged, 104 unstaged and 24 untracked.
There are 130 reviewed paths and 14 checked by tools or generators.
Only this feature's implementation.md and review-code.md were excluded under codexspec-process-records-v1.
The review carried 0 entries and covered 144 afresh.
The request used --incremental-from sha256:5b44f98aa299471e01e635a20b638a3c6e05aa81bd9cdde1c6dd12d242e95fbb. The applicable change-review.md digest changed, so this invocation performed a complete review.

The isolated primary and independent lifetime, Git and distribution specialists completed all five passes.
All 8 contracts and 5 fresh partitions were assessed.
The index, common rules and change protocol applied throughout.
LOG and BUS covered state transitions, feature identity and authorization.
SEC traced command execution, data protection and provider side effects.
CON and ROB covered shared ownership, interruptions and retry.
PER and MAI covered repeated Git and filesystem observations and documentation clarity.
All seven assessments are complete. Python and shell rules apply to helper execution, arguments, failure and installation.
No additional framework-specific standard applied.
The risk profiles cover trust and authorization for deletion, execution of Git processes, filesystem paths, parsing and configuration,
stored results, remote providers, concurrent handoff, CLI compatibility, private values and build dependencies.

#### Findings

None.

##### Maintenance Suggestions

None.

#### Requirements Coverage

Complete. All seven needs, five constraints, three decisions and the exclusion were assessed through REQ-001–009 and NFR-001–003.
2 of 2 incoming obligations were verified.
The Git specialist and primary reviewer verified the shared history paths for worktree recovery. Both reflog columns and the existing private-ref safeguards remain covered. The maintenance assessment is complete.

#### Verification Summary

Project whitespace, distribution consistency, maintainer generation, Ruff checks, formatting, strict site generation and both archive tests passed. The two isolated test groups matched the project test population exactly, with 4,848 passes, 102 skips and 60 passing subtests. After the checkout supplied the manifest, the isolated checks ran with independent Git metadata and copied dependencies. The checkout and selected mirror remained unchanged. A standalone uncommitted resolver probe verified scoped retention and recovery. Both translated command tests passed under CP1252 and UTF-8 defaults. Eight filesystem cases covered the command and helper in the standard directory, two physical aliases and a separate custom directory. Remote tests used local fixtures or controlled observations.

- `bash .codexspec/scripts/review-context.sh --feature /Users/xiaoming/code/codexspec-codexspec-worktrees/2026-1214-0053m7-feature-cleanup/.codexspec/specs/2026-1214-0053m7-feature-cleanup (selected checkout, exit 0)`
- `python -B - < direct-alias-recheck.py (isolated mirror, exit 0, direct-alias-recheck.log)`
- `./.venv/bin/python -B -m tests.run_pytest -q -o addopts= -o tmp_path_retention_policy=failed -p no:cacheprovider --tb=short --durations=20 tests/test_package_contents.py::test_built_archives_contain_resolvers_and_all_current_command_templates tests/test_distill_review_packaging.py::test_built_archives_contain_complete_distill_review_runtime (isolated mirror, exit 0, review-archives.log)`
- `git diff --check b5bd0e80a02458be1bf73f0a00608b3cbd66d25b (isolated mirror, exit 0, review-diff.log)`
- `./.venv/bin/python -B internal/command_template_fragments.py --check-distribution (isolated mirror, exit 0, review-distribution.log)`
- `./.venv/bin/python -B -m mkdocs build --strict --site-dir '<work>/site' (isolated mirror, exit 0, review-docs.log)`
- `./.venv/bin/ruff format --no-cache --check internal/ci_policy.py internal/command_template_fragments.py internal/release.py src/codexspec/__init__.py src/codexspec/commands/installer.py src/codexspec/installations/cli.py src/codexspec/installations/metadata.py src/codexspec/installations/render.py src/codexspec/installations/upgrade.py src/codexspec/integrations/base.py src/codexspec/integrations/claude.py src/codexspec/integrations/codex.py src/codexspec/review_standards.py tests/commands/test_installer.py tests/test_ci_policy.py tests/test_cli.py tests/test_command_retirement.py tests/test_installation_upgrade.py tests/test_maintainer_doc_tools.py tests/test_package_contents.py tests/test_release.py tests/test_translation_files.py .claude/commands/codexspec/cleanup-helper.py .codexspec/scripts/cleanup-helper.py src/codexspec/cleanup_runtime.py tests/cleanup_support.py tests/test_cleanup_git.py tests/test_cleanup_runtime.py tests/test_cleanup_workflow.py (isolated mirror, exit 0, review-format.log)`
- `./.venv/bin/ruff check --no-cache internal/ci_policy.py internal/command_template_fragments.py internal/release.py src/codexspec/__init__.py src/codexspec/commands/installer.py src/codexspec/installations/cli.py src/codexspec/installations/metadata.py src/codexspec/installations/render.py src/codexspec/installations/upgrade.py src/codexspec/integrations/base.py src/codexspec/integrations/claude.py src/codexspec/integrations/codex.py src/codexspec/review_standards.py tests/commands/test_installer.py tests/test_ci_policy.py tests/test_cli.py tests/test_command_retirement.py tests/test_installation_upgrade.py tests/test_maintainer_doc_tools.py tests/test_package_contents.py tests/test_release.py tests/test_translation_files.py .claude/commands/codexspec/cleanup-helper.py .codexspec/scripts/cleanup-helper.py src/codexspec/cleanup_runtime.py tests/cleanup_support.py tests/test_cleanup_git.py tests/test_cleanup_runtime.py tests/test_cleanup_workflow.py (isolated mirror, exit 0, review-lint.log)`
- `./.venv/bin/python -B -m internal.maintainer_doc_skills --check (isolated mirror, exit 0, review-maintainer.log)`
- `./.venv/bin/python -B -m tests.run_pytest -q -o addopts= -o tmp_path_retention_policy=failed -p no:cacheprovider --tb=short --durations=20 -n 0 '--junitxml=<records>/review-resolver-suite.xml' tests/test_runtime_reliability_installation.py tests/test_runtime_reliability_review_context.py (isolated mirror, exit 0, review-resolver-suite.log)`
- `./.venv/bin/python -B -m tests.run_pytest -q -o addopts= -o tmp_path_retention_policy=failed -p no:cacheprovider --tb=short --durations=20 -n 4 --dist worksteal '--junitxml=<records>/review-suite.xml' --ignore=tests/test_runtime_reliability_installation.py --ignore=tests/test_runtime_reliability_review_context.py (isolated mirror, exit 0, review-suite.log)`
- `python -B - < translated-command-encodings.py (isolated mirror, exit 0, translated-command-encodings.log)`
- `python -B - < uncommitted-proof-and-scope.py (isolated mirror, exit 0, uncommitted-proof-and-scope.log)`

#### Coverage Gaps

G-001. Native Windows and PowerShell were unavailable. macOS provided the filesystem and Git checks. Platform-specific substitutes covered mount handling and byte conversion. This limits platform evidence without blocking the required local checks.

G-002. The incremental baseline was ineligible because the review standard changed. A complete review replaced reuse of prior coverage.

#### Round 15 evidence and treatment

[Event 29](implementation.md#event-29) records the caller’s checks and disposition.
