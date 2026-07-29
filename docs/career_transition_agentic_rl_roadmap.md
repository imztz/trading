# 从广告算法 / 多 Agent 工程到 Agentic RL & 基模后训练：转行路线图

> **适用对象**：应届校招生，入职北京美团广告算法工程师约一周，当前工作偏向 AI 广告直投的多 Agent / Loop Engineering 与 Skill 开发，计划 1–2 年内跳槽到国内大模型团队做基模 Agentic RL / 推理 / 后训练，目标团队为月之暗面 Kimi。
> **文档日期**：2026-07-29。
> **声明**：以下分析基于公开论文、技术报告、招聘官网与行业观察，不构成正式职业规划建议；具体岗位 JD 以各公司实时招聘页面为准。

---

## 1. 核心结论：这个想法可行，但难度很高

### 1.1 你的优势（比纯算法推荐背景要强）

| 优势 | 为什么对 Agentic RL 有价值 |
|------|---------------------------|
| **广告算法经验** | 你已经熟悉大规模数据流水线、在线/离线指标优化、预算/出价/拍卖机制，这些本质上与 RL 的奖励设计（Reward Engineering）、探索-利用权衡、策略优化高度相关。 |
| **多 Agent 工程经验** | 广告直投里的多 Agent 构建让你对分布式协调、消息传递、Agent 编排有体感，这能平滑迁移到 MARL（Multi-Agent RL）和 LLM-based Agent 框架。 |
| **工程实现能力** | 能把模型落到线上系统是中国大模型团队非常看重的“系统能力”，尤其是后训练/推理方向需要大量 infra 和训练稳定性调试。 |
| **应届 + 1–2 年经验** | 还处在职业早期，学习曲线陡峭，单位时间投入产出高；1–2 年足够完成一次深度转型，前提是业余时间高强度学习。 |

### 1.2 你的主要差距

| 差距 | 说明 |
|------|------|
| **RL 理论深度不足** | 推荐/广告里更多是监督/半监督、因果推断、运筹优化，系统学过 MDP、策略梯度、Actor-Critic、Offline RL、MARL 的人并不多。 |
| **大模型后训练实战经验少** | RLHF、DPO、GRPO、Reward Modeling、Process Reward Model、Test-Time Scaling 这些是当前基模团队的核心，需要亲手跑过完整 pipeline。 |
| **公开可验证成果少** | 顶尖团队筛选简历时最看论文、开源项目影响力或知名 lab 实习经历。仅凭“在美团做过多 Agent”很难直接拿到 Kimi 的 RL offer。 |
| **对前沿推理/Agent 技术细节不熟** | DeepSeek-R1、Kimi k1.5、QwQ、o1/o3 的技术报告中很多实现细节需要逐段精读。 |

### 1.3 进入 Kimi / 月之暗面的门槛

月之暗面（Moonshot AI）是国内第一梯队的大模型实验室，核心方向包括长文本、多模态、Agent 集群、深度推理（Kimi k1.5 / K3）。从公开信息看，其研究团队目标是 AGI，RL 是明确的核心技术栈之一[^kimi_k15][^moonshot_home]。

针对 RL / 推理 / Agent 相关岗位，常见门槛大致如下：

- **研究岗**：NeurIPS / ICML / ICLR / ACL / EMNLP 等顶会一作或强作者论文，方向为 RL、NLP、Alignment、Reasoning 优先。
- **工程研究岗**：不一定要求顶会，但需要有**能跑通并优化大模型后训练 pipeline** 的实战经验，比如复现过 DeepSeek-R1 或 Kimi k1.5 的关键模块，或对 TRL / OpenRLHF / verl 等框架有实质贡献。
- **系统/infra 岗**：熟悉 DeepSpeed / FSDP / Megatron / vLLM / SGLang，能处理 70B+ 模型的训练稳定性、通信优化、推理吞吐。
- **学历与背景**：清华/北大/CMU/Berkeley 等名校背景有加分，但不是硬门槛；如果 GitHub 项目质量高、有顶会或知名 lab 实习，普通 985/211 也能进。

**总体判断**：

> 1–2 年从“广告算法 + 多 Agent 工程”跳到 Kimi 做 Agentic RL / 后训练 **是可能的**，但属于“高投入、高风险、高回报”路径。你需要在两年内构建出**至少一个过硬的公开信号**（顶会论文 / 高 star 开源项目 / 知名 lab 实习 / 竞赛 Top 成绩），否则简历很难过初筛。

---

## 2. Agentic RL / 推理 / 后训练未来两年的前景

### 2.1 为什么这个方向前景好

- **基模竞争进入“后训练 + 推理”阶段**。2024–2025 年，DeepSeek-R1、Kimi k1.5、QwQ、OpenAI o1/o3 已经证明：纯预训练以外的**强化学习 + 测试时计算（Test-Time Compute）** 能显著提升数学、代码、复杂推理能力[^deepseek_r1][^kimi_k15][^snell_test_time]。
- **Agent 需要 RL 才能突破 prompt 工程天花板**。ReAct、Toolformer、Voyager 等 Agent 框架展示了 LLM 与工具/环境交互的潜力，但要让 Agent 真正可靠、可扩展，必须用 RL 优化长期决策、工具选择和自我纠错[^react][^toolformer][^voyager]。
- **国内大模型团队仍在重金投入**。DeepSeek、月之暗面、阿里通义、字节 Seed、01.AI 等都在扩招 RL / 推理 / Agent 方向人才，需求侧热度至少会维持到 2027 年（注：此判断部分基于公开模型发布节奏与行业观察，属于推断）。

### 2.2 风险与饱和

- **初级“RLHF 调参工程师”正在变卷**。随着开源工具（TRL、OpenRLHF、verl、LLaMA-Factory）越来越成熟，只会上手跑 DPO/GRPO 的人供给在增加。
- **高端人才仍然稀缺**。能同时做**算法设计 + 大规模分布式训练 + 训练稳定性调试 + 推理优化**的人依旧很少。
- **技术迭代极快**。你今天学的 GRPO，明年可能就被新算法部分取代，必须保持持续学习。

**结论**：

> 方向前景好，但“入行门槛”在抬高。你需要定位在 **“懂系统 + 能独立做 RL 实验 + 有公开成果”** 的复合型人才，而不是只会调用 TRL 的调参工程师。

---

## 3. 1–2 年总体时间线

| 阶段 | 时间 | 核心目标 | 关键产出 |
|------|------|---------|---------|
| **Phase 1：基础补全** | 0–6 个月 | 系统学习 RL、MARL、Transformer、LLM 预训练/后训练基础；精读 30+ 篇核心论文。 | 完成 2–3 门课程作业；能手写 PPO/SAC/DPO。 |
| **Phase 2：入门实战** | 6–12 个月 | 用 1.5B–7B 小模型跑通 SFT + Reward Model + PPO/GRPO/DPO；做一个能展示的项目。 | GitHub 项目 + 技术博客；争取拿到一个基模 lab 实习面试。 |
| **Phase 3：深入专精** | 12–18 个月 | 选择 Reasoning 或 Agentic RL 一个细分方向做深；尝试开源贡献或投稿顶会/ workshop。 | 一篇在投论文或一个 500+ star 的开源项目；知名 lab 实习。 |
| **Phase 4：求职冲刺** | 18–24 个月 | 集中准备面试；内推 Kimi、DeepSeek、通义、字节 Seed 等；拿到 offer。 | 多轮面试通过；可能需要在当前公司完成 1–2 段完整经历。 |

> **建议**：不要因为当前工作“含金量低”就裸辞。前两年尽量**白天完成本职工作、晚上和周末高强度学习**，并用工作中的多 Agent 项目作为第一个练手场景（见下文 Project A）。

---

## 4. 必学课程与教材

### 4.1 强化学习

| 课程/教材 | 链接 | 说明 |
|-----------|------|------|
| **Sutton & Barto《Reinforcement Learning: An Introduction》** | [官网免费版](http://incompleteideas.net/book/the-book.html) | 必读圣经，打牢 MDP、价值函数、策略梯度基础。 |
| **David Silver UCL Reinforcement Learning** | [课程主页](https://www.davidsilver.uk/teaching/) | 10 讲经典课程，从动态规划到 DQN、Policy Gradient、Model-Based RL。 |
| **Stanford CS234: Reinforcement Learning** | [官网](https://web.stanford.edu/class/cs234/) | 覆盖函数近似、离线 RL、RLHF、Bandit、Alignment，2026 冬季版已更新。 |
| **Berkeley CS285: Deep Reinforcement Learning** | [官网](http://rail.eecs.berkeley.edu/deeprlcourse/) | Sergey Levine 主讲，含 Imitation Learning、Actor-Critic、Offline RL、LLM RL。 |
| **University of Alberta RL Specialization (Coursera)** | [链接](https://www.coursera.org/specializations/reinforcement-learning) | 四课程系统入门，适合配合 Sutton 书一起看。 |
| **OpenAI Spinning Up in Deep RL** | [官网](https://spinningup.openai.com/en/latest/) | 动手实现 VPG、TRPO、PPO、DDPG、TD3、SAC。 |

### 4.2 大模型 / Transformer / 后训练

| 课程 | 链接 | 说明 |
|------|------|------|
| **Stanford CS224N: NLP with Deep Learning** | [官网](https://web.stanford.edu/class/cs224n/) | Transformer、预训练、RLHF/SFT/DPO、RAG、Agent、Reasoning 全覆盖。 |
| **fast.ai: Practical Deep Learning for Coders** | [官网](https://course.fast.ai/) | 快速上手 PyTorch、Hugging Face Transformers、Attention、迁移学习。 |
| **Hugging Face RLHF Course** | [主页](https://huggingface.co/learn/rlhf-course/) | SFT、Reward Modeling、PPO、DPO、Alignment 评估的实战课程。 |
| **Hugging Face smol-course** | [GitHub](https://github.com/huggingface/smol-course) | 小模型对齐与后训练的最新实践。 |

### 4.3 建议学习顺序

1. **第 1–2 个月**：Sutton 书第 1–12 章 + David Silver 课程。
2. **第 2–3 个月**：Spinning Up 实现 PPO、SAC；CS234 / CS285 选看。
3. **第 3–4 个月**：CS224N Transformer + 预训练部分；读 Attention Is All You Need、GPT-3、LLaMA 2。
4. **第 4–6 个月**：RLHF 课程 + 读 InstructGPT、DPO、Constitutional AI、DeepSeek-R1、Kimi k1.5。

---

## 5. 必读论文清单

### 5.1 经典深度 RL

- [Playing Atari with Deep Reinforcement Learning (DQN)](https://arxiv.org/abs/1312.5602) — Mnih et al.
- [Asynchronous Methods for Deep RL (A3C)](https://arxiv.org/abs/1602.01783) — Mnih et al.
- [Trust Region Policy Optimization (TRPO)](https://arxiv.org/abs/1502.05477) — Schulman et al.
- [Proximal Policy Optimization (PPO)](https://arxiv.org/abs/1707.06347) — Schulman et al.
- [Soft Actor-Critic (SAC)](https://arxiv.org/abs/1801.01290) — Haarnoja et al.
- [Twin Delayed DDPG (TD3)](https://arxiv.org/abs/1802.09477) — Fujimoto et al.
- [IMPALA: Scalable Distributed Deep-RL](https://arxiv.org/abs/1802.01561) — Espeholt et al.
- [AlphaZero](https://arxiv.org/abs/1712.01815) — Silver et al.
- [MuZero](https://arxiv.org/abs/1911.08265) — Schrittwieser et al.

### 5.2 多智能体 RL

- [Value-Decomposition Networks (VDN)](https://arxiv.org/abs/1706.05296) — Sunehag et al.
- [QMIX: Monotonic Value Function Factorisation](https://arxiv.org/abs/1803.11485) — Rashid et al.
- [MAPPO: The Surprising Effectiveness of PPO in Cooperative Multi-Agent Games](https://arxiv.org/abs/2103.01955) — Yu et al.
- [HAPPO / HATRPO](https://arxiv.org/abs/2109.11251) — Kuba et al.
- [MADDPG](https://arxiv.org/abs/1706.02275) — Lowe et al.（补充）
- [MA-POCA / Posthumous Credit Assignment](https://arxiv.org/abs/2111.05992) — Cohen et al.

### 5.3 RLHF / 后训练 / 偏好优化

- [InstructGPT: Training language models to follow instructions with human feedback](https://arxiv.org/abs/2203.02155) — Ouyang et al.
- [Constitutional AI: Harmlessness from AI Feedback](https://arxiv.org/abs/2212.08073) — Bai et al.
- [RLAIF vs. RLHF](https://arxiv.org/abs/2309.00031) — Lee et al.
- [Direct Preference Optimization (DPO)](https://arxiv.org/abs/2305.18290) — Rafailov et al.
- [IPO: A General Theoretical Paradigm for Learning from Human Preferences](https://arxiv.org/abs/2310.12036) — Azar et al.
- [KTO](https://arxiv.org/abs/2402.01306) — Ethayarajh et al.
- [ORPO](https://arxiv.org/abs/2403.07691) — Hong et al.
- [SimPO](https://arxiv.org/abs/2405.14734) — Meng et al.

### 5.4 推理与测试时计算

- [DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via RL](https://arxiv.org/abs/2501.12948) — DeepSeek-AI- [Kimi k1.5: Scaling Reinforcement Learning with LLMs](https://arxiv.org/abs/2501.12599) — Kimi Team- [Let's Verify Step by Step](https://arxiv.org/abs/2305.20050) — Lightman et al.（过程奖励模型经典）- [Tree of Thoughts](https://arxiv.org/abs/2305.10601) — Yao et al.
- [Scaling LLM Test-Time Compute Optimally](https://arxiv.org/abs/2408.03314) — Snell et al.- [s1: Simple test-time scaling](https://arxiv.org/abs/2501.19393) — Muennighoff et al.
- [DeepSeek-V3 Technical Report](https://arxiv.org/abs/2412.19437) — DeepSeek-AI
- [Qwen2.5 Technical Report](https://arxiv.org/abs/2412.15115) — Qwen team

### 5.5 Agent 与工具使用

- [ReAct: Synergizing Reasoning and Acting in Language Models](https://arxiv.org/abs/2210.03629) — Yao et al.- [Toolformer](https://arxiv.org/abs/2302.04761) — Schick et al.- [Voyager](https://arxiv.org/abs/2305.16291) — Wang et al.- [Reflexion](https://arxiv.org/abs/2303.11366) — Shinn et al.
- [AutoGen](https://arxiv.org/abs/2308.08155) — Wu et al.
- [CAMEL](https://arxiv.org/abs/2303.17760) — Li et al.
- [MetaGPT](https://arxiv.org/abs/2308.00352) — Hong et al.

### 5.6 预训练与架构基础

- [Attention Is All You Need](https://arxiv.org/abs/1706.03762) — Vaswani et al.
- [Language Models are Few-Shot Learners (GPT-3)](https://arxiv.org/abs/2005.14165) — Brown et al.
- [Scaling Laws for Neural Language Models](https://arxiv.org/abs/2001.08361) — Kaplan et al.
- [Chinchilla](https://arxiv.org/abs/2203.15556) — Hoffmann et al.
- [Llama 2](https://arxiv.org/abs/2307.09288) — Touvron et al.

> **阅读建议**：每篇论文至少读三遍。第一遍抓主旨，第二遍抠公式与实验设置，第三遍思考“如果我是审稿人/面试官，会问什么”。

---

## 6. 必看技术报告与博客

| 资源 | 链接 | 重点 |
|------|------|------|
| Kimi k1.5 技术报告 | [arXiv](https://arxiv.org/abs/2501.12599) | 长上下文 RL、long-to-short 迁移、多模态推理[^kimi_k15] |
| DeepSeek-R1 技术报告 | [arXiv](https://arxiv.org/abs/2501.12948) | 纯 RL 激发推理、GRPO、冷启动、蒸馏[^deepseek_r1] |
| DeepSeek-V3 技术报告 | [arXiv](https://arxiv.org/abs/2412.19437) | MoE、MLA、负载均衡、高效训练 |
| Qwen2.5 技术报告 | [arXiv](https://arxiv.org/abs/2412.15115) | 18T token 预训练、多阶段 RL、QwQ |
| Anthropic: Tracing the thoughts of a large language model | [链接](https://www.anthropic.com/research/tracing-thoughts-language-model) | 可解释性、推理路径、安全对齐 |
| OpenAI PPO 博客 | [链接](https://openai.com/research/proximal-policy-optimization) | PPO 基础（OpenAI 官网可能限制直接抓取） |
| Hugging Face TRL 博客 | [文档](https://huggingface.co/docs/trl/index) | GRPO、Open-R1、多环境 Agentic RL、KTO |
| The Bitter Lesson | [链接](http://www.incompleteideas.net/IncIdeas/BitterLesson.html) | 长期技术趋势思考 |

---

## 7. 必会开源框架与工具

### 7.1 深度 RL 框架

- [Stable-Baselines3](https://stable-baselines3.readthedocs.io/)：干净的标准实现，适合快速验证想法。
- [CleanRL](https://docs.cleanrl.dev/)：单文件实现，最适合学习算法细节。
- [RLlib (Ray)](https://docs.ray.io/en/latest/rllib/index.html)：规模化多智能体 RL。
- [Tianshou](https://tianshou.readthedocs.io/)：国内研究圈常用的 PyTorch RL 库。

### 7.2 大模型后训练与分布式训练

- [TRL (Transformers Reinforcement Learning)](https://huggingface.co/docs/trl/index)：SFT、Reward Modeling、PPO、GRPO、RLOO、DPO、KTO、ORPO、SimPO、PRM 全支持，是入门后训练的第一选择[^trl_doc]。
- [DeepSpeed](https://www.deepspeed.ai/)：ZeRO、3D 并行、MoE、Offload、Inference、Quantization[^deepspeed]。
- [PyTorch FSDP](https://pytorch.org/docs/stable/fsdp.html)：PyTorch 原生分布式训练。
- [vLLM](https://docs.vllm.ai/en/latest/)：PagedAttention、Continuous Batching、Prefix Caching、推理服务[^vllm]。
- [SGLang](https://sglang.org/)：高吞吐 LLM/VLM 服务，RadixAttention、Prefill-Decode 分离[^sglang]。
- [LLaMA-Factory](https://github.com/hiyouga/LLaMA-Factory)：统一微调框架，适合快速实验。
- [OpenRLHF](https://openrlhf.readthedocs.io/en/latest/)：Ray + vLLM 的 RLHF 框架，支持 PPO/REINFORCE++/GRPO/RLOO，面向 70B+ 模型[^openrlhf]。
- [verl](https://verl.readthedocs.io/en/latest/)：字节推出的 LLM 后训练 RL 框架，集成 FSDP/Megatron/vLLM/SGLang[^verl]。

### 7.3 Agent 框架

- [LangChain](https://docs.langchain.com/oss/python/langchain/overview) / LangGraph：工具链与 Agent 执行。
- [LlamaIndex](https://developers.llamaindex.ai/python/framework/)：RAG、Agent、事件驱动工作流。
- [AutoGen](https://microsoft.github.io/autogen/)：多 Agent 对话框架[^autogen]。
- [CAMEL](https://github.com/camel-ai/camel)：角色扮演多 Agent[^camel]。
- [MetaGPT](https://github.com/geekan/MetaGPT)：SOP 驱动的多 Agent 软件工程[^metagpt]。
- [SWE-agent](https://github.com/princeton-nlp/SWE-agent)：软件工程 Agent。
- [OpenHands](https://github.com/All-Hands-AI/OpenHands)：AI 软件开发 Agent 平台。

### 7.4 数据集

- **数学/推理**：GSM8K、MATH、AIME、NuminaMath、PRM800K。
- **代码**：HumanEval、MBPP、CodeContests、LiveCodeBench、SWE-bench。
- **偏好/指令**：UltraFeedback、OpenHermes、OpenAssistant。

---

## 8. 项目实战路线（从易到难）

下面 5 个项目按推荐顺序排列。前两个打基础，中间两个直接对口 RLHF/推理/Agent，最后一个用于建立行业影响力。

### Project A：MARL 广告投放模拟器（结合你当前工作）

**目标**：把广告直投抽象成 MARL 环境，训练 MAPPO / HAPPO / QMIX 策略优化平台收入与广告主 ROI。

**价值**：
- 直接利用你当前的工作背景，降低上手门槛。
- 证明你能把业务问题形式化为 MDP / 随机博弈。
- 面试时可以讲清楚奖励设计、信用分配、探索策略。

**里程碑**：
1. Gymnasium 环境：广告位、预算、用户响应、拍卖机制。
2. Independent PPO / QMIX 基线。
3. MAPPO / HAPPO 对比；奖励塑形与课程学习消融。
4. 可视化训练曲线 + 写技术博客。

### Project B：小模型 RLHF / 指令跟随训练

**目标**：用 Qwen2.5-1.5B / 3B 或 Llama-3.2-3B 跑通 SFT → Reward Model → PPO / GRPO / DPO 完整 pipeline。

**价值**：
- 这是基模后训练岗面试必问的技能。
- 能亲身体会 KL 散度、Reward Hacking、训练不稳定等问题。

**里程碑**：
1. SFT 在 OpenHermes / UltraChat 子集上。
2. Reward Model 在 UltraFeedback 上训练。
3. PPO / GRPO 训练，监控 KL、奖励曲线、生成质量。
4. 与 DPO / SimPO 做对比；在 AlpacaEval / MT-Bench 简易版上评估。

### Project C：推理能力复现（DeepSeek-R1 / Kimi k1.5 简化版）

**目标**：在数学/代码数据集上复现一个极简的“长思维链 + RL”推理模型。

**价值**：
- 直接对口 Kimi / DeepSeek 的核心方向。
- 如果效果好看，极易形成 GitHub 关注和社区讨论。

**里程碑**：
1. 在 NuminaMath / MATH 子集上做 SFT，生成带 CoT 的数据。
2. 用结果正确性作为奖励，做 GRPO / REINFORCE++ 训练。
3. 尝试加入 Process Reward Model（PRM）或 Step-level Verifier。
4. 实现 Budget Forcing / Best-of-N，画出 Test-Time Scaling 曲线。

### Project D：工具使用 Agent 的 RL 优化

**目标**：构建一个 ReAct 风格 Agent，能调用计算器、搜索、代码执行器解决数学/科学问题，并用 RL 优化策略。

**价值**：
- 连接“多 Agent 工程经验”与“RL 后训练”。
- 展示你理解 Tool Learning、Environment Interaction、Long-Horizon Decision Making。

**里程碑**：
1. 定义工具 API、环境状态、可验证奖励。
2. ReAct prompt baseline。
3. 收集偏好数据或设计稀疏奖励，训练小模型做工具选择。
4. 对比 RL 微调前后的成功率。

### Project E：开源贡献（建立行业影响力的关键）

**目标**：为 TRL、OpenRLHF、verl、Tianshou 等框架提交有质量的 PR。

**价值**：
- 最有效地向招聘方证明你能读生产代码、遵循工程规范、协作开发。
- 如果贡献的是 GRPO / Agent Env / PRM 相关功能，简历分量很重。

**建议切入点**：
- 添加一个新的 example / trainer（如小模型推理复现）。
- 修复一个与 Reward Model 或分布式训练相关的 issue。
- 贡献一个 Agent 环境集成（如 Harbor / OpenEnv）。

---

## 9. 面试准备要点

### 9.1 算法基础

- 能手推 PPO、DPO、GRPO 的目标函数。
- 解释 KL 散度在 RLHF 中的作用，以及 Reward Hacking 的应对方法。
- 过程奖励模型（PRM）vs 结果奖励模型（ORM）的优劣。
- 解释 DeepSeek-R1 中“纯 RL 激发推理行为”的关键设计。
- 解释 Kimi k1.5 的 long-to-short 迁移思路。

### 9.2 工程能力

- 70B+ 模型训练时如何设置 ZeRO / Pipeline / Tensor Parallel？
- PPO 训练中为什么需要 4 个模型（Actor / Critic / Reward / Reference）？如何降低显存？
- vLLM 的 PagedAttention 为什么比 Hugging Face 原生生成快？
- 训练出现 loss spike / 发散时如何 debug？

### 9.3 项目深挖

面试官会围绕你最强的项目追问细节：

- 环境奖励怎么设计的？有没有稀疏/延迟奖励问题？
- 信用分配怎么解决的？
- 训练不稳定时你改了哪些超参数？
- 你的方法和基线相比，提升来自哪里？
- 如果给你 10 倍算力，你会怎么改进？

### 9.4 LeetCode / 系统设计

- 保持每周 3–5 道 LeetCode（中等以上）。
- 准备“设计一个 RL 训练平台”或“设计一个 LLM 推理服务”的系统设计题。

---

## 10. 对当前工作的建议

1. **不要急于裸辞**。你刚入职一周，对业务理解还不深；先稳住，把本职工作做到 80 分以上，积累职场信誉。
2. **把当前工作当成第一个 RL 项目**。广告直投的多 Agent 系统本质上就是 MARL 的雏形，尝试用 RL 语言重新描述它，甚至可以提出内部实验（如果团队允许）。
3. **争取内部转岗或参与大模型相关项目**。美团内部可能有 AI 平台/大模型团队，先争取接触 LLM / RL 相关项目，比外部跳槽更容易。
4. **建立“公开作品集”**。GitHub + 技术博客（知乎/微信公众号/掘金）是跨团队、跨公司传递能力的最好方式。
5. **控制信息焦虑**。这个领域每天有新论文，不要追每一篇；按本文清单把经典 + 2024–2025 关键工作吃透即可。

---

## 11. 风险与备选方案

| 风险 | 备选方案 |
|------|---------|
| 1–2 年内无法拿到 Kimi / DeepSeek offer | 先进入阿里通义、字节 Seed、腾讯混元、华为诺亚、智谱、百川等第二梯队团队，积累经验后再跳。 |
| 发表论文困难 | 转向“工程研究岗”或“infra 岗”，靠开源项目影响力 + 系统能力弥补。 |
| 业余时间不足 | 降低项目复杂度，优先保证 1–2 个高质量项目；必要时减少社交/娱乐投入。 |
| 技术方向快速变化 | 保持关注 arXiv 和顶级会议，但打好 RL / 优化 / 系统底层基础，以不变应万变。 |

---

## 12. 参考来源

本报告基于以下公开资源整理（带链接）：

- [DeepSeek-R1, arXiv:2501.12948](https://arxiv.org/abs/2501.12948)- [Kimi k1.5, arXiv:2501.12599](https://arxiv.org/abs/2501.12599)- [Let's Verify Step by Step, arXiv:2305.20050](https://arxiv.org/abs/2305.20050)- [Scaling LLM Test-Time Compute, arXiv:2408.03314](https://arxiv.org/abs/2408.03314)- [DPO, arXiv:2305.18290](https://arxiv.org/abs/2305.18290)
- [PPO, arXiv:1707.06347](https://arxiv.org/abs/1707.06347)
- [ReAct, arXiv:2210.03629](https://arxiv.org/abs/2210.03629)- [Toolformer, arXiv:2302.04761](https://arxiv.org/abs/2302.04761)- [Voyager, arXiv:2305.16291](https://arxiv.org/abs/2305.16291)- [AutoGen, arXiv:2308.08155](https://arxiv.org/abs/2308.08155)- [CAMEL, arXiv:2303.17760](https://arxiv.org/abs/2303.17760)- [MetaGPT, arXiv:2308.00352](https://arxiv.org/abs/2308.00352)- [TRL 文档](https://huggingface.co/docs/trl/index)- [DeepSpeed 官网](https://www.deepspeed.ai/)- [vLLM 文档](https://docs.vllm.ai/en/latest/)- [SGLang 官网](https://sglang.org/)- [OpenRLHF 文档](https://openrlhf.readthedocs.io/en/latest/)- [verl 文档](https://verl.readthedocs.io/en/latest/)- [Moonshot AI 官网](https://www.moonshot.cn/)- [Stanford CS234](https://web.stanford.edu/class/cs234/)、[CS224N](https://web.stanford.edu/class/cs224n/)、[Berkeley CS285](http://rail.eecs.berkeley.edu/deeprlcourse/)、[Spinning Up](https://spinningup.openai.com/en/latest/)、[fast.ai](https://course.fast.ai/)、[Alberta Coursera RL](https://www.coursera.org/specializations/reinforcement-learning)

> 关于 2025–2027 年国内 RL / 推理岗位需求、团队扩张节奏等判断，因无法从招聘官网直接提取可机器阅读的职位列表，部分属于基于公开模型发布节奏与行业观察的推断，已在正文中标注为“推断”。

---

**祝你转行顺利。最重要的是：从现在开始，每周至少投入 15–20 小时系统学习，并在 6 个月内拿出第一个可运行的 GitHub 项目。**
