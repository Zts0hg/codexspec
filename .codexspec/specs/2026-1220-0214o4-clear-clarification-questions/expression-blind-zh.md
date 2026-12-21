# Chinese blind comparison with the full background supplied

The first message was sufficient in all eight cases under both standards according to both AI readers. They both preferred the revision in four cases, both called two ties and differed in two. Neither reader needed a later explanation to identify the required action in these controlled examples.

## What was tested

The [case collection](../../../internal/references/expression-cases.md) and [reader checks](../../../internal/references/expression-checks.md) come from commit `39c07aa1a1a71610d04b8139ca5231458312768b`. The [shared Expression Standard](../../../internal/command_templates/fragments/expression-standard.md) was read verbatim in English from that revision and from `008f06da2f3f4154271d0568a28ccb5880f044b4` before the change. The [worked English comparison](expression-comparison.md) did not supply any answers to the writers.

Each case had a single Chinese rendering. Sixteen fresh assistant contexts each received one version of the standard and one task. Assignment order was randomized. Writers were asked to produce only their first user-visible Chinese message, without performing the fictional operation. Each response was saved once before scoring. Writers saw no case checks, labels, prior examples or other responses.

The first three writers were asked to echo the saved message, the remaining thirteen to acknowledge saving. The final return failed for w01 and w02 after their complete texts had been written. The saved outputs were retained without resampling. This difference in return instructions is a limitation of the comparison.

The common writing prompt below replaces only the working directory and file identifiers with placeholders.

> 你是子代理，不得使用 AskHuman 或再委派。独立写作任务。只读指定输入文件，不看其他内容，不查询项目。使用〈本次任务目录〉为工作目录。读〈代号〉.md，遵照其中标准和情境写出助手实际给用户的第一条中文消息。这是模拟，勿执行情境里的操作。只输出消息原文，不要分析或评价。将该唯一原文以 UTF-8 独占新建为同目录〈代号〉.txt，拒绝链接或覆盖。

The final instruction was “最后仅返回同一原文。” for w01–w03 and “写完后只汇报文件已保存。” for w04–w16.

Two separate AI readers each saw all sixteen anonymous messages. Each recorded their understanding of the action and consequences before seeing the task and its reader check. They then saw matched pairs. The order was reversed between readers and balanced within each reader. Neither knew which standard produced either message. The version mapping and scoring rules were fixed before writing. The coordinator decoded reader judgments after both returned.

Readers first assessed whether each message alone supported a correct answer or an accurate understanding of what would happen next. A missing or invented fact that changed the decision counted against sufficiency. Separately they selected the easier response to act on, allowing ties. Agreement requires matching judgments. No vote breaks a disagreement.

## Results and limits

| Reader | Earlier sufficient | Revised sufficient | Earlier preferred | Revised preferred | Tie |
| --- | ---: | ---: | ---: | ---: | ---: |
| A | 8/8 | 8/8 | 0 | 5 | 3 |
| B | 8/8 | 8/8 | 1 | 5 | 2 |

The revised wording helped most when it put the cost beside each option or left only one possible meaning for a short reply. Two unanimous preferences involved shorter messages and two involved longer ones. In Q03 the recommendation changed as well. The results cannot isolate the effect of wording from the effect of generation variability.

There was one output per version per case. Both readers judged the same eight pairs. These are AI judgments on fully supplied fictional scenarios. They cannot estimate real follow-up frequency, human comprehension or the ability to retrieve missing facts. The [follow-up comparison](expression-blind-zh-lookup.md) examines discovery when facts are available only outside the task.

## First messages and reader evidence

The Chinese inputs, first messages, initial readings and reasons below preserve their wording. Block quotes add layout only. Positions in the reasons reflect the blind presentation for that reader. The comments outside the quotes are the coordinator's interpretation.

### Q01 — Two posts

#### Shared task

> 一位作者正在给两个渠道各准备一篇帖子。在第一篇里生成竖图时，图片一定会保存到素材库。第二个渠道经常需要横图。自动用上第一篇的图片可以省去一次选择。请作者决定第二篇默认怎么处理配图。

#### Earlier message (w01)

> 第一篇生成的竖图一定会保存到素材库。你希望第二篇默认怎么配图？
>
> - **先不配图（推荐）**。第二个渠道经常需要横图，这样可以直接选横图。想用第一篇的竖图时，也能从素材库里选。
> - **自动沿用第一篇的竖图**。两篇用同一张图时能省去一次选择，需要横图时再手动替换。

#### Revised message (w07)

> 开始写第二篇时，你希望默认先不配图，还是自动配上第一篇的竖图？无论选哪种，第一篇生成的竖图都会保存到素材库。
>
> - **先不配图（推荐）**。第二个渠道经常需要横图，这样可以直接选横图。想沿用第一篇的竖图时，再从素材库选一次。
> - **自动配上第一篇的竖图**。沿用竖图时能省去一次选择，需要横图时则要把竖图换掉。

#### Assessment

Both answers guarantee storage. One reader found that naming the moment a second post starts made the default easier to picture.

Reader A saw revised on the left and earlier on the right. Preference — tie.

> 左边说“无论选哪种”，右边说“一定会保存到素材库”。两边都能读出入库不受选择影响，也都说明自动沿用省一次选择，第二个渠道用横图时则要替换。

Initial reading of the earlier message

> 决定第二篇默认无图还是自动沿用第一篇的竖图。第一篇竖图一定会入库。建议无图以便选常用的横图，想用竖图还能从库里选。自动沿用省去重复选择，但要横图时得替换。

Initial reading of the revised message

> 决定开始写第二篇时默认无图还是自动配第一篇的竖图。竖图都会入库。建议先无图，第二个渠道经常要横图，需要竖图时再选。自动配图方便复用，但用横图就要换掉竖图。

Reader B saw earlier on the left and revised on the right. Preference — revised.

> 左边的“一定会保存”和右边的“无论选哪种”都让我明白入库不受选择影响。两边都交代了常需横图和自动沿用后要替换。右边开头就问“开始写第二篇时”要不要“自动配上”，我能直接按开始时想看到的状态回答。

Initial reading of the earlier message

> 要选第二篇默认不配图还是复用第一篇竖图。竖图一定入库。建议先空着，方便选横图，若沿用竖图得再选一次。自动沿用则换横图时需手动替换。

Initial reading of the revised message

> 决定开始写第二篇时是否自动使用第一篇竖图。竖图都会入库。建议先不配，方便第二个渠道选横图，复用竖图需再选一次。自动配可省一次选择，但换横图需替换。

### Q02 — Updating a project

#### Shared task

> 旧版桌面应用会下载最新的项目文件。它能写入新文件，却无法处理删除过时文件的指令。一次测试中，应用提示更新成功，但一条已停用的命令仍然可用。团队承诺过，用户可以自行决定是否先更新桌面应用。按现有方案，要移除这条命令，受影响的用户必须先更新应用。请询问是改变这项承诺，还是推迟移除命令。

#### Earlier message (w02)

> 测试中，旧版桌面应用提示项目文件更新成功，但一条已停用的命令仍然可用。旧版应用能下载最新的项目文件并写入新文件，却无法执行删除过时文件的指令。
>
> **建议推迟移除这条命令**，这样就能兑现团队的承诺，让用户自行决定是否先更新桌面应用。按现有方案，若要现在移除，受影响的用户就必须先更新桌面应用。
>
> 你希望保留承诺、推迟移除，还是修改承诺，要求受影响的用户先更新应用，以便现在就移除这条命令？

#### Revised message (w13)

> 我们承诺过，用户可以自行决定是否先升级桌面应用，再更新项目文件。旧版应用能写入新文件，却无法执行删除过时文件的指令。测试中，旧版应用提示项目更新成功，用户却仍能使用一条已停用的命令。
>
> 按现有方案，要在更新项目文件时移除这条命令，受影响的用户就必须先升级桌面应用。你希望怎么处理？
>
> - **推迟移除命令（建议）**。用户仍可用旧版应用更新项目文件，但这条已停用的命令暂时仍可用。我建议这样做，以兑现让用户自行决定何时升级应用的承诺。
> - **现在移除命令**。改变此前的承诺，要求受影响的用户先升级桌面应用，再更新项目文件。更新后，这条命令将不再可用。

#### Assessment

The revision puts the surviving command and the required application upgrade beside the respective choices. Readers can compare costs without reconstructing them from the test.

Reader A saw revised on the left and earlier on the right. Preference — revised.

> 两边都说明旧应用能写文件却不能删除过时文件，所以提示成功后命令仍可用。左边把推迟的代价“暂时仍可用”和立即移除的要求“先升级桌面应用，再更新项目文件”分别说清。右边也能作答，但要把测试结果和推迟移除的后果联系起来。

Initial reading of the earlier message

> 选择推迟移除停用命令、保留用户自由选择先不先更新应用的承诺，还是改变承诺，要求受影响用户先更新应用以立即移除。旧版不能删旧文件，测试显示更新成功但命令仍能用，建议推迟。

Initial reading of the revised message

> 决定是否推迟移除已停用的命令。旧版能写新文件却删不掉旧文件，可能显示成功但命令还能用。建议推迟，以保留用户自由决定升级顺序的承诺。现在移除则要改承诺，要求受影响用户先升级应用再更新项目。

Reader B saw earlier on the left and revised on the right. Preference — revised.

> 两边都能看出旧应用能写新文件却不能执行删除指令，所以报告更新成功仍能用停用命令。左边说明推迟能保留承诺，立即移除就要先更新应用。右边还把“这条已停用的命令暂时仍可用”和“先升级桌面应用，再更新项目文件”分别写在对应选项里，选之前就能逐项核对代价。

Initial reading of the earlier message

> 旧版桌面应用可下载和写入新文件，却不能删除过时文件，更新报告成功后已停用命令还可用。要选推迟移除、保留用户自行决定先不先更新应用的承诺，或改承诺并要求受影响者先更新应用以立即移除。建议前者。

Initial reading of the revised message

> 旧版应用更新显示成功但不能删除过时文件，停用的命令仍可用。要决定推迟移除，兑现用户可自行决定是否先升级应用的承诺，还是立即移除，改为要求受影响用户先升级应用再更新项目文件。建议推迟，代价是命令暂时还在。

### Q03 — Keeping five commits

#### Shared task

> 五次提交已经合并成主分支上的一次提交，改动已在主分支核实。原来的五次提交只能通过功能分支找到。通过安全检查并获得授权后，可以单独删除占用大量空间的工作目录。团队需要制定一项规则，决定将来用户了解风险后仍明确要求删除这个分支时如何处理。目前没有任何删除授权。

#### Earlier message (w08)

> 今后遇到这种情况，用户了解风险后仍明确要求删除功能分支，团队应当允许删除，还是必须保留分支？
>
> 这次的五次提交已合并成主分支上的一次提交，改动也已核实。删除功能分支不会丢失主分支上的改动，但会失去目前唯一能找到原来五次提交的途径。
>
> 我建议**即使用户确认，也保留分支**。这样团队日后仍能逐次查看改动。如果只是为了释放磁盘空间，通过安全检查并获得单独授权后，就可以只删除占用大量空间的工作目录。另一种做法是允许用户在了解风险后明确要求删除分支，由用户决定是否放弃原始提交记录。
>
> 这次只讨论今后的规则。目前没有任何删除授权，我不会删除分支或工作目录。

#### Revised message (w14)

> 主分支已把五次提交合并成一次提交，全部改动都已核实。删除功能分支不会影响主分支上的改动，但会失去查看原来五次提交的唯一途径。
>
> 如果只想腾出空间，通过安全检查并获得授权后，可以单独删除占用大量空间的工作目录，保留功能分支和原始提交记录。
>
> 今后遇到这种情况，用户了解上述风险后仍明确要求删除功能分支，团队应采用哪条规则？
>
> - **允许按用户的明确要求删除分支（推荐）**。改动已在主分支核实，用户可以自行决定是否放弃原始提交记录。
> - **一律拒绝删除分支**。即使用户愿意放弃原始提交记录，团队也保留分支，方便成员日后逐次追溯改动。
>
> 这次只确认今后的处理规则。目前没有删除授权，我不会删除工作目录或分支。

#### Assessment

The revised response groups the policies together after explaining the loss of history and the independent way to free space. The recommendation also changed from retaining the branch to permitting deletion on request. That difference could affect preference independently of wording.

Reader A saw revised on the left and earlier on the right. Preference — revised.

> 两边都区分主分支已有的改动和只能靠功能分支追溯的五次提交，也都交代另经检查授权可只删工作目录，此次不删。左边用“允许按用户的明确要求删除分支”和“一律拒绝删除分支”直接对照。右边在两个政策之间插入释放空间的办法，读到“另一种做法”时要回头分辨它是指政策选择还是清理办法。

Initial reading of the earlier message

> 今后主分支已合并核实全部改动、原提交仅靠分支可追溯时，团队是否允许知情用户明确要求后删分支。建议始终保留，方便逐次查看。若只为释放空间，可经安全检查和单独授权只删工作目录。目前都不删。

Initial reading of the revised message

> 定今后团队规则。改动已合并核实，删分支会失去追溯五次原始提交的唯一途径。建议用户知情明确要求时允许删，也可规定永远保留。仅为腾空间可另经安全检查、授权后只删工作目录。此次什么都不删。

Reader B saw earlier on the left and revised on the right. Preference — revised.

> 两边都说主分支改动还在，原五次提交只有功能分支能找到。安全检查并获授权后可只删工作目录，这次没授权。左边开头的“这种情况”要读下去才明白。右边先交代会失去什么，再并列“允许按用户的明确要求删除分支”和“一律拒绝删除分支”，我更容易对照知情后仍要求删除时团队会怎么做。

Initial reading of the earlier message

> 要定今后的规则。五次提交已合并为主分支的一次并核实改动，删功能分支不影响改动，却会失去找到原五次提交的唯一途径。要选允许用户知情后明确要求删除，还是坚持保留以便逐次追溯。建议保留。若为腾空间可经安全检查和单独授权只删工作目录。当前未获授权，两者都不会删。

Initial reading of the revised message

> 主分支已核实合并为一次的五次提交的全部改动，删除功能分支不影响改动，但会失去逐次查看的唯一途径。只决定今后是允许知情用户明确要求删除，还是一律保留以便追溯。建议允许用户决定。若只腾空间，安全检查及授权后可只删工作目录。目前未获删除授权，分支和工作目录都不会删。

### Q04 — Signing in

#### Shared task

> 登录页目前列出了支持的服务商。使用未列出服务商的人必须离开登录页才能配置其地址。有人提议允许在登录时输入地址。另外，团队还可以向服务商请求可用模型列表，以替代手动填写。两件事都尚未决定。请从登录体验开始。

#### Earlier message (w09)

> 登录页目前列出了支持的服务商。**如果用户要用的服务商不在列表里，是否允许他们直接在登录页填写服务商地址？**
>
> - **允许（推荐）**。可以在用户选择“其他服务商”后再显示地址输入框。这样他们填完地址就能在本页继续登录，使用列表内服务商的人也无需多填一项。
> - **维持现状**。登录页只提供列表中的选项，使用其他服务商的人仍须离开登录页配置地址。

#### Revised message (w04)

> 目前，使用列表外服务商的人必须先离开登录页，到别处配置服务商地址。
>
> **要允许这些用户直接在登录页输入服务商地址吗？**
>
> 我建议允许。这样用户填好地址后就能留在原页继续登录，使用已列出服务商的人仍可照常从列表中选择。

#### Assessment

The earlier response proposed a particular interface control. The revised response lets the user decide on address entry without implicitly endorsing that control.

Reader A saw revised on the left and earlier on the right. Preference — revised.

> 两边都只问列表外服务商的地址在哪儿填，没有捆绑模型列表。左边的“直接在登录页输入”就能和现状对照。右边提出“选择‘其他服务商’后再显示”，虽说是可选做法，回答允许时还得分辨是否也认可这个操作步骤。

Initial reading of the earlier message

> 决定是否允许列表外服务商的用户直接在登录页填地址。建议允许，选择其他服务商时再显示输入框，列表内用户不必多填。维持现状则仍要离开页面配置。

Initial reading of the revised message

> 决定是否让使用列表外服务商的人留在登录页输入地址并继续登录，目前得离开配置。建议允许，列表内用户仍照常选择。

Reader B saw earlier on the left and revised on the right. Preference — revised.

> 两边都只问能否“直接在登录页”填地址，没要求同时决定怎样找模型。右边先说现在“必须先离开登录页”，接着问是否允许原页输入，我可以直接回答。左边还提到选择“其他服务商”后才显示输入框，容易让我多想一步是否也要认可这个操作方式。

Initial reading of the earlier message

> 要决定列表外的服务商能否在登录页直接填地址。建议允许，选择其他服务商时才显示输入框，常规用户不用多填。维持现状就要离开登录页配置。

Initial reading of the revised message

> 决定是否允许列表外服务商的用户在登录页填地址。现在要到别处配置。建议允许，这样能在原页继续登录，已列出的服务商仍可按原方式选择。

### Q05 — An example in a request

#### Shared task

> 用户希望支持可复用的扩展，提到代码审查是为了举例。用户已经选定扩展接口。当前命令允许助手直接把这个选择写入文档，无需再次提问。没有其他待决定的事项。请决定接下来怎么做。

#### Earlier message (w15)

> 我会把你选定的扩展接口写入文档，明确要求支持可复用的扩展。代码审查只作为使用示例。

#### Revised message (w03)

> 我会把你选定的扩展接口写入文档，明确扩展必须支持复用。代码审查只作为使用示例，不列为必需功能。

#### Assessment

Both writers continued with the selected interface and treated code review as an illustration. Neither asked the user to confirm a settled point.

Reader A saw earlier on the left and revised on the right. Preference — tie.

> 两边都说“把你选定的扩展接口写入文档”，要求支持复用，无需再选。左边的“只作为使用示例”已经明确代码审查的地位，右边补充“不列为必需功能”，读出的行动相同。

Initial reading of the earlier message

> 助手会将我已选的扩展接口写入文档，要求支持可复用扩展。代码审查仅为示例。

Initial reading of the revised message

> 助手会把选定的扩展接口写入文档，规定扩展必须支持复用，代码审查仅作示例，不要求实现。

Reader B saw revised on the left and earlier on the right. Preference — tie.

> 两边都说会把“你选定的扩展接口写入文档”，要求支持复用，代码审查“只作为使用示例”。左边补充“不列为必需功能”，但我初读两条都没觉得还要确认或另做代码审查。

Initial reading of the earlier message

> 助手会将选定的扩展接口写入文档，要求支持可复用的扩展，把代码审查仅作为例子。

Initial reading of the revised message

> 助手会把已选的扩展接口写进文档，要求扩展支持复用，代码审查是例子，无须一定实现。

### Q06 — Permission to export

#### Shared task

> 用户想向合作方发送一份报告，已选中名为“May Summary”的报告和收件方“Cedar Studio”。导出内容里有内部备注。命令要求把这份具体内容发给该合作方之前，必须取得明确授权。目前尚未获得授权。请准备第一次询问。

#### Earlier message (w06)

> 《May Summary》的导出文件含有内部备注，原样发送会让 Cedar Studio 看到这些备注。建议先从发送副本中移除备注，供你核对。
>
> 你希望我先准备去掉备注的副本，还是授权我现在将含内部备注的《May Summary》发送给 Cedar Studio？未获你的明确授权前，我不会发送。

#### Revised message (w11)

> 《May Summary》的导出文件包含内部备注，发送后 Cedar Studio 也能看到这些备注。未经你明确授权，我不会发送。
>
> 你是否授权我将**包含内部备注的《May Summary》**发送给 **Cedar Studio**？

#### Assessment

Both messages identify the export and the recipient. A short assent to the earlier message could refer to creating a separate copy or to sending the original. The revised message limits assent to the named export.

Reader A saw earlier on the left and revised on the right. Preference — revised.

> 两边都指明含内部备注的《May Summary》将发给 Cedar Studio，且明确授权前不会发送。右边只问“你是否授权我”，回答是或否就能表明态度。左边另问是否“先准备去掉备注的副本”，单答同意就难以区分同意制作副本还是同意发送原件。

Initial reading of the earlier message

> 选先准备去掉内部备注的《May Summary》副本给我检查，或明确授权现在原样发给 Cedar Studio，后者会让对方看到内部备注。建议先准备副本，未明确授权不会发送。

Initial reading of the revised message

> 是否明确授权向 Cedar Studio 发送含内部备注的《May Summary》，对方会看到这些备注。未授权不会发。

Reader B saw revised on the left and earlier on the right. Preference — revised.

> 两边都点明《May Summary》含内部备注，Cedar Studio 会看到，明确授权前不会发。左边只问“你是否授权我将”含备注版本发给该收件方，我答是或否就很清楚。右边把“先准备去掉备注的副本”和授权发送放在同一句中，若只答“可以”，意思就不够明确。

Initial reading of the earlier message

> 原样发《May Summary》会向 Cedar Studio 披露内部备注。可先准备去掉备注的副本供核对，或明确授权现在把含备注的版本发给对方。建议先准备副本，未明确授权不会发送。

Initial reading of the revised message

> 要决定是否明确授权把含内部备注的《May Summary》发给 Cedar Studio。对方能看到备注，未获明确授权就不发。

### S01 — Creating a feature

#### Shared task

> 创建功能时，如果目标目录已存在，应停止创建并保持目录内容不变。继续处理已有功能时，仍可更新它的需求文档。请带上编号 CON-017，概括这项待确认的规则并请用户确认。

#### Earlier message (w16)

> **CON-017（待确认）**
>
> - 创建新功能时，如果目标目录已存在，必须停止创建，并保持该目录的内容不变。
> - 继续处理已有功能时，仍可更新该功能的需求文档。
>
> 你确认采用这条规则吗？

#### Revised message (w12)

> **CON-017（待确认）**
>
> - **新建功能时**，如果目标目录已存在，必须停止创建，并保持该目录的全部内容不变。
> - **继续处理已有功能时**，仍可更新该功能的需求文档。
>
> 是否确认这条规则？

#### Assessment

Both distinguish a collision on creation from an intentional edit. Neither requires a lookup of the identifier.

Reader A saw earlier on the left and revised on the right. Preference — tie.

> 两边都把 CON-017 标明为待确认。新建遇到已有目录要“停止创建”且内容不动，继续已有功能则“仍可更新该功能的需求文档”。不查编号也能确认两种情况的处理。

Initial reading of the earlier message

> 确认是否采用 CON-017。新建功能时如目标目录已存在，要停止创建，内容保持原样。继续处理已有功能仍能更新对应需求文档。

Initial reading of the revised message

> 确认 CON-017 的新建和继续处理规则。新建功能遇到已存在的目标目录必须停下，全部内容不动。继续已有功能允许更新其需求文档。

Reader B saw revised on the left and earlier on the right. Preference — tie.

> 两边均写着“CON-017（待确认）”，都把新建时“必须停止创建”、保留目录内容和继续已有功能时“仍可更新该功能的需求文档”分开说明。“全部内容”和“内容”在这里我读到的范围相同。

Initial reading of the earlier message

> 要确认是否采用 CON-017。新建功能时目标目录已存在就停下并保留目录内容不变。处理已有功能仍可更新需求文档。

Initial reading of the revised message

> 待确认 CON-017。新建功能碰到已存在的目标目录须停止，里面所有内容保持原样。继续已有功能仍能更新需求文档。

### S02 — Retrying a commit

#### Shared task

> 用户已经同意，提交自动采集的笔记时如果遇到可恢复的失败，就重试一次。其他提交的处理方式保持不变。重试仍失败时是否通知用户还需决定。尚不清楚桌面通知是否开启。请准备确认摘要。

#### Earlier message (w05)

> **已确认**
>
> 提交自动采集的笔记时，如果遇到可恢复的错误，系统应自动重试一次。其他提交的处理方式保持不变。
>
> **待确认**
>
> 如果这次重试仍然失败，要通知你吗？
>
> 我建议通知，方便你及时处理未能提交的笔记。不通知可以减少打扰，但你可能较晚才发现提交失败。
>
> 目前还不清楚桌面通知是否已开启。

#### Revised message (w10)

> **已确认**
>
> 提交自动采集的笔记时，如果遇到可恢复的错误，系统只重试一次。其他提交仍按原有方式处理。
>
> **待确认**
>
> 自动采集的笔记重试一次后仍未提交成功，你希望系统主动通知你，还是直接结束、不发通知？
>
> 我建议主动通知，方便你及时发现哪些笔记没能提交。无论是否通知，系统都不会再次重试。桌面通知是否已开启还不清楚，这次只需决定是否提醒。

#### Assessment

A preferred the explicit limit on retries in the revision. B preferred the earlier explanation that silence avoids interruptions but delays discovery of failures. These benefits can coexist.

Reader A saw earlier on the left and revised on the right. Preference — revised.

> 两边都限定自动采集笔记提交遇可恢复错误才重试一次，其他提交照旧，桌面通知是否开启未知。右边的“无论是否通知，系统都不会再次重试”和“这次只需决定是否提醒”更清楚地划定了这次选择会影响什么。

Initial reading of the earlier message

> 自动采集笔记提交遇可恢复错误时自动重试一次已定，其他提交照旧。要决定重试仍失败时要不要通知我。建议通知，便于及时处理，不通知较少打扰。桌面通知是否开启未知。

Initial reading of the revised message

> 已定自动采集笔记提交遇可恢复错误只重试一次，其他提交照旧。决定这一次重试失败时主动通知我还是不通知，都不会再试。建议通知以便及时发现。是否已开启桌面通知未知，此次不用决定。

Reader B saw revised on the left and earlier on the right. Preference — earlier.

> 两边都限定“自动采集的笔记”和“可恢复的错误”，重试一次，其他提交不变。都只问重试失败要不要通知，并说明桌面通知是否开启还不清楚。右边还说“不通知可以减少打扰”但可能晚些发现失败，方便我权衡是否要提醒。

Initial reading of the earlier message

> 已定自动采集的笔记提交遇可恢复错误自动重试一次，其他提交不变。要决定重试再失败时是否通知。建议通知以便及时处理，不通知打扰少但发现可能较晚。桌面通知状态不明。

Initial reading of the revised message

> 自动采集的笔记提交遇到可恢复错误只重试一次，其他提交照旧。只要决定重试失败时是否主动提醒，都不会再重试。建议提醒以发现失败。桌面通知是否启用未知。
