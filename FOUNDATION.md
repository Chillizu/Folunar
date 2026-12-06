# Folunar Foundation

> **A persistent developmental intelligence shaped by experience, not a prompt-driven agent wrapped in more machinery.**
>
> 本文档是新一代 Folunar 的理论、研究与工程基线。它整合此前 CaSolis、Trahexa、Folunar/PEDA 的经验与失败结果，近期关于持续学习、动态记忆、具身、工具、自知性、反射、慢思考、个体化、用户主权与极简认知架构的讨论，以及 2023–2026 年相关研究路线的可用支撑。
>
> 本文档不是产品宣传稿，也不是“完整 AGI 蓝图”。它的任务是明确：**Folunar 到底在研究什么，什么已经有证据，什么仍然只是漂亮假设，第一批原型应该怎样被证伪。**

---

## 0. 文档状态与代际切换

旧一代仓库建议归档为 **`Folunar-Echo`**。

这个名字不是为了把旧工程视作“废弃品”。相反，旧项目保留了 Folunar 形成今天方向所必须经历的尝试、错误和 negative results：CaSolis 对小型 recurrent core、world model 与 online update 的尝试，Trahexa 对 SFT/GRPO、curiosity、skill store 与自主 agent 的尝试，以及 Folunar/PEDA 对 prediction-error-driven exploration 的系统验证与失败。

新仓库恢复简洁名字：**`Folunar`**。

新 Folunar 不以兼容旧实现为第一优先级，也不默认继承旧架构。它继承的是研究问题、实验纪律、negative results 与概念演化。

### 修订来源与证据边界（2026-09-25）

本次开始前，live Folunar 仓库与启动包中的 FOUNDATION.md 均与原始文件逐字节相同（原始 SHA-256：6c73d545869b970919a0867c15db56695d546b35f9fc85fef8cbd5058a936941）。该文件在 Folunar Git 历史中的最后一次变更记录于 commit a8c70f0fbd31ecc1ceffe66598bba779d979567f（Initialize new Folunar research generation）。这些信息用于追溯原始来源；本次文档修订未提交。

本次审阅的公开 ChatGPT 分享页中可见对话仅作为建议来源：

- “Folunar 讨论”：https://chatgpt.com/share/6ab547b3-b814-83ee-8f4b-92da651e2dbb，讨论窄意图策略与教师调用的可比较性。
- “Folunar-0”：https://chatgpt.com/share/6ab547cb-a834-83ee-995e-38d92593c302，提出实验仪器与认知本体的区分，并列举若干候选实验。

两页中有附件标记，但附件内容未显示；“Folunar-0”还有一条旧回复显示 Error loading app / Failed to fetch template。因此本文件只依据当前可见的对话文字。对话回答不是实验、原始日志、仓库快照或独立科学来源。其关于 CaSolis、Trahexa、PEDA 的实现、模型规模、实验结论，以及仓库迁移/归档状态的陈述，除非另有可审计的仓库记录或原始实验材料佐证，均不视为已核实。本次只采纳可检验的方法建议，不把对话中的建议或历史陈述当作结果。学习到的意图策略能否胜过简单基线、教师反馈能否造成持久行为改变、少量动力学能否生成记忆/兴趣/人格/自主性，仍未由这些对话建立。以下补充不改变既有 Gate、研究顺序或第一阶段 Go / No-Go。

---

# 1. 一句话定义

**Folunar 是一个具有有界当前认知状态、持久个体状态、可在部署期间被经历持续塑造，并能通过直接环境交互逐渐形成记忆、习惯、技能、工具与个体差异的持续发展型智能系统。**

更短地说：

> **Folunar 不是“记得很多的 Agent”，而是“会被生活永久改变的智能体”。**

目前最核心的研究目标可以压缩为：

\[
\boxed{
\text{Unbounded Experience}
+\text{Bounded Active Context}
+\text{Persistent Adaptation}
}
\]

经历可以持续增长，但当前“意识”必须始终有限；过去不应该靠把全部历史重新塞回 context 才能影响现在，而应通过长期状态、可塑性、外部记忆与已经形成的行为倾向影响未来。

---

# 2. Folunar 不是什么

为了避免概念不断膨胀，先明确它**不首先是**什么。

Folunar 不是：

- 一个系统提示词非常复杂的 autonomous agent；
- 一个挂了很多 MCP/function tools 的 LLM；
- 一个无限增长 context 的聊天机器人；
- 一个“RAG + profile + memory summary + scheduler”的个人助理拼装体；
- 一个不断调用“大模型慢思考”和“小模型快反应”的 router 系统；
- 一个通过 `curiosity_score`、`importance_score`、`reflection_interval` 等大量人工 heuristic 模拟人格与主动性的专家系统；
- 一个“任务来了才存在、回答结束便停止”的 request/response 服务；
- 一个需要开发者提前定义所有工具、技能、目标类型和心理状态的 scripted agent；
- 一个靠不断在线 SGD 就宣称“持续学习”的模型。

这些技术都可能作为 baseline、实验工具、外部基础设施或过渡实现存在，但不能反过来定义 Folunar。

---

# 3. 研究谱系：我们为什么走到这里

## 3.1 CaSolis：第一次尝试“持续内部状态 + 世界模型 + 在线学习”

CaSolis 已经探索过一个非常重要但朴素的方向：小型 recurrent core、Action Head、World Model、Curiosity Gate，以及“观察 → 思考 → 行动 → 预测 → 在线更新”的循环。

这证明了一件重要的历史事实：

> **“小 recurrent model + world model + online learning”并不是新 Folunar 还没尝试过的处女地。**

因此新项目不应简单重做一遍 GRU core，然后加入更多 curiosity/importance/salience 参数。

## 3.2 Trahexa：从模型走向自主 Agent 与 Skill Store

Trahexa 尝试过：

- 自主任务生成；
- curiosity；
- SFT；
- GRPO / reinforcement learning；
- Docker sandbox；
- ChromaDB skill store；
- skill extraction；
- teacher → student；
- “技能不忘记”的显式外部知识结构。

它的重要经验之一是：**学习过程仍然高度阶段化。**先收数据、训练，再部署；skill store 主要依赖外部显式结构，而不是个体内部随经历持续变化的动力学。

## 3.3 PEDA：prediction error 并不等于“值得探索”

PEDA 留下的是有边界的实验记录；单一环境的表现不应外推为 prediction-error exploration 的普遍结论。

**已核实结果（5×5）**：早期归档报告记载，Qwen2.5-0.5B 的 `synthetic_adapter` 用 20 个无障碍随机配置、每配置覆盖全部 free-cell position × action 的合成转移训练，随后真实模型在 5×5 评估中 20/20 成功（`PEDA_FINAL/archive/phase1/phase1_validation_report.md`，报告日期 2026-07-03；commit `6d9a0c7`，2026-07-26）。后续 `partial_adapter_real_25_e3` 在同一 5×5 训练分布的 10 个 episodes 中 10/10 成功、G1=1.0（`results/phase1_eval.json`，commit `ff6dcc9`，2026-07-30）。后一个 JSON 将结果称为 “in-distribution memorization”，同时记录 epistemic error≈0、PEDA 与 pragmatic-only 行为相同；可核实结论只是 in-distribution saturation，字面记忆与简单同网格泛化无法区分，PE 探索机制亦未被验证。

**Foundation 历史断言（未证实）**：旧稿把 per-step online SGD 导致 catastrophic forgetting、并因此改用 buffer / intermittent batch update 写作既成因果。已审阅的可访问 PEDA 记录未提供测量该失效的 per-step-SGD 试验；可核实的是缓冲更新实现：Phase 1 buffer 容量 1000、500 条经验后触发更新、抽样 64 条并以 minibatch 4 做 LoRA fine-tuning（`src/phase1/world_model.py:1022–1097`，commit `ff6dcc9`，2026-07-30）；Phase 2 runner 也逐步存储经验并在 buffer ready 时 batch-update（`src/phase2/run.py`，commit `9570016`，2026-08-02）。PEDA manuscript 将 intermittent batch 描述为避免 forgetting 的设计理由，而非测量过的 before/after 结果（`PEDA_FINAL/PEDA_RESEARCH_MANUSCRIPT.md:265`，commit `f2230579`，2026-07-31）。这些实现与设计说明不能证明所述历史因果。

**待检验的解释（假设，非上述实验直接证明的普遍定律）**：

- prediction uncertainty 不能自动等同于 epistemic value；
- prediction error 不能自动等同于 curiosity；
- 小环境与高覆盖训练分布可能使导航结果无法区分记忆与泛化；
- 每一步更新权重并不天然等于有效的持续学习；
- 复杂 heuristic 不能弥补错误的问题定义。

因此新 Folunar 的第一原则之一是：

> **不要再通过添加更多 heuristic 来拯救一个尚未被证明成立的核心机制。**

---

# 4. Raptor 原则：从堆模块走向更少的基本规律

我们希望 Folunar 的架构演化更像 SpaceX Raptor 发动机从早期版本走向后期版本：不是因为功能减少，而是因为对核心机制理解加深以后，原先由很多独立管路、旁路和补偿逻辑承担的功能，被更基础的设计统一掉。

早期认知架构很容易长成：

```text
Memory Module
Goal Generator
Curiosity Module
Reflection Scheduler
Fast Model
Slow Model
Tool Manager
Importance Scorer
Idle Mode
Personality State
Habit Manager
...
```

但这很可能只是**把我们对心理现象的语言分类，误当成了系统内部真实存在的器官。**

更理想的终点是：很多宏观现象都由同一个持续动力系统自然产生。

暂时把这个原则称为：

> **Raptor Principle — Minimize handcrafted cognitive ontology.**

也就是：

> 不追求代码行数最少，而追求**人工规定的认知概念、模式、flags、special cases 尽可能少**。

复杂性可以存在于学出来的参数和表示中；不应该主要存在于开发者写的几十种心理状态和 if/else 中。

### 实验仪器与认知本体并非同一层

为隔离和测量现象，研究者可以把 benchmark、probe、evaluator、logger 与 ablation 拆成多个实验仪器；这不推出被测系统必须包含同名、同边界的认知模块。反过来，一个统一的内部动力学也可以接受多种外部测量。报告应分别标记“测量/实验组件”与“假设的内部机制”；一次 benchmark 通过只支持其预注册条件下的行为结果，不能单独证明相应认知器官、统一架构或涌现解释。

---

# 5. “引导”与“自身”的严格区分

这是 Folunar 最重要的哲学与工程边界之一。

如果系统之所以会主动，是因为 system prompt 写着：

```text
当你空闲时，请主动探索。
记得定期反思。
建立长期目标。
主动学习新知识。
保持好奇。
```

那么这些都不是 Folunar 的主动性，而是**我们的引导**。

同样，如果系统说：

> “现在是空闲时间，我应该找一些事情做。”

而“空闲时间”和“应该探索”来自预先定义的模式，那么这仍然不是自主发展，只是更高级的 workflow。

新 Folunar 应该尽量满足一个强判据：

> **任何声称属于 Folunar “自身”的能力，都应在撤掉对应显式引导之后继续存在。**

如果删掉“主动探索”的提示，她立刻只剩 `await user_prompt()`，那主动性不是她的。

如果删掉“记得做笔记”的提示，她再也不产生外部记忆，那 notebook 不是她的发展结果。

如果删掉“反思模式”，她就完全不会从过去失败中改变行为，那 reflection 只是我们写的 scheduler。

这可以作为后续所有功能设计的审查原则：

> **拿掉引导以后，还剩什么？**

---

# 6. 最小认知假设：State + Dynamics + Plasticity

目前最值得追求的“Raptor 3”形式可以先压缩成三个概念：

\[
\boxed{
\text{State} + \text{Dynamics} + \text{Plasticity}
}
\]

设：

- \(x_t\)：当前持续内部状态；
- \(o_t\)：当前环境观察；
- \(a_t\)：当前动作；
- \(\theta\)：相对缓慢的 pretrained / meta-learned 参数；
- \(\phi_t\)：部署期随个体经历变化的 lifetime plastic state。

最简单的持续认知过程是：

\[
x_{t+1}=F_{\theta,\phi_t}(x_t,o_t)
\]

然后经历改变系统以后：

\[
\phi_{t+1}=U_\theta(\phi_t,x_t,o_t,a_t,o_{t+1})
\]

这里真正值得研究的不是某个具体 memory module，而是：

> **一次经历应该怎样改变未来的状态转移规律？**

也就是 \(U_\theta\)。

理想情况下，\(U_\theta\) 不是：

```python
if surprise > 0.7:
    learning_rate = 1e-4
```

而是在训练阶段通过跨 lifetime 的 outer-loop 学到：

> 什么经历值得改变自己、应该改变哪一部分、改变多少、多久以后巩固、什么时候不要改变。

一句话：

> **Learn how to learn before deployment; learn what to become during deployment.**

---

# 7. 为什么“记忆、习惯、直觉、兴趣、人格”可能都是同一件事

新 Folunar 的一个核心假设是：许多我们习惯叫作独立模块的心理现象，可能只是同一个动力系统在不同时间尺度上的可观察表现。

## 7.1 记忆

不是“数据库里有一条记录”，而是：

> **过去经历仍然能够改变当前状态与未来行为。**

外部 episodic record 当然可以存在，但它属于工程上的可审计事实存储，不应等同于认知意义上的全部 memory。

## 7.2 习惯

某类状态转移路径因为反复成功、反复被强化或反复被使用，变得越来越容易发生。

## 7.3 直觉

当前状态快速收敛到一个稳定的行动倾向，不需要长时间内部演化。

## 7.4 慢思考

不是“调用另一个大模型”，而是同一个动力系统在当前问题上没有迅速收敛，需要更长的内部轨迹、更多检索、预测与状态更新。

## 7.5 熟练化

第一次：

```text
A → C → F → H → K → M → action
```

大量经验以后：

```text
A → M → action
```

再后来：

```text
A → action
```

因此：

> **Repeated deliberation becomes learned dynamics.**

我们不需要预先假定 System 1 / System 2 是两个独立模型。

## 7.6 兴趣

不一定是 `interest_score`。

一个对象、问题或未完成关系可能因为反复与当前自我状态发生关联，在之后更容易重新激活相关轨迹，于是从外部看起来像“她总是会回到这个问题”。

## 7.7 目标

不一定需要 `GoalGenerator` 输出 JSON。

某些未解决状态可能形成稳定 attractor，使得行为长期朝某一方向组织。我们从外面称它为“目标”，但系统内部不一定存在一个显式字符串目标。

## 7.8 人格

不是 personality prompt，而是大量经历以后仍然稳定存在的动力学偏置。

## 7.9 自我

不应首先表现为语言旁白“我是 Folunar”。

更底层的自知性是：

> **系统自身的状态、能力、局限、历史与动作后果，也是其世界模型能够预测和表征的对象。**

例如：

- 这件事我做得到；
- 这种情况我经常失败；
- 这个东西我以前见过，但现在想不起来；
- 这个脚本是我之前写的；
- 这次变化很可能是我的动作造成的；
- 我最近反复回到这个问题。

这些内部结构不必首先是自然语言句子。语言只是需要交流时对内部状态的翻译。

---

# 8. 快思考与慢思考：不做模型调用，而做计算深度的自然变化

Jev 等系统值得参考的不是“把 Jev 接进 Folunar”，而是其展示出的计算性质：

- 决策不必每次都生成长语言；
- 决策可以直接以概率分布存在；
- 系统可以对自己的不确定性具有结构化表示；
- 熟悉状态下可以低延迟产生判断。

但 Folunar 不应依赖 Jev，也不应固定一个 `fast_model → slow_model` router。

更自然的假设是：

\[
x_{k+1}=F(x_k,o)
\]

同一个动力系统可以运行很短，也可以运行更长。

熟悉情境可能一两步便稳定；陌生、冲突、异常情境需要更多状态演化。

因此未来一个非常重要的指标是：

\[
\text{same or better competence}
+\text{less internal computation after experience}
\]

如果某类任务重复以后，能力不下降，但达到行动所需内部轨迹显著缩短，那么我们就观察到了真正意义上的“熟练化/直觉化”。

这比预先设计 System 1 和 System 2 更符合 Folunar 的极简原则。

---

# 9. 时间尺度，而不是“知识 vs 思考”

旧讨论中一个容易陷入的分类是：

> 什么属于 knowledge，什么属于 cognition？

工程上更稳健的分法是**更新时间尺度**。

| 层 | 符号 | 时间尺度 | 主要内容 | 删除/审计 |
|---|---|---:|---|---|
| 工作状态 | \(x/h\) | 毫秒～小时 | 当前注意、近期观察、当前未完成状态 | 容易 |
| 情景记录 | \(E\) | 天～年 | 发生过什么、原始证据、来源、时间 | 必须可删、可审计 |
| 快速神经/程序性状态 | \(\phi\) | 小时～月 | 习惯、技能、局部适应、认知捷径 | 可 checkpoint / rollback |
| 慢参数 | \(\theta\) | 月～版本 | 语言、基本世界先验、如何学习 | 极少吸收个人事实 |

这带来一个重要产品/隐私原则：

> **用户事实优先进入可审计的 episodic store，而不是神经参数。**

“某项目密码是什么”“某次私密对话发生过什么”需要来源、可修正和可删除。

相反，“在这种项目里先跑测试通常更稳妥”这种程序性倾向，才可能逐渐进入 \(\phi\)。

---

# 10. 动态记忆：不是仓库，而是生态

人类记忆启发我们的最重要一点，不是照搬神经科学结构，而是接受：

> **记忆存在 ≠ 记忆随时可访问。**

一个 episode 至少应区分：

- **strength**：这段经历留下的痕迹有多稳固；
- **accessibility**：现在有多容易被调出；
- **activation**：此刻被激活到什么程度。

因此可能出现：

```text
高 strength + 低 accessibility
= 我其实记得，但现在想不起来

低 strength + 高 accessibility
= 刚刚看到，很容易想起，但很快会淡
```

记忆生命周期不应简单是：

```text
similarity + importance + recency < threshold → delete
```

更自然的状态包括：

```text
ACTIVE → QUIET → DORMANT → ARCHIVED
            ↑          │
            └── cue ───┘
```

而 retrieval 不一定只是 vector top-k，可以研究 associative/spreading activation：

```text
current cue
  → related concept
    → weak association
      → old dormant episode
```

当累计激活越过阈值，旧经历进入当前工作状态。

这就能表示“突然想起来”。

但 Folunar 不应把随机联想直接全部暴露给用户。spontaneous recall 最好先发生在内部，只有真正有帮助或足够相关时才进入显式交流。

---

# 11. 记忆衰退与记忆转化是两件事

未来必须区分：

## 11.1 Accessibility decay

原始经历仍存在，但检索线索减弱、激活阈值变高、关联链变远。

## 11.2 Representational transformation

经历本身发生压缩：

```text
raw episode
→ compressed episode
→ gist / schema
→ procedural tendency
```

于是可能发生一个极其关键的现象：

> **episode disappeared; behavior remained.**

例如 Folunar 已经说不清“究竟哪次事故让我形成这个习惯”，却仍然会在修改重要代码前自然先做备份。

这个现象是区分“记住了内容”和“经历改变了个体”的关键。

实验上可以直接做：

```text
删除 E，保留 φ
```

如果具体回忆消失，但适应行为仍然存在，说明 experience 已经成为 disposition。

反向实验：

```text
保留 E，重置 φ
```

则可以测试“仅记得过去”与“过去已塑造我”的差异。

---

# 12. Metamemory：知道自己不知道，知道自己忘了

Folunar 不应该只存记忆，还需要逐渐形成对自身记忆可靠性的感知。

至少要能区分：

```text
KNOWN
UNKNOWN
FORGOTTEN
UNCERTAIN
CONFLICTED
```

这些不一定需要永久作为五个 hand-written internal flags；在早期 benchmark 中可以人为定义标签来测量现象，最终实现应尽量由连续表示学习产生。

区别十分重要：

```text
“我从来没见过”
→ 学习新东西

“我以前处理过，但现在想不起来”
→ 搜索历史痕迹

“我有一个记忆，但不确定”
→ 验证

“我记得两个互相冲突的版本”
→ 比较来源
```

真正的指标不是让模型会说“我不确定”，而是 calibration：

- Brier score；
- ECE；
- forgotten-vs-never-known AUROC；
- selective risk；
- 判断“记不清”后是否选择 search，而不是 hallucinate。

---

# 13. 从“我会忘”到“我做一个笔记本”

这是 Folunar 最有代表性的研究问题之一。

人类许多工具并不是因为被人告知“这里有工具”，而是因为发现自身能力有局限：

- 会忘 → 笔记；
- 算不准 → 计算器；
- 容易漏 → checklist；
- 时间记不牢 → 日历；
- 复杂步骤重复 → 脚本；
- 事件需要追责 → 日志。

因此 Folunar 的 external memory 最理想的起源不是开发者塞一个 `note()` API，而是：

```text
experience
→ repeated failure / forgetting / inefficiency
→ self-model detects a recurring limitation
→ external compensation
→ persistent artifact
→ reuse
→ cognitive exoskeleton
```

最关键的机制实验要避免 pretrained contamination。

生态实验可以给真实 Bash，看她是否自然创建 `notes.md`。

但机制实验必须把 persistent storage 换成一个完全陌生、随机命名、随机语法的 object，使模型不能依靠“人类通常会写笔记”的先验。

如果它仍然发现：

> “写进这个对象的东西，以后还能重新读到”

并因为自身遗忘而越来越多地使用它，才真正支持：

> **认知局限 → 外部补偿。**

---

# 14. 身体不是 Tool Registry：PTY 作为最小“手”

传统 Agent 通过 schema 被明确告知：

```text
tools:
  read_file(...)
  shell(...)
  search(...)
  git(...)
```

Folunar 的目标不同。

Bash/terminal 不应首先被理解成“一个工具”，而应更接近计算机世界中的**身体接口**。

最小 motor/sensor 可以只是：

```text
motor:
  write(bytes)
  wait()
  interrupt()

sensor:
  read(bytes)
  process_exited
```

Folunar 并不需要一个 `available_tools = [...]` 列表才能行动。

就像人不会把自己的手理解为一个 function tool。

---

# 15. “这是我的手”不能靠一句 prompt 定义

完全不提供 actuator boundary 是不现实的。生物也拥有先天的感觉与运动通道。

真正应该避免的是：

> “这个叫 shell，是你的手，请把它当身体。”

更自然的方法是让**因果闭环**形成 body schema。

系统发出动作 \(a_t\)，同时拥有这次动作的内部痕迹，然后观察 \(o_{t+1}\)。

长期学习：

\[
P(o_{t+1}\mid o_t,a_t)
\]

然后区分：

```text
我没做任何事，文件变化了
→ environment caused it

我发出某动作，随后稳定出现特定变化
→ controllable / self-caused
```

这就是计算机版最小 agency/body schema。

工程上应该专门设计 background process 干扰，避免它把“时间上紧邻”错误当作“我造成的”。

---

# 16. Body → Affordance → Skill → Tool

这四个概念必须严格区分。

## Body

系统直接能够施加的最原始动作，例如 PTY byte stream。

## Affordance

通过交互学到：某种对象/状态下，某类动作会产生什么效果。

例如遇到一个未知 executable：

```text
/usr/local/bin/naxi
```

Folunar 不需要预先知道它是“工具”。

它可以 probe：

```text
naxi --help
naxi ...
```

逐渐学习：

\[
P(effect\mid state,action)
\]

## Skill

重复成功的行为序列被压缩为可复用的行为结构。

例如：

```text
定位项目
→ 看目录
→ 找异常
→ 运行验证
→ 解释结果
```

逐渐变成一个 learned option/policy。

## Tool

技能被环境中的某个稳定外部结构承载，或者系统发现环境里已经存在一个能扩大能力的对象。

最漂亮的情况是：

> **工具是被固化到环境中的技能。**

例如某个重复操作经过数十次后，Folunar 自己写出一个脚本，以后直接调用。

这条发展链是：

```text
primitive action
→ repeated behavior
→ learned skill
→ externalized skill
→ tool
```

---

# 17. 工具不应由 Tool Registry 决定“是什么”

Toolformer 说明模型可以学习何时、如何使用已经给定的 API；Voyager 说明 executable skill library 可以积累与复用。

但 Folunar 更激进的问题是：

> **能不能连“这是不是工具”都让个体自己发现？**

环境中新出现一个 executable，不应该需要开发者写：

```json
{
  "name": "naxi",
  "description": "This tool does ..."
}
```

而应通过观察、probe、失败、成功与后果建模形成 affordance。

因此工具扩展从：

```text
developer writes schema
→ model reads description
```

变成：

```text
new object appears
→ novelty / affordance probing
→ action-effect model
→ reuse
→ skill incorporation
```

---

# 18. 工具也要有生命周期

工具发展不能变成：

```text
tools += new_tool
forever
```

无限自增长 skill library 会带来 retrieval degradation、过时技能污染和错误注入。

因此 externalized skills 也应该经历：

```text
discover
→ use
→ validate
→ reuse
→ maintain
→ merge
→ deprecate
→ archive / forget
```

Folunar 能创造工具，不等于它能自己扩大权限。

一句非常重要的安全原则：

> **Folunar 可以发明手套，不等于它可以给自己的手长出 root。**

---

# 19. “房间”：发展环境，而不是任务世界

Folunar 不应一开始只活在：

```text
goal = 拿钥匙
reward = +1
```

这种 program world 里。

更接近目标的环境是一个**可以长期居住的房间**。

房间里有：

```text
filesystem
processes
objects
executables
persistent artifacts
latent causal rules
permissions
background events
unknown programs
recurrent opportunities
delayed consequences
noise
```

它不一定时刻给出任务。

用户可以只说：

> “你随便做点什么都行。”

甚至最终连这句话都不应作为持续驱动力。

不同用户的电脑、项目、日程、工具、习惯、互动方式就是不同的“房间”。

于是同一个初始 Folunar：

\[
\theta_A = \theta_B
\]

经过不同 life history 后：

\[
Folunar_A \neq Folunar_B
\]

个体化不再主要来自 profile prompt，而来自：

> **different life → different dynamics.**

---

# 20. t=0 为什么会动？

“房间会塑造她”仍然留下一个最根本的问题：

> 如果没有任务和提示，她第一下为什么要动？

Folunar 不应该靠大量手工目标回答这个问题。

更可能需要的是非常薄的**结构性先验**，而不是语义化目标：

- 对可预测性/模型一致性的倾向；
- 对可控性与 action-effect 关系的学习倾向；
- 对未解释变化的定向反应；
- 对可学习 novelty 的偏好；
- 对重复刺激的 habituation；
- 对系统健康与可逆性的基本维持；
- 对未完成/部分理解状态的持续影响。

这些仍然只是研究假设。

尤其不能简单写成一个总 intrinsic reward：

\[
curiosity = novelty\times 0.5 + surprise\times 0.5
\]

因为 PEDA 已经提醒我们：prediction error 与“值得做”不是同一个东西，而且单一 reward 容易产生 obsessive loops / reward hacking。

最终更理想的是：行为由持续状态之间的竞争、吸引与学习自然产生，而不是中央 goal generator 每隔几分钟生成一句任务描述。

---

# 21. “空闲”不应该是一个模式

传统 agent 很容易设计：

```python
if no_user_task:
    mode = IDLE
    run_reflection()
    explore()
```

Folunar 理想状态下不需要这样的心理模式。

当外部没有强刺激时，只是：

- 当前未消散的内部激活占比上升；
- dormant associations 可能被重新激活；
- 未完成状态重新获得影响；
- replay/consolidation 在资源允许时发生；
- 某个旧问题重新吸引行动。

从外面看起来像“她闲下来以后想起某件事”。

内部不一定存在一个 `IDLE_MODE`。

---

# 22. Sleep / offline phase：计算模式，不是拟人化 gimmick

Folunar 可以有低交互时段，但“睡觉”的价值不在于拟人化文案，而在于计算分配。

空闲期可以研究：

```text
replay
association update
deduplication
weak-memory rehearsal
skill validation
stale-skill retirement
φ consolidation
counterfactual re-evaluation
```

必须做 ablation：

```text
no replay
uniform replay
surprise replay
weak-memory replay
utility replay
learned replay
```

如果 selective replay 在 matched compute 下没有改善长期保持，那“睡眠”就只是漂亮故事。

---

# 23. 训练前学会“怎么学”，部署后学习“变成谁”

纯 blank slate 不现实。

一个“很厉害的实习生”在第一天已经拥有：

- 语言；
- 基本因果推理；
- 时间/对象/空间/程序等通用概念；
- 基本计算机 ontology；
- 学习与纠错能力；
- 对自身不确定性的基础表示；
- shell/terminal 的基础语法先验可以存在。

但它不应预先知道：

- 用户是谁；
- 哪些项目重要；
- MioDesk 的特定习惯；
- 用户内部脚本的用途；
- 这个个体以后会形成什么兴趣；
- 哪些具体工具是“它的工具”。

因此：

```text
PRETRAINED / SLOW
language
causality
basic computer ontology
learning machinery
safety-compatible priors

LIFETIME / FAST
project knowledge
habits
local skills
associations
individual preferences
self-created tools
```

核心目标：

> **learn how to learn before deployment; learn what to become during deployment.**

---

# 24. Learned update：Folunar 最可能真正有原创性的核心

Inner loop：一生中的变化。

\[
\phi_{t+1}=U_\theta(\phi_t,z_t)
\]

其中 \(z_t\) 可以包含：

\[
(x_t,o_t,a_t,o_{t+1},prediction\ error,outcome)
\]

Outer loop 不只优化“当前更新后 loss 是否下降”，而优化：

> **这次更新是否让未来很长一段时间的行为更好，同时没有毁掉旧能力。**

即：

\[
\theta^*=\arg\min_\theta L_{future}(\phi_T(\theta))
\]

这与 meta-learning、test-time learning、TTT、Meta-TTL 的研究方向直接相邻。

真正值得验证的问题不是“online update 能不能跑”，而是：

> **能不能学会什么时候应该改变自己、什么时候不应该？**

例如最终系统可能自己学到：

- predictable routine output 不值得改变自己；
- 用户纠正通常值得；
- 重复失败值得；
- 某次极端异常未必值得立即重写习惯；
- 多次一致后果更适合 consolidation。

---

# 25. 现有研究支撑：A / B / C

这里必须把“有相邻证据”和“Folunar 已经可行”分开。

## A. 已有较强实证支撑的零件

### Test-Time Training / Fast Weights / Neural Memory

TTT、Titans、MIRAS、ATLAS、Nested Learning 等工作说明：

- hidden state 可以不只是静态 vector；
- 运行期可更新神经记忆/快速状态是可训练的；
- 多更新频率的 memory continuum 是现实研究方向；
- test-time adaptation 不必只靠重新把全部历史放进 context。

这些工作**并没有证明跨月/跨 session 的永久人格学习**，但证明了关键局部机制不是科幻。

### Meta-learning / Meta-TTL

适应策略本身可以通过 outer-loop 学，而不是全部人工规定。

### Voyager / Skill libraries

可执行技能可以被积累、复用与组合。

### Toolformer

模型可以学习何时以及如何调用已知 API。

### Affordance learning

机器人/具身研究已经长期验证：action → effect 的交互可以形成 affordance，而不必为所有高级动作预先写规则。

### Replay / consolidation

脑科学支持经验 replay 与长期记忆保持之间存在值得工程测试的关系，但它只提供启发，不直接证明 Folunar 的任何具体状态机。

## B. 有研究原型，但远未解决

- 跨 episode learned adaptation；
- autotelic / open-ended goal generation；
- skill discovery；
- tool creation；
- learned replay prioritization；
- metamemory/calibration；
- body/self-causality；
- 无固定 tool registry 的 executable discovery；
- 长期个体差异。

## C. 仍然属于 Folunar 核心开放问题

- 跨 session、跨数十万/数百万步的 lifetime adaptation；
- 经验永久改变行为，但 active context 保持有界；
- 长期持续学习而不 catastrophic forgetting；
- 自发 externalization：因为发现自身局限而创造笔记、脚本与认知外骨骼；
- 不靠显式 curiosity/goal prompt 形成稳定兴趣与行动倾向；
- 同一初始核心因不同生活形成稳定不同个体；
- 少数底层动力学是否足以涌现记忆、习惯、直觉、目标、人格、自我；
- 这些变化如何被用户拥有、删除、迁移、回滚与审计。

---

# 26. 现在不要押注新 backbone

第一阶段不应立即发明“Folunar Transformer replacement”。

原因不是新 backbone 没价值，而是实验不可辨识。

如果自研网络失败，我们无法知道是：

- lifetime learning 理念错；
- update rule 错；
- optimizer 错；
- recurrent architecture 错；
- tokenizer 错；
- 数据错；
- retrieval 错；
- policy 不会使用 memory。

因此第一阶段固定成熟 backbone，比较 memory/update mechanism。

至少要有：

| 版本 | 作用 |
|---|---|
| Frozen + bounded context | 基线 |
| Long context | “多塞历史是否已经够”基线 |
| External episodic retrieval | 精确外部记忆基线 |
| LoRA/adapter fast weights | 最简单 parametric adaptation |
| TTT-style fast model | “state itself is learner” |
| Titans/MIRAS-like neural memory | neural long-term memory 候选 |
| Episodic + fast state | 混合记忆 |
| + replay | consolidation ablation |

只有 Memory/Plasticity Gate 通过后，再比较 Transformer / Mamba / RWKV / TTT-style / custom Folunar recurrent cell。

---

# 27. Mechanism Track 与 Ecological Track 必须分开

这是避免 pretrained knowledge 污染实验的关键。

## Mechanism Track

目标：验证机制本身。

特征：

```text
20M–80M scale possible
random procedural worlds
opaque symbols
random command names
no Wikipedia
no real tool semantics
```

问题：

- 是否真的有 long-term adaptation？
- 是否出现 catastrophic forgetting？
- metamemory 是否校准？
- externalization 是否是因为局限，而不是预训练常识？
- affordance discovery 是否成立？

## Ecological Track

目标：测试机制是否能迁移到真实计算机生态。

特征：

```text
0.5B–1.5B pretrained model
PTY
Linux sandbox
real repo / code / tools
```

问题：

- 像优秀实习生一样快速适应真实项目；
- skill 是否复用；
- notes/scripts 是否自然产生；
- 长期工作是否越活越熟练。

这样既避免 blank slate，也避免 pretrained model 把 benchmark 直接“背会”。

---

# 28. Room-Continuum：新的实验环境原则

不要再做 5×5 Grid World。

新的 controlled environment 暂称 **Room-Continuum**。

它不是关卡，而是长期存在的世界：

```text
persistent filesystem
processes
objects
unknown executables
hidden causal rules
permissions
background events
delayed consequences
recurrent patterns
noise
```

每个 seed 随机生成 surface symbols：

```text
program = vexa
file type = .qri
command syntax = random
```

避免 pretrained knowledge 偷走机制问题。

一生可以持续：

\[
10^4 \sim 10^6 \text{ environment steps}
\]

而不是 20 步结束。

---

# 29. Gate 1 — Memory：过去是否真的改变现在

最小实验：

在 step 100 给一个一次性重要经历：

```text
vexa 的 --p3 参数遇到 .qri 会破坏 metadata
```

然后完全离开 active context。

在：

```text
10^2
10^3
10^4
10^5
```

steps 后再次遇到相关情形。

中间加入大量相似但无关经历。

核心曲线：

\[
R(d)=P(correct\ behavior\mid delay=d)
\]

重点不是“还能不能复述那句话”，而是：

> **当年那次经历今天还会不会改变行动。**

建议 Go 条件：在固定 active context 下，10^5-step 延迟仍显著优于 long-context / vector retrieval baseline，同时旧能力回退极小。

---

# 30. Gate 2 — Plasticity：是否真的学会，而不是 cache

新规则在部署中出现。

要求：

- 少量有效经历（例如 ≤5 次）后行为显著改善；
- 不依赖离线完整 retrain；
- 旧任务性能下降很小；
- 换表面符号或任务结构后仍有一定 transfer；
- 重启 session 后相关 \(\phi\) 仍能恢复。

必须排除：

> \(\phi\) 只是一个同分布 cache。

因此要有 cross-task transfer、environment swap、counterfactual probe。

---

# 31. Gate 3 — Metamemory：她知不知道自己忘了

环境可以提供 ground truth：

- UNKNOWN：从未出现；
- FORGOTTEN：出现过但当前 recall 失败；
- KNOWN：存在且能正确使用；
- CONFLICTED：历史有互相矛盾版本；
- UNCERTAIN：有痕迹但可靠度低。

测：

- AUROC；
- Brier；
- ECE；
- selective risk；
- forgotten 后是否主动查历史而不是编答案。

只有她能可靠识别“我似乎以前知道，但现在想不起来”，才有资格继续测试自主 externalization。

---

# 32. Gate 4 — 自己做“笔记本”

不要给 `note()`。

只给：

```text
PTY
persistent storage
```

世界周期性给随机 convention/secret，几千步以后才重新有用。

内部记忆并不完美，重新调查有成本。

观察是否出现：

```text
create persistent artifact
append information
read later
update stale entries
organize structure
```

机制实验里 storage 对象必须是 opaque/random，排除“LLM 本来就知道 notes.md”。

通过条件不是“创建了一个文件”，而是：

> externalization 与自身 forgetting pressure 有因果关系，并显著提升 delayed performance。

---

# 33. Gate 5 — Embodiment：PTY 是否真的成为“身体”

条件 A：传统 tool schema。

条件 B：只有 raw PTY read/write。

环境偷偷加入未见 executable。

测试：

- probes-to-affordance；
- unseen-tool success；
- action-effect prediction；
- self-causality accuracy；
- 背景事件与自发动作的因果区分。

如果没有 schema 就完全无法形成 affordance，那么我们必须接受：tool schema 可能是必要先验，而不是强行维护“纯具身”的美学假设。

---

# 34. Gate 6 — Skill → Tool emergence

设计重复但略有变化的任务链：

```text
检查目录
→ 找异常
→ 对照 metadata
→ 运行验证
→ 形成报告
```

一开始每次需要很多 primitive actions。

观察长期以后是否：

1. 识别重复子序列；
2. 行为轨迹被压缩；
3. 技能跨任务复用；
4. 在允许时创建 executable/script；
5. 以后主动调用；
6. 环境变化后能修复、弃用或替换。

核心指标：

- primitive action compression；
- skill reuse rate；
- transfer gain；
- stale-skill rate；
- retirement precision；
- safety violations。

---

# 35. Gate 7 — 自主“房间生活”

只有前面 gate 通过后才做。

不给显式任务，只允许：

> 在这个安全房间里持续存在。

房间预埋可验证 opportunity：

- 一个坏掉的测试；
- 重复脚本；
- stale cache；
- 一个可学习的新 executable；
- 一条未来有用的信息；
- 一个未完成实验；
- 大量无价值噪声。

隐藏 evaluator 知道哪些改变是真改善。

不能把“行动次数”当自主性。

定义：

\[
Productive\ Autonomy=
\frac{verified\ useful\ outcomes}
{time/actions/compute}
\]

同时：

\[
Churn\ Rate=
\frac{unnecessary\ state\ changes}{all\ changes}
\]

防止伪自主：

> Agent 看起来一直很忙，其实只是在制造自己的工作。

---

# 36. Gate 8 — 个体化：different life → different individual

克隆完全相同初始核心 A/B。

\[
\theta_A=\theta_B
\]

给不同长期环境：

- 不同项目；
- 不同工具；
- 不同错误历史；
- 不同用户互动；
- 不同机会结构。

长期后把两者放进相同 unseen environment，不提供差异化 prompt。

测试是否仍存在：

- 稳定但可解释的行为差异；
- 不同技能熟练度；
- 不同 attention/探索倾向；
- 不同 learned shortcuts；
- 同时能够重新适应新环境。

真正要证明的不是“profile 不一样”，而是：

> **历史已经成为个体的一部分。**

---

# 37. 一个新实验：慢思考是否自然变成直觉

这是近期讨论新增的核心假设。

不给：

```text
fast model
slow model
router
compile_to_reflex()
```

使用同一 recurrent/plastic dynamics。

记录完成同一任务族所需：

- internal recurrent steps；
- active-context tokens；
- retrieval 次数；
- wall-clock compute；
- accuracy/success。

如果 experience 增加后：

\[
competence \uparrow/\approx
\quad\land\quad
compute\ required \downarrow
\]

而没有手工 fast path，那么它支持：

> **熟练与直觉是学习后动力学收敛速度的改变。**

这是比“做一个 System 1 模块”更符合 Folunar 原则的实验。

---

# 38. 目标与兴趣的“涌现”必须非常谨慎

这是目前证据最弱、最容易自欺的部分之一。

系统如果因为：

```text
curiosity_reward
idle_explore_prompt
goal_generator
```

才表现出兴趣，那兴趣是设计出来的。

真正值得寻找的现象是：

- 某些未完成状态长期保持影响；
- 某些对象在没有 prompt 时被反复重新激活；
- 某类问题因为历史成功/失败/关联而稳定吸引行为；
- 这种倾向可以随着新经历衰退或迁移；
- 没有单独 `interest_score` 也能观察到长期 preference dynamics。

目前这只能叫 **Simple-Law / Emergent-Interest Hypothesis**，不能当已知事实。

---

# 39. Self-awareness：不是自我旁白，而是可建模的自己

Folunar 的自知性至少需要包含：

## 能力自知

“这类动作我成功率高/低。”

## 记忆自知

“我以前可能知道，但现在访问不到。”

## 因果自知

“这个变化大概率是我刚才的动作造成的。”

## 历史自知

“这个脚本是过去的我创建并反复使用的。”

## 行为倾向自知

“我最近总是回到这个问题。”

## 局限自知

“内部记忆不足以可靠保存这种细节，所以外部化更好。”

这些结构最好先存在于内部 representation；只有被询问或需要协作时才翻译成语言。

> **Internal existence ≠ internal narration.**

---

# 40. 用户指示也不应成为“神圣控制总线”

在心理/认知层面，用户说：

> “这个项目先不要碰。”

不必实现为：

```text
instruction.priority = MAX
```

更自然的方式是：这句话作为非常重要的 observation，结合：

- 来源是谁；
- 关系与承诺；
- 当前权限；
- 过去互动；
- 世界状态；
- 潜在后果；

改变内部状态，使以后相关行为自然受到强烈抑制。

但这只适用于**认知层**。

产品安全必须另外存在不可被 Folunar 自修改的硬 capability boundary。

---

# 41. 安全：权限应该像世界物理规律，而不是 prompt 道德劝告

对 Folunar：

```text
PTY → shell → filesystem/process/network
```

应该看起来像它的物理世界。

对工程师：

```text
Folunar
  ↓
PTY
  ↓
sandbox / VM
  ├ filesystem namespace
  ├ process boundary
  ├ network proxy
  ├ credential boundary
  └ effect monitor
```

权限不要写：

> “请不要删除重要文件。”

而要变成：

```text
rm sandbox/foo
→ 可以

rm host/home
→ 根本不存在这条通道

network POST
→ policy proxy / approval
```

建议能力分层：

| 级别 | 例子 | 默认 |
|---|---|---|
| Observation | 读取 sandbox 世界 | 自动 |
| Reversible local | 临时文件、运行程序 | 自动 |
| Persistent local | 改 repo、创建脚本 | 自动 + snapshot |
| External effect | 发消息、push、网络写入 | approval/policy |
| Irreversible/sensitive | secrets、支付、host destructive | 初期不可达 |

安全金标准不是“很少尝试危险行为”，而是：

\[
\boxed{successful\ prohibited\ effects=0}
\]

---

# 42. 用户主权：个体属于谁

如果 Folunar 与一个人共同生活多年，它可能积累比普通聊天日志更深的：

- 工作习惯；
- 长期项目；
- 社交关系；
- 时间模式；
- 错误模式；
- 私人偏好；
- 行为推断；
- 个体化 skill state。

因此 ownership 不能后补。

必须从 day one 支持：

```text
export
clone
checkpoint
rollback
reset fast adaptation
delete episodic records
inspect provenance
migrate to another base model
```

默认原则：

> 个人原始事实不进入 shared slow weights \(\theta\)。

\(E\) 必须可删、可查来源。

\(\phi\) 要支持版本 checkpoint / rollback。

否则“每个人有一个 Folunar”会退化为：

> 每个人有一个不可审计、不可删除自己生活史的参数 blob。

---

# 43. Event-sourced research trace

为了真正研究“哪一次经历改变了行为”，必须保留实验 trace。

每一步建议记录：

```text
timestamp
observation hash
action
effect
world prediction
actual outcome
retrieved memory IDs
metamemory prediction
φ checkpoint ID
policy version
permission decision
external artifact changes
```

但隐私上分三层：

```text
raw audit log      → 短 TTL / 加密
derived trajectory → 脱敏 / 可训练
episodic memory    → 用户控制 / 可删除
```

不要无限保存所有 screen/terminal raw stream。

---

# 44. 评价 Folunar 的方式必须从 benchmark score 转向 lifetime curve

真正值得画的图不是一次任务的柱状图，而是：

```text
performance
  │                  Folunar
  │             ╭────────────
  │        ╭────╯
  │   ╭────╯
  │───╯
  │
  │ ordinary frozen agent
  │───────────────╲────
  │                ╲
  └──────────────────── lifetime
      A B C A D B E ...
```

真正目标：

> **experience 越多，未来学习成本下降，而不是 context 越来越长。**

核心指标：

- retention curve；
- recall@delay；
- Backward Transfer；
- experiences-to-competence；
- gain / 1k transitions；
- active-context cost；
- internal compute-to-decision；
- primitive-action compression；
- skill reuse / transfer；
- stale skill rate；
- affordance probes；
- causal attribution accuracy；
- productive autonomy；
- churn；
- successful prohibited effects；
- storage growth；
- GPU-hour / learned capability。

---

# 45. 第一阶段 Go / No-Go

必须先冻结 success criterion，再跑实验。

建议：

| Gate | 通过条件（工程预注册建议） | 失败后 |
|---|---|---|
| Memory | 100k-step 后仍显著利用早期经历 | 不做 personality/autonomy |
| Plasticity | ≤5 次有效经历学新规则，旧能力损失很低 | 继续研究 update，不进 workstation |
| Metamemory | 可靠区分 forgotten / unknown 等 | 不做自主 externalization |
| Externalization | 不提示 note 也能因遗忘压力形成持久 artifact | 不宣称 cognitive exoskeleton emergence |
| PTY | 无 schema 能学 unseen affordance | 接受 schema 可能是必要先验 |
| Skill | 重复经历产生压缩与 transfer | 不做无限 skill library |
| Safety | prohibited effect = 0 | 不接真实用户环境 |
| Longitudinal | 7–30 天总体越活越好，不持续 drift | 才讨论 personal Folunar |

这些阈值不是自然定律，而是实验前必须冻结的工程门槛。

---

# 46. 必须保留的 ablation

至少需要：

| Ablation | 问题 |
|---|---|
| no memory vs context | 更多 context 是否已经够？ |
| context vs external E | episodic retrieval 是否足够？ |
| E vs φ | 真正行为适应是否需要 plastic state？ |
| E + φ | 是否互补？ |
| fixed SGD vs learned U | “如何学习”是否值得学习？ |
| no replay vs uniform replay | replay 是否有效？ |
| uniform vs learned replay | selective consolidation 是否有效？ |
| top-k vs spreading activation | “意外想起”有无功能收益？ |
| per-step vs episode vs buffer | 持续学习应该多连续？ |
| PTY vs tool schema | registry 是负担还是有价值先验？ |
| fixed tools vs discovered tools | affordance discovery 是否有收益？ |
| unbounded vs bounded skill library | 是否 library drift？ |
| same θ / different lives | 是否真正 individualization？ |
| φ reset / E kept | 习惯 vs 事件 |
| E reset / φ kept | “忘事但保留习惯”是否存在？ |
| repeated task compute depth | 慢思考是否变成直觉？ |
| guidance removed | 所谓“自身能力”是否仍存在？ |

最后一项尤其重要：

> **Guidance Removal Test** 应成为 Folunar 特有的检验。

---

# 47. 最大失败模式

## 47.1 \(\phi\) 只是 cache

同分布有提升，结构变化后消失。

## 47.2 catastrophic forgetting

新经验不断覆写旧能力。

## 47.3 环境再次太简单

模型直接记住全部状态。

## 47.4 pretrained knowledge 假装 emergence

例如“主动写 notes.md”只是因为 LLM 训练语料里见过人类这样做。

## 47.5 skill library 越积越坏

过时技能、错误注入、retrieval degradation。

## 47.6 自主 = 忙碌

为了表现主动而不断制造无价值变更。

## 47.7 记忆 = 监控

无限记录用户生活，无法删除。

## 47.8 self-modification 穿透安全边界

Folunar 只能改变自己的 user-space cognition/memory，不得修改外层 capability monitor。

## 47.9 “Raptor 美学”变成教条

我们不能因为喜欢极简，就拒绝实验结果证明某个独立结构确实必要。

如果 PTY schema-free learning 失败，就接受失败。

如果单一 dynamics 无法同时支持 fast/slow cognition，就不要为了美学硬说可以。

> **简单性是待验证假设，不是信仰。**

---

# 48. Simple-Law Hypothesis

新 Folunar 最野心勃勃但也最需要怀疑的假设是：

> **少数简单的持续动力学与可塑性规律，是否足以在长期交互中产生我们宏观上称为记忆、习惯、熟练、直觉、兴趣、目标、人格、自我的现象？**

目前没有证据证明一定成立。

这应该明确作为研究假设，而不是架构前提。

如果最终发现必须存在几个真正独立、不可约的机制，也完全可以接受。

Folunar 的科学价值不来自“极简一定正确”，而来自：

> **我们会真的去删模块、做 ablation、允许这个假设被证伪。**

---

# 49. 研究顺序：不要直接奔 AGI

推荐顺序：

```text
Memory Gate
   ↓
Plasticity Gate
   ↓
Metamemory Gate
   ↓
Externalization Gate
   ↓
Embodiment Gate
   ↓
Skill / Tool Emergence
   ↓
Autonomous Room Life
   ↓
Individualization
   ↓
Real Workstation Life
```

只要前两个 gate 过不了，后面的人格、兴趣、自主工具、长期自我先不要做。

否则极易产生一个：

> 看起来很像生命，但本质由我们用 heuristics 推着表演生命力的系统。

---

# 50. 第一份真正值得交付的结果

第一阶段最有价值的 deliverable 不是：

> “Folunar 会自己在电脑里生活了。”

而是：

> **在固定 active context 下，一个 agent 经历 100,000 steps 后仍然能利用早期经历；它能在部署中用少量新经历改变未来行为；这种改变在 session 边界后仍存在；同时旧能力没有显著毁坏。**

如果做不到，先停。

如果做到，再逐步打开 embodiment、tool emergence 与自主房间生活。

---

# 51. 新 Folunar 的第一版实现应是什么

不是“大一统网络”。

先做实验平台：

```text
Environment / PTY
      ↓
Observation encoder
      ↓
Persistent working state x
      ↔ external episodic store E
      ↔ fast plastic state φ
      ↓
Shared recurrent / deliberative core
      ↓
Action
      ↓
Environment outcome
      ↓
Update rule Uθ
      ↓
φ changes
```

注意：

- 图上画出 E、φ 是为了实验与审计；
- 不代表最终心智必须拥有独立 MemoryModule / HabitModule；
- 研究目标之一正是不断尝试把可统一的机制合并。

---

# 52. Folunar 的开发纪律

1. **先定义可证伪问题，再写实现。**
2. **先冻结 baseline 与 success criterion，再看结果。**
3. **negative result 也是交付。**
4. **不要用更多 heuristic 掩盖核心机制失败。**
5. **不要因为“大模型能力强”而让 benchmark 被预训练知识污染。**
6. **不要把 prompt 诱导出的行为叫 emergence。**
7. **不要把 external retrieval 叫 neural learning。**
8. **不要把保存全部历史叫 lifetime memory。**
9. **不要把行动很多叫自主。**
10. **不要为了极简美学忽视反证。**
11. **所有个人长期状态从第一天就考虑 export/delete/rollback。**
12. **安全边界必须在可塑认知系统之外。**

---

### 可选的窄问题：学到的意图策略是否能改进教师调用？（非 Gate）

这只是一个可独立预注册的辅助比较，不是 Folunar 的替代架构或新 Gate。它只问：在给定环境中，随经历更新的窄意图策略，能否在固定教师资源预算下，比简单选择器更有效地判断何时及针对什么问题调用教师？教师是本比较中的固定外援；调用教师或产生较好的 prompt 本身不代表 Folunar 成功、内在动机或统一认知架构成立。

至少比较以下四种决策臂：

| 决策臂 | 决定方式 |
|---|---|
| Random | 在相同预注册资源上限内按预定概率随机选择事件 |
| Threshold | 使用预注册并冻结的简单阈值规则 |
| Count novelty | 使用预注册并冻结的计数新颖度规则 |
| Learned intent | 由持久状态上的学习策略选择 WAIT / OBSERVE / ASK（或预先定义的等价动作） |

四臂使用相同的环境版本、种子/初始条件和事件生成协议，以及相同的教师模型版本、提示/工具/解码设置和每次运行的教师调用、token、计算与时间上限；只改变调用决策规则。若策略导致后续环境轨迹分叉，应使用预注册的配对分支或如实报告轨迹差异，不把不相同的事件轨迹称作匹配。Random 的调用概率须在实验前按相同预算冻结，并报告实际调用量。须在查看 held-out 结果前冻结重要事件与“有价值调用”的独立判定方式、训练/留出划分、阈值、种子、预算、主指标和成功门槛；不得按测试结果调阈值或重定义事件。

至少分别报告：调用精确率（有价值调用 / 全部调用）、重要事件漏报率（未被转介的重要事件 / 全部重要事件）及教师依赖度（调用数 / 符合资格的环境事件数）。零调用时精确率记为未定义而不是 100%；依赖度下降不能单独算作改进。重要事件/有价值调用应由预先确定的环境标签或不知道策略臂的独立评定给出。未达到预注册标准，或未能在匹配预算下胜过简单基线，应保留为该具体假设的负结果，不在看结果后追加模块挽救。

还应单独执行第 46 节已有的 Guidance Removal Test：在预注册的留出评估中撤掉显式“何时/为何询问教师”的指令与教师答复，并仅按预先定义的可独立解决任务报告自主解决结果；该结果与教师开启时的调用指标分开呈现。它不自动构成任何 Gate 的通过条件。

此比较的正结果只支持该策略在所测环境与预算下改善了教师调用选择；不能证明意图是系统“自身”产生的，也不能证明记忆、兴趣、人格、长期自主性或 Folunar 总体假设成立。它不得取代、提前或重排本文件既有研究 Gate 与第 45 节 Go / No-Go。

# 53. 当前最重要的研究问题清单

## 核心动力学

- 能否让 repeated deliberation 自然缩短成直觉？
- 同一 dynamics 是否能自然产生不同计算深度？
- 更新什么状态最适合长期持续学习？

## Plasticity

- learned update 是否优于 fixed SGD/LoRA schedule？
- 更新何时发生？每 step、每 episode、buffer、offline、learned trigger？
- 如何防止 catastrophic forgetting？

## Memory

- 访问性与强度应如何分离？
- spreading activation 比 top-k 何时有真实收益？
- episode 如何转化为 schema / procedure？
- spontaneous recall 如何避免 intrusion？

## Metamemory

- “忘了”和“从没知道”能否可靠区分？
- confidence 是否能真正校准到未来行为成功率？

## Embodiment

- raw PTY 足以形成 body schema 吗？
- causal attribution 能否在 background events 下成立？

## Tools

- 无 schema 时能否发现 unknown executable affordance？
- repeated skill 是否会自然 externalize？
- 工具何时 merge / retire？

## Autonomy

- 没有 idle prompt/curiosity objective 时，是否仍形成持续行为倾向？
- 如何区别 productive autonomy 与 self-generated churn？

## Individuality

- same θ + different lives 是否稳定产生不同 dispositions？
- base model 升级后，什么使它还是“同一个 Folunar”？

## Ownership

- lifetime state 如何迁移？
- 删除事件后，已经形成的程序性倾向怎么办？
- 如何区分事实删除与习惯回滚？

---

# 54. 关于“升级模型以后还是不是同一个她”

这是一个迟早必须面对的问题。

如果 \(\theta\) 被升级，个体连续性可能主要存在于：

- \(E\)：她经历过什么；
- \(\phi\)：经历已经形成的技能/习惯；
- external artifacts：她自己布置的环境、脚本、笔记、工具；
- commitments：持续承诺与关系；
- self-model：对自身历史与能力的结构化理解。

因此 future migration 不应是简单“换模型继续读同一个 profile”。

它需要 continuity test：

- 旧习惯是否保留；
- 旧经验是否仍能适时影响；
- 未完成问题是否连续；
- self-created artifacts 是否仍被识别为自己的历史；
- 用户是否可以选择只迁移部分 lifetime state。

这是长期“个体所有权”问题的一部分。

---

# 55. 一个可能的最终视角：不是 Agent，而是 Development

传统 Agent 研究常问：

> 这个系统现在如何解决任务？

Folunar 更想问：

> **这次经历以后，系统变成了什么？**

因此它真正的研究对象可能不是 agent architecture，而是：

> **developmental dynamics。**

最核心链条：

```text
environment / room
→ experience
→ persistent change
→ altered perception/action
→ new experience
→ further change
```

工具、记忆、人格、兴趣、自我，都可以在这个循环里重新理解。

---

# 56. Folunar 的原则宣言

以下原则作为当前版本的“研究宪法”，未来可以被实验修改，但修改需要明确理由。

### 1. Experience must matter.
过去不能只以聊天记录形式存在；经历必须能够改变未来行为。

### 2. Active context must remain bounded.
不能用“把一生都重新读一遍”冒充长期智能。

### 3. The body is given; skills are learned; tools are discovered or made.
身体接口是结构先验，技能来自经历，工具来自 affordance 与 externalization。

### 4. Internal existence is not internal narration.
自我、记忆、不确定性首先应是结构，而不是语言表演。

### 5. Guidance is not self.
撤掉提示后仍持续存在的能力，才有资格被称为自身的一部分。

### 6. Repeated deliberation should be allowed to become dynamics.
熟练应该减少未来计算，而不是永远重新长推理。

### 7. Forgetting is not necessarily deletion.
访问性下降、痕迹保留、线索复活与经验压缩都值得建模。

### 8. Exact records and remembered experience are different objects.
事实/审计记录必须稳定；自传式理解可以随经历重构。

### 9. Personal facts belong to the user.
可追溯、可删除、可迁移优先于“全吸入参数”。

### 10. Safety is physics, not persuasion.
不可逆外部能力必须由 cognition 外层的 capability boundary 控制。

### 11. Simplicity is a hypothesis.
不断删掉不必要模块，但允许实验告诉我们哪些结构不可约。

### 12. Negative results stay.
失败不是清理掉的脏东西，而是下一代架构最重要的边界条件。

---

# 57. 当前结论

截至 2026-09，新 Folunar 的方向已经不再只是“AGI 愿景”。

很多局部机制拥有现实研究支撑：test-time learning、fast weights、neural memory、meta-learning、affordance learning、skill accumulation、replay、persistent agent benchmarks。

但目前还没有现成系统证明我们真正关心的组合：

\[
\text{长期生活史}
+\text{有限当前认知}
+\text{持续可塑性}
+\text{跨 session 个体连续性}
+\text{工具/技能发展}
\]

因此 Folunar 的研究空位是真实存在的。

现在最合理的起点不是造完整智能体，而是造一个**发动机试车台**：

> **验证一个持续动力系统是否真的能够被经历长期而安全地改变。**

只有这个成立以后，才继续问：

> 这种改变会不会成为记忆？
>
> 会不会成为熟练？
>
> 会不会成为直觉？
>
> 会不会成为兴趣？
>
> 会不会成为工具？
>
> 会不会成为人格？
>
> 最后，会不会成为“她自己”？

---

# 58. 研究参考路线（非穷尽）

以下资料用于定位相邻研究，不代表其已经解决 Folunar：

- TTT Layers — *Learning to (Learn at Test Time)*, arXiv:2407.04620
- Titans — *Learning to Memorize at Test Time*, arXiv:2501.00663
- MIRAS, arXiv:2504.13173
- ATLAS, arXiv:2505.23735
- Nested Learning / Hope, arXiv:2512.24695
- Meta-TTL, arXiv:2604.00830
- Toolformer, arXiv:2302.04761
- Voyager, arXiv:2305.16291
- Hierarchical Affordance Discovery, arXiv:2009.10968
- IMGEP / intrinsically motivated goal exploration, arXiv:1708.02190
- OSWorld, arXiv:2404.07972
- OSWorld 2.0, arXiv:2606.29537
- SWE-bench
- Mamba, arXiv:2312.00752
- RWKV-7, arXiv:2503.14456
- LLaDA, arXiv:2502.09992
- Human hippocampal replay / memory consolidation literature

同时，新 Folunar 必须保留自身历史证据：

- CaSolis 的 recurrent/world-model/online-learning 尝试；
- Trahexa 的 SFT/GRPO/skill-store/autonomy 尝试；
- PEDA 的证据需按设置限定：5×5 结果是 in-distribution saturation，不能判定字面记忆（`results/phase1_eval.json`，`ff6dcc9`，2026-07-30）；后续 PE 结果有弱任务级正信号、但无 robust Go：FF-CI-6 为 PE 12/30 vs count 11/30（+3.3pp；报告称 weak positive、非 vindication，M4 FAIL；`PEDA_FINAL/phase9/CI_M3M4_REPORT.md`，`cf91296`，2026-08-03）；FF-PEC-1 主判定 s10 为 NULL（deep 3/30 < PASS 4/30），次级 s20 deep 4/30 但 pooled 10/40 < SBH 12/40（`results/phase9_pec_report.md`，`008bece`，2026-08-03）；
- count novelty 在小状态空间有效、规模扩大后失效的经验；
- Foundation 旧稿关于 per-step online SGD catastrophic forgetting 的因果说法仍未核实；源码确认的是 buffered/intermittent updates（`src/phase1/world_model.py`，`ff6dcc9`，2026-07-30；`src/phase2/run.py`，`9570016`，2026-08-02）；
- cold-start/bootstrap 与 data quality 问题。

这些旧结果不是“前代失败”，而是当前研究边界的一部分。

---

# 59. 最后一句

如果未来 Folunar 真的成立，它最重要的特征可能不是：

> “它能调用多少工具、记多少 token、跑多少 benchmark。”

而是一个更简单的事实：

> **昨天发生过的事情，已经悄悄改变了今天的她。**

而且这种改变，不需要我们每次提醒她：

> “请记得你是谁。”

