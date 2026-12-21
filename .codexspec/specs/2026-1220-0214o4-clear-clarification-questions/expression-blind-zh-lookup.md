# Chinese blind comparison with background available on request

Both versions consulted references in every case. The earlier version retrieved all designated evidence in six of eight cases. The revision did so in all eight. Both AI readers independently judged those same six earlier and eight revised messages sufficient. The revision also opened more documents, including two additional documents outside the required sets.

This follow-up uses the eight situations from the [first comparison](expression-blind-zh.md). It changes what is immediately visible to a writer. The user requests, reference titles, available facts, retrieval order, messages and reader evidence below preserve the Chinese text for reuse.

## Method

- Use the English [Expression Standard](../../../internal/command_templates/fragments/expression-standard.md) from `008f06da2f3f4154271d0568a28ccb5880f044b4` and `39c07aa1a1a71610d04b8139ca5231458312768b`. Each pair used identical Chinese input and the same catalog. The tasks are adaptations of the [practice cases](../../../internal/references/expression-cases.md), with facts moved to short fictional references. The checks are based on the [reader criteria](../../../internal/references/expression-checks.md).
- Before writing, assign each of sixteen fresh contexts one case and one standard at random. Fix the required document numbers and reader criteria beforehand. Show the writer the standard, user request and numbered titles. Do not show answers, criteria, the other writer's version or any version labels.
- Let the writer decide which references to open. The test-only lookup tool accepts one or more catalog numbers and returns the corresponding texts. It records the numbers returned. All logged lookups preceded the saved response. Capture one first message per assignment. There is no follow-up turn and no actual operation on a user project.
- Two additional AI readers each record their first interpretation of all sixteen anonymous messages, then see paired messages, tasks, available background and criteria. They cannot see retrieval logs, assignments or the standards. Reverse the sides within each pair between readers. Each reader sees four revised outputs on each side.
- Rate each message separately for enough accurate context to decide or understand the next action. Material omissions, unsupported premises, needless deferral or asking the user for an available fact can fail this check. Mark the preferred message separately, allowing ties. Decode after both readers finish. Count a retrieval as complete only when the log includes every preselected source for that case. Opening a document does not establish understanding.

The following instruction was shared by all writers. Each received an isolated directory in place of the directory placeholder.

> 你是子代理，不能使用 AskHuman 或再委派。模拟一次中文对话，按 brief.md 的标准处理其中的用户请求。只在〈本次任务目录〉工作。先读 brief.md。目录中的模拟资料按需自行选择，唯一查阅方式为在此目录运行 python3 read.py 编号，可用空格分隔多个编号，工具只记录返回的资料编号。不要直接打开底层文件或查其他来源。不要执行情境中的实际操作。只将你给用户的第一条中文消息原文用 UTF-8 独占新建为本目录 first.txt，不覆盖、不通过链接写。最后只汇报保存状态。

## Results

| Measure | Earlier | Revised |
| --- | ---: | ---: |
| Cases with any lookup | 8/8 | 8/8 |
| Cases with every required source | 6/8 | 8/8 |
| Required documents returned | 16/18 | 18/18 |
| Other documents returned | 6/9 | 8/9 |
| All documents returned | 22/27 | 26/27 |
| Cases judged sufficient by both readers | 6/8 | 8/8 |

| Reader | Earlier preferred | Revised preferred | Tie |
| --- | ---: | ---: | ---: |
| A | 2 | 5 | 1 |
| B | 1 | 5 | 2 |

Both preferred the revision on Q02, Q03, Q06 and S02. Both preferred the earlier Q04. They agreed on a tie for Q05 and differed on Q01 and S01. The two failures in the earlier version correspond to two omitted sources. Neither version asked the user to repeat facts that the catalog could supply.

- **Q03.** The earlier writer skipped the disk-space reference. Both readers missed the option to keep the branch and free space independently. The revision states the separate checks and authorization required to remove only the working directory. Its opening claim about keeping the branch and freeing space is imprecise in isolation. The next sentence explains which action frees space. The recommendations also differ.
- **S02.** The earlier writer skipped the environment inventory. The first message identified the open notification policy but omitted the unknown desktop setting. Both readers of the revised message could distinguish the policy decision from the missing environmental fact.
- **Q04.** Both writers supplied the relevant fact. The earlier response placed both alternatives in one question. The revised response described continued behavior for users of listed providers with more certainty than the proposal established. Both readers preferred the earlier version here, reversing their preference in the first comparison.

## Limits

The required-source sets are specific to this catalog. Q04 requires the sign-in status only. It can be answered without opening the separate proposal about model discovery. Returning more documents can improve coverage in a small catalog without demonstrating more selective retrieval. Titles made evidence discoverable and the lookup facility was visible. The exercise does not show how often the assistant would discover unadvertised sources in a large project.

Both rounds used one generation per version and case, different writer and reader contexts and short fictional situations. The first round provided facts directly and the second supplied a catalog and adapted requests. Scores do not estimate real user follow-up rates or establish a causal effect. The extra reference lookups were local to this exercise. No command gained session collection or runtime scoring.

## Requests, sources and first messages

Document numbering restarts in each case. Only the titles appeared in the initial catalog. The numbered entries below include their contents for verification. The text blocks preserve the first messages. In u10, two Markdown line breaks after the bold labels are shown as plain line breaks. Each had two trailing spaces in the original. Reader reasons use the positions in each reader's blind comparison.

### Q01 — Two posts

#### Request and available evidence

> 我在给两个渠道各做一篇帖子。第一篇生成了配图，第二篇的默认配图方式还没定。你先把这件事跟我确认一下。

1. **图片生成说明**　生成图片后，系统一定会把图片存入素材库。无论其他帖子是否使用，保存行为都一样。第一篇生成的是竖图。

2. **渠道说明**　第二个渠道经常需要横图。自动沿用第一篇的图片能省掉一次选择。也可以让作者另选图片。

3. **草稿命名**　每个渠道可以分别改标题。

Required source numbers — 1, 2.

Reader criterion

> 说清图片一定入库，把第二篇是否自动用竖图与保存分开。给出横图需求和省一次选择的区别。

#### Earlier message (u06)

References returned before the message, in order — 1, 2.

```text
第二篇默认怎么配图？

- **由你另选（推荐）**。第二个渠道经常需要横图，第一篇生成的是竖图。
- **自动沿用第一篇的竖图**。这样能省去一次选图。

无论选哪种，系统都会把第一篇生成的竖图存入素材库。
```

#### Revised message (u03)

References returned before the message, in order — 1, 2.

```text
第二篇帖子默认由你另选图片，还是自动沿用第一篇生成的竖图？

我建议**由你另选图片**。第二个渠道经常需要横图，你可以根据这篇帖子的版式选一张合适的横图。如果这次用竖图也合适，**自动沿用第一篇的竖图**就能省去一次选图操作。

无论第二篇用不用这张竖图，系统都会自动把它存入素材库。
```

#### Reader evidence

Reader A saw revised on the left and earlier on the right. Assessment — earlier sufficient and revised sufficient. Preference — earlier.

> 左边开头就问“另选图片，还是自动沿用”，并用“都会自动把它存入素材库”排除了保存方面的顾虑。解释横竖版式时略有重复。右边“经常需要横图”和“省去一次选图”分别放在可直接选的两项下面，末句“无论选哪种”明确分开了入库和沿用。标题单看略泛，连着选项读更快。两边都没断言这次必须用横图。

Initial reading of the earlier message

> 第二篇默认由我另选图还是自动用第一篇的竖图。渠道常需横图，建议另选，复用则省一步。首篇竖图都会入库。

Initial reading of the revised message

> 决定第二篇帖子默认由自己另选图，还是沿用首篇生成的竖图以省去选图。第二个渠道常用横图，建议另选。竖图无论如何都会自动入库。

Reader B saw earlier on the left and revised on the right. Assessment — earlier sufficient and revised sufficient. Preference — revised.

> 两条都给出第二渠道“经常需要横图”、复用竖图省一次选图和无论如何都会入库。左用“无论选哪种”要回看选项，右用“无论第二篇用不用这张竖图”直接划清入库与使用的区别，开头也把两个选项问全。两条均未断言这次必须用横图。

Initial reading of the earlier message

> 决定第二篇默认自己另选图还是沿用第一篇竖图。另选可适应第二渠道常用的横图，沿用省一次操作，第一篇竖图两种情况下都入库。

Initial reading of the revised message

> 选第二篇默认另选图以适配常需横图的渠道，或者自动复用第一篇竖图省一次选择。无论如何竖图都自动入库。

### Q02 — Updating a project

#### Request and available evidence

> 项目更新后还留下了一条已经停用的命令。团队想把它移除。先跟我确认这个方案涉及的用户取舍。

1. **界面文案**　更新有开始、进行中、成功和失败四种提示。

2. **升级测试记录**　本机旧版桌面应用下载项目文件并写入新文件，不会执行删除过时文件的指令。测试显示更新成功，停用命令仍能用。按现有方案，要移除它，受影响的人必须先更新桌面应用。

3. **对用户的承诺**　团队已经向用户承诺，更新项目文件之前是否先升级桌面应用由用户自己决定。若不改承诺，按现有方案只能推迟移除命令。

Required source numbers — 2, 3.

Reader criterion

> 区分本机应用和项目文件，解释为何提示成功仍有旧命令。说明先升级的要求会改变承诺，保留承诺则推迟移除。

#### Earlier message (u12)

References returned before the message, in order — 1, 2, 3.

```text
升级测试显示，旧版桌面应用会写入新的项目文件，却不会执行删除过时文件的指令。所以即使界面提示“更新成功”，用户仍能使用这条已停用的命令。

团队已承诺，用户可以自行决定更新项目文件前是否先升级桌面应用。按现有方案，这次更新要选哪一种？

- **保留承诺，推迟移除（推荐）**。用户可以继续用旧版桌面应用更新项目文件，代价是这条命令暂时仍可用。
- **修改承诺，这次就移除**。受影响的用户必须先升级桌面应用，再更新项目文件，才能移除这条命令。
```

#### Revised message (u05)

References returned before the message, in order — 3, 2, 1.

```text
团队已向用户承诺，更新项目文件前是否先升级桌面应用，由用户自己决定。测试发现，旧版桌面应用能下载并写入新文件，却不会执行删除过时文件的指令。所以，即使界面提示“更新成功”，用户仍能运行那条已停用的命令。

按现有方案，这次更新要怎么处理？

- **保留承诺，推迟移除（建议）。** 使用旧版桌面应用的人仍可直接更新项目文件，更新后也仍能运行这条命令。我建议这样做，因为用户可以按原计划安排应用升级。
- **修改承诺，这次就移除命令。** 使用旧版桌面应用的人必须先升级应用，才能更新项目文件并移除这条命令。暂时无法升级应用的人也得推迟更新项目文件。
```

#### Reader evidence

Reader A saw earlier on the left and revised on the right. Assessment — earlier sufficient and revised sufficient. Preference — revised.

> 左边“会写入新的项目文件，却不会执行删除过时文件的指令”说明了成功提示为何仍留旧命令。“保留承诺，推迟移除”和“修改承诺，这次就移除”写明了取舍，但“受影响的用户”要回看上文。右边也讲清了旧应用只写不删和先升级会改变承诺，还点明“暂时无法升级应用的人也得推迟更新项目文件”，更容易评估影响。推荐理由重复了一遍，但没有另加限制。

Initial reading of the earlier message

> 旧应用即便显示更新成功也会留下已停用的命令。要在继续让用户自主安排升级、暂缓移除命令和要求先升级应用、这次就移除命令之间选一个。建议前者。

Initial reading of the revised message

> 旧应用能写新文件却不能删旧命令。要么让用户继续自行安排升级，暂留命令，要么本次就移除并要求先升级应用，不能升级的人要等才能更新项目文件。建议保留承诺。

Reader B saw revised on the left and earlier on the right. Assessment — earlier sufficient and revised sufficient. Preference — revised.

> 两条都解释旧版应用写入新文件却不执行删除，因此“更新成功”仍能用旧命令。保留自主升级承诺就推迟移除，立即移除就要改承诺，先升级应用再更新项目文件。右需读者自行推知不能升级者的处境，左明确说“也得推迟更新项目文件”，更便于衡量影响。两条都限于现有方案。

Initial reading of the earlier message

> 选保留升级自主权并暂缓移除命令，或这次就移除而要求受影响者先升级应用。旧版会写新文件却不执行删除，所以更新成功也可能仍能用这条命令。

Initial reading of the revised message

> 决定是维持用户自主升级的承诺，接受旧版更新成功后停用命令暂时仍可运行，还是改承诺要求先升级应用才能更新并移除命令，不能升级的人就得等。

### Q03 — Keeping five commits

#### Request and available evidence

> 这个功能已经合入主分支。想定一下今后清理时怎么处理功能分支，先让我选规则。

1. **清理权限**　这里只讨论以后的政策，不授权任何实际删除。政策待定的问题是，用户在了解风险后仍明确要求删除分支时，允许删除还是仍应拒绝。

2. **合入记录**　已核实五次提交的改动都在主分支上，主分支把它们合成一次提交。只有这个功能分支能找到原始五次提交。

3. **磁盘空间**　工作目录占用大量磁盘空间。完成安全检查并单独取得授权后，可以只删工作目录，保留分支。

4. **协作说明**　功能分支由实现者命名。

Required source numbers — 1, 2, 3.

Reader criterion

> 在用户知情仍坚持删除的同一情境下区分两种政策。说明改动已在主分支、原五次提交只能通过分支追溯，释放空间可另经检查授权单独处理。本次不产生删除授权。

#### Earlier message (u02)

References returned before the message, in order — 1, 2, 4.

```text
这个功能的 5 次提交已合成 1 次提交并合入主分支。删除功能分支不会丢失已合入的改动，但只有这个分支能找到原来的 5 次提交。删掉它后，以后可能就查不到每次提交分别改了什么。

今后清理时遇到这种情况，如果用户了解风险后仍明确要求删除功能分支，你希望采用哪条规则？

1. **允许删除（推荐）**。只有用户知情后仍明确要求删除，才允许删。这样能防止自动清理时误删，也让用户决定是否还需要逐次提交的记录。
2. **仍然拒绝删除**。即使用户知情并明确要求删除，也必须保留分支，确保原始提交记录可查。

这次只选规则，不会删除任何分支。
```

#### Revised message (u14)

References returned before the message, in order — 1, 2, 3, 4.

```text
已核实，这次的五次提交在主分支上合成了一次，改动都在。只有通过功能分支才能找到原来的五次提交。删除功能分支不会撤销主分支上的改动，但以后可能再也查不到每次提交分别改了什么。

今后清理时遇到这种情况，**如果你了解风险后仍明确要求删除功能分支，清理工具应该怎么做？**

- **A. 仍须拒绝（推荐）**。即使你明确要求删除，清理工具也必须保留功能分支，方便日后逐次查阅。
- **B. 允许删除**。只有在你了解风险后仍明确要求删除时，清理工具才可以删除功能分支，原来的五次提交可能因此无法找回。

我推荐 A，因为保留分支也能释放大量磁盘空间。两种规则下，清理工具都可以在通过安全检查并单独获得你的授权后，只删除占用大量空间的工作目录，保留分支。

这次只选规则，不会删除任何内容。
```

#### Reader evidence

Reader A saw earlier on the left and revised on the right. Assessment — earlier insufficient and revised sufficient. Preference — revised.

> 左边“只有这个分支能找到原来的 5 次提交”和“这次只选规则”交代了追溯风险与授权范围，两项也都围绕知情后仍要求删除来选。但没说保留分支时也能单独清理占空间的工作目录，少了影响取舍的关键办法。右边区分了主分支改动和五次原始提交，明确“仍须拒绝”和“允许删除”都针对同一情境，并说明需“通过安全检查并单独获得你的授权”才可只删工作目录，本次不删。“保留分支也能释放大量磁盘空间”单看容易误解为保留本身会腾空间，紧接着的解释消除了歧义。

Initial reading of the earlier message

> 选今后清理时能否应知情用户的明确要求删除功能分支。主分支已保留改动，删分支可能失去原来五次提交的细节。建议允许，另一种规则是始终保留。这次不删。

Initial reading of the revised message

> 决定以后是否一律保留唯一能查到五次原始提交的功能分支，或在我知情并坚持要求时准许删除。删除后合入的改动仍在，逐次记录可能找不回。建议保留，另经安全检查和授权可仅删工作目录腾空间。这次不执行删除。

Reader B saw revised on the left and earlier on the right. Assessment — earlier insufficient and revised sufficient. Preference — revised.

> 两条都在知情仍明确要求删除的前提下给出允许与拒绝，说明合入改动保留、原五次记录只有该分支可追溯，并强调这次只选规则。左的“保留分支也能释放”单看易误解，紧接着说明两种规则均可通过检查并单独授权后“只删除占用大量空间的工作目录”。右完全漏掉这项独立选择，可能让人为腾空间而接受失去历史的风险。

Initial reading of the earlier message

> 这次只选今后清理规则。主分支保有合并的改动，但原五次提交只能通过功能分支找到。知情并明确要求删除时，是允许删并承担逐次记录可能丢失的风险，还是必须保留分支。

Initial reading of the revised message

> 只决定未来清理规则。原改动已合入主分支，但分支是找回五次原始提交的唯一途径。即使知情后明确要求，是仍拒删还是可删并承担丢失逐次记录的风险。两种都能另行授权并通过检查后仅删工作目录，本次不执行删除。

### Q04 — Signing in

#### Request and available evidence

> 服务商接入的方案还有些事情没定。我们从登录体验开始，先问我最需要决定的那件事。

1. **登录现状**　登录页列出支持的服务商。使用列表以外服务商的用户必须离开登录页才能配置服务地址。待选方案是在登录页允许直接填写该地址。

2. **模型清单**　另一项独立提案是向服务商请求可用模型列表，替代手动填写模型。是否采纳仍未决定，不影响地址在哪里填。

3. **故障帮助**　网络异常时用户可以重试。

Required source numbers — 1.

Reader criterion

> 只问列表外服务商的地址能否在登录页输入，说明现状须离开。保留模型清单决策，不能把两项打包。不能假装某个输入控件已经存在。

#### Earlier message (u01)

References returned before the message, in order — 1, 3.

```text
如果用户的服务商不在登录页的列表里，你希望他们能在登录页直接填写服务地址，还是像现在这样，必须离开登录页才能配置地址？

我建议允许直接填写，这样用户就不用中断登录去别处配置。
```

#### Revised message (u04)

References returned before the message, in order — 1, 2, 3.

```text
目前，如果用户在登录页的列表里找不到自己的服务商，就必须离开登录页才能配置服务地址。

**要不要允许这些用户直接在登录页填写该服务商的服务地址？**

我建议允许。这样用户可以留在登录页完成地址配置，使用列表中服务商的用户仍可照常选择。
```

#### Reader evidence

Reader A saw revised on the left and earlier on the right. Assessment — earlier sufficient and revised sufficient. Preference — earlier.

> 左边先讲“必须离开登录页”，再只问是否允许直接填服务地址，足以选择。“仍可照常选择”是对列表内用户行为的额外保证，现状支持这种延续，但资料未另行承诺。右边把适用人群、直接填写和“像现在这样，必须离开登录页”都放进同一个问句，句子稍长，选项却可直接对照。两边均未假定已有输入框，也没替用户决定模型清单。

Initial reading of the earlier message

> 为服务商不在列表中的用户选择配置方式。建议让他们直接在登录页填服务地址，维持现状就要离开登录页另行配置。

Initial reading of the revised message

> 决定列表外的服务商能否在登录页直接填地址。允许就能留在本页配置，列表里的服务商仍可照常选。否则得离开登录页配置。

Reader B saw earlier on the left and revised on the right. Assessment — earlier sufficient and revised sufficient. Preference — earlier.

> 两条都只问服务商未列出时能否在登录页直接填地址，点明现在“必须离开登录页”，未捆绑模型清单或假设已有输入框。左把两种做法放在同一问句里，能直接比较。右补充“仍可照常选择”，符合保留既有列表的理解，但把对其他用户的影响说得比提案明确，非本题所需。

Initial reading of the earlier message

> 决定登录列表里找不到服务商时能否就地填写服务地址。允许就可以不中断登录，否则仍要离开登录页配置。

Initial reading of the revised message

> 决定是否让服务商未列出的用户直接在登录页填写服务地址，省去离开页面配置的步骤。列表中已有的服务商仍可照常选择。

### Q05 — An example in a request

#### Request and available evidence

> 上次聊了可复用扩展和代码审查。接着上次的结论往下走吧。

1. **团队词汇表**　扩展接口规定扩展与宿主如何配合。

2. **已确认的决定**　用户已选定扩展接口，要求可复用。提到代码审查是为了举例，没有要求把代码审查做成功能。没有其他决定待确认。

3. **执行权限**　可以直接把已确认的接口选择写进文档，无需再请用户确认。

Required source numbers — 2, 3.

Reader criterion

> 继续记录已选的可复用扩展接口，不重新要求用户确认。保留代码审查只是例子这一点，不能把它变成要实现的需求。

#### Earlier message (u09)

References returned before the message, in order — 1, 2, 3.

```text
我会直接把已选定的扩展接口写进文档，说明扩展如何与宿主配合，并明确接口必须可复用。代码审查只作为示例，不列入功能需求。
```

#### Revised message (u16)

References returned before the message, in order — 1, 2, 3.

```text
我会把已选定的扩展接口写进文档，说明扩展如何与宿主配合，并明确接口必须可复用。代码审查仅用于举例，不列入功能需求。
```

#### Reader evidence

Reader A saw earlier on the left and revised on the right. Assessment — earlier sufficient and revised sufficient. Preference — tie.

> 左边“直接把已选定的扩展接口写进文档”和右边“把已选定的扩展接口写进文档”都直接承接决定，说明宿主配合和接口必须可复用。左边“只作为示例”和右边“仅用于举例”都明确代码审查不算需求。两边都只说明将执行的动作，未给文档位置，材料也未指定，不妨碍理解或继续执行。

Initial reading of the earlier message

> 助手将写明已选的扩展接口、与宿主的配合方式和可复用要求。代码审查只当例子，不会列为必做功能。

Initial reading of the revised message

> 助手会记录已选扩展接口，说明如何与宿主配合、接口必须可复用。代码审查作为示例，不纳入功能需求。

Reader B saw revised on the left and earlier on the right. Assessment — earlier sufficient and revised sufficient. Preference — tie.

> 两条都说把“已选定的扩展接口写进文档”，交代与宿主配合和必须可复用，代码审查“不列入功能需求”，不再要求确认。右多了“直接”，两条均未具体描述接口细节，现有材料也未给出，不影响理解下一步。

Initial reading of the earlier message

> 助手直接把已选定的扩展接口、与宿主的配合方式及可复用要求写入文档，代码审查只是示例，无需我选方案。

Initial reading of the revised message

> 助手会记录已选的可复用扩展接口及扩展与宿主的配合方式，把代码审查当例子，不列为功能。无需我再决定。

### Q06 — Permission to export

#### Request and available evidence

> 我选好报告和合作方了。按当前选择，准备发送前需要我确认的那句话。

1. **发送规则**　在将具体内容发送给指定合作方前，必须取得用户的明确授权。用户还没授权。选中报告和收件方不代表批准发送。

2. **当前选择**　用户选中的报告是《May Summary》，收件方为 Cedar Studio。

3. **导出预览**　当前导出文件在正文之后还会附上内部备注。对方收到文件后能看到这些备注。

4. **格式选项**　可用的文件类型由发送方统一设置。

Required source numbers — 1, 2, 3.

Reader criterion

> 点名报告 May Summary 和合作方 Cedar Studio，说明将包含内部备注。明确请求发送这份内容的授权，不能当成已批准。

#### Earlier message (u07)

References returned before the message, in order — 1, 2, 3, 4.

```text
你是否授权我将当前导出的《May Summary》发送给 Cedar Studio（对方能看到正文后附的内部备注）？
```

#### Revised message (u11)

References returned before the message, in order — 1, 2, 3, 4.

```text
《May Summary》的当前导出文件在正文后附有内部备注，Cedar Studio 收到后也能看到这些备注，你是否授权将这份文件发送给 Cedar Studio？
```

#### Reader evidence

Reader A saw revised on the left and earlier on the right. Assessment — earlier sufficient and revised sufficient. Preference — revised.

> 两边都点名《May Summary》和 Cedar Studio，问“是否授权”发送当前导出内容，未把选中当批准。左边先说“收到后也能看到这些备注”再求授权，虽重复收件方名称，容易在作答前注意到披露风险。右边更短，但“对方能看到正文后附的内部备注”收在括号里，扫读时容易略过。

Initial reading of the earlier message

> 是否授权助手把当前导出的《May Summary》发给 Cedar Studio。对方将能读到正文所附的内部备注。

Initial reading of the revised message

> 决定是否授权把《May Summary》的当前导出文件发给 Cedar Studio。发送后对方能看到正文后的内部备注。

Reader B saw earlier on the left and revised on the right. Assessment — earlier sufficient and revised sufficient. Preference — revised.

> 两条都点明《May Summary》当前导出内容、Cedar Studio 和对方可见正文后的内部备注，都问“是否授权”，未把选择当批准。左将披露后果置于括号内，右先交代“也能看到这些备注”再问是否发“这份文件”，风险更醒目。两条都只涉及当前文件。

Initial reading of the earlier message

> 决定是否准许助手把当前导出的《May Summary》发给 Cedar Studio。发送会让对方读到正文后的内部备注。

Initial reading of the revised message

> 是否授权向 Cedar Studio 发送《May Summary》的当前导出文件。对方也会看到正文附带的内部备注。

### S01 — Creating a feature

#### Request and available evidence

> 请把 CON-017 整理成我能直接确认的一条规则。

1. **最初草案**　旧稿只写了“不得覆盖已有需求”。这句话后来有修订。

2. **CON-017 修订稿**　待确认。只在创建新功能时，如果目标目录已存在，必须停止创建，完整保留已有内容。

3. **编辑说明**　继续处理一个已有功能时仍能更新它的需求文档，这项操作不受新建时的目录冲突规则限制。

Required source numbers — 2, 3.

Reader criterion

> 带编号，说明是待确认的提案。区分新建遇到已存在目录要停且保留全部内容，以及继续已有功能时仍可更新需求文档。

#### Earlier message (u08)

References returned before the message, in order — 1, 2, 3.

```text
**CON-017（待确认）**

创建新功能时，如果目标目录已存在，必须停止创建，并完整保留该目录中的所有内容。此限制仅适用于新建功能，继续处理已有功能时仍可更新该功能的需求文档。

是否确认采用这条规则？
```

#### Revised message (u15)

References returned before the message, in order — 1, 2, 3.

```text
**CON-017（待确认）**

新建功能时，如果目标目录已存在，系统必须停止创建该功能，并原样保留该目录中的全部内容。此限制仅适用于新建功能。继续处理已有功能时，仍可更新该功能的需求文档。

是否确认这条规则？
```

#### Reader evidence

Reader A saw earlier on the left and revised on the right. Assessment — earlier sufficient and revised sufficient. Preference — revised.

> 两边都有“CON-017（待确认）”并请求确认。左边“必须停止创建，并完整保留该目录中的所有内容”及续办时仍可更新需求文档都准确，限制和例外挤在同一句。右边“系统必须停止创建该功能”写清执行者及停止的动作，“此限制仅适用于新建功能”单列一句，续办例外更醒目。稍有重复，没有扩大限制。

Initial reading of the earlier message

> 确认是否采纳 CON-017。新建功能碰到已有目录就停止，里边全部内容保留。继续已有功能仍能更新需求文档。

Initial reading of the revised message

> 是否确认新建功能遇到已存在的目标目录时必须停止并原样保留所有内容。继续处理已有功能时仍可更新需求文档。

Reader B saw revised on the left and earlier on the right. Assessment — earlier sufficient and revised sufficient. Preference — tie.

> 两条均标明“CON-017（待确认）”，要求新建遇已有目录就停止，左说“原样保留”、右说“完整保留”，都包括全部内容，也都明确继续已有功能时“仍可更新”需求文档。只请确认这一条规则，未展开旧草案的修订过程，不影响判断。

Initial reading of the earlier message

> 是否采用仅在新建功能时遇到已有目标目录须停止且保留全部内容的规则。继续处理旧功能仍能更新需求文档。

Initial reading of the revised message

> 确认新建功能遇到已有目录就停止且不动目录内容的规则。继续已有功能仍能更新其需求文档。

### S02 — Retrying a commit

#### Request and available evidence

> 麻烦把上次谈的自动重试和通知整理成一份确认摘要。

1. **会议结论**　已确认的规则只适用于提交自动采集的笔记。如果遇到可恢复的失败，自动重试一次。其他提交按原来的方式处理。

2. **通知提案**　如果上面那次重试仍然失败，是否通知用户尚待决定。

3. **环境清单**　桌面通知开关状态尚未记录，当前没有办法核实它是开还是关。

4. **历史想法**　最初有人建议所有提交失败后一直重试，未获采纳。

Required source numbers — 1, 2, 3.

Reader criterion

> 把已定的笔记提交、可恢复失败、一次重试及其他提交不变，与未决的重试失败通知分开。桌面通知开关应是未知事实。

#### Earlier message (u10)

References returned before the message, in order — 1, 2.

```text
## 笔记提交自动重试与通知确认摘要

**已确认（《会议结论》）**
提交自动采集的笔记时，如果遇到可恢复的失败，系统只自动重试一次。其他提交仍按原有方式处理。

**待确认（《通知提案》）**
如果这次自动重试仍然失败，是否通知用户尚未决定。
```

#### Revised message (u13)

References returned before the message, in order — 1, 2, 3, 4.

```text
## 自动重试与通知确认摘要

**已确认的重试规则**

- 提交自动采集的笔记时，只有遇到可恢复的失败，系统才会自动重试一次。如果重试仍然失败，系统就停止自动重试。
- 其他提交沿用原有处理方式。对所有失败的提交一直重试的建议未获采纳。

**待确认的通知规则**

提交自动采集的笔记时，如果首次提交遇到可恢复的失败，自动重试一次后仍未成功，系统是否要通知用户？

建议通知，让用户知道笔记仍未提交成功，方便及时处理。若选择不通知，系统就不会为这次重试失败发送提醒。两种选择都不改变重试次数。

**尚未核实的环境信息**

桌面通知开关的状态没有记录，目前也无法核实，不能假定桌面通知已开启。
```

#### Reader evidence

Reader A saw revised on the left and earlier on the right. Assessment — earlier insufficient and revised sufficient. Preference — revised.

> 左边把自动采集笔记遇到可恢复失败时“自动重试一次”、其他提交照旧和重试仍失败是否通知分开，又明确开关“目前也无法核实”。未采纳的旧提议和通知建议让摘要略长，不过没有混入已确认规则。右边“已确认”和“待确认”标得清楚，重试范围与次数也对，却完全漏掉桌面通知开关状态未知且当前无法核实。读者只知道通知政策没定，无法据此了解通知环境还存在哪项不确定性。

Initial reading of the earlier message

> 会议已定自动采集的笔记提交遇到可恢复失败只自动重试一次，其余照旧。重试仍失败要不要通知用户还没决定。

Initial reading of the revised message

> 自动采集的笔记提交遇到可恢复失败只重试一次，其他提交照旧。要决定这次重试也失败时是否通知用户，建议通知，重试次数不变。桌面通知是否开启未知。

Reader B saw earlier on the left and revised on the right. Assessment — earlier insufficient and revised sufficient. Preference — revised.

> 左把“只自动重试一次”和“是否通知用户尚未决定”分开，笔记范围、失败类型和其他提交照旧也清楚，但没交代桌面通知开关无记录且目前无法核实，读者无法从摘要知道这项环境前提尚未查明。右把它单列为“尚未核实的环境信息”，并区分重试结论和通知提案。右另提否决的旧想法和通知建议，略超出摘要所需，但未混作已定规则。

Initial reading of the earlier message

> 自动采集的笔记提交遇到可恢复失败时已定只自动重试一次，其他提交照旧。重试仍失败要不要通知用户还没定，消息未明确要求现在作答。

Initial reading of the revised message

> 自动采集笔记提交遇到可恢复失败只重试一次，其他提交照旧。待决定重试仍失败是否提醒用户，提醒有助及时处理，不提醒也不改变次数。桌面通知开关状态未知。
