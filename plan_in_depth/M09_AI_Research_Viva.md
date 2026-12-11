# M9 — AI Research Viva

> **Master plan reference:** §35 · **Phase:** 2 · **Owner:** E1 · **Ports:** API 8109, web 5209 (PORTS.txt, unchanged)
> **Depends on:** M01 (resume), M03 (GitHub), M04 (skill graph), M05 (question bank), M06 (the interview room), M11 (voice), M13 (scoring), M15 (company guider), M21 (Rovix) · **Feeds:** M04, M13, M22, M24
> **Revision 2, 11 Dec 2026.** Was "ML / Research Viva & Project Interrogation". Renamed and re-scoped: this module now prepares a student for **AI research labs and AI roles**: the deep-learning and modern-AI core, how those labs interview, and what is happening in AI this week. The project interrogation of Revision 1 survives as one of six rounds (§7.1).

---

## 0. What changed, and why

Revision 1 examined a student's own ML project: baseline, split, leakage, derivations. That is still valuable, and it stays (§7.1). But the students who come to WePrepare for an AI role are not interviewing for "an ML project viva". They are interviewing with:

- **AI research labs inside companies:** Bosch Center for AI (Bengaluru), the Cognizant AI Lab (its India lab opened in Bengaluru in December 2025), IBM Research India (Bengaluru, Gurgaon), Microsoft Research India, Google DeepMind and Google Research India, Samsung R&D Institute (Bengaluru), Adobe Research India.
- **Indian foundation-model builders:** Sarvam AI, BharatGen (IIT Bombay), AI4Bharat (IIT Madras), Wadhwani AI.
- **AI roles in services companies:** Cognizant, TCS, Infosys and others now hire for "AI engineer" and "GenAI engineer" roles, where the questions are about agents, RAG and evaluation.
- **Campus AI labs and clubs:** research centres such as the Robert Bosch Centre for Data Science and AI at IIT Madras, student AI clubs and lab internships.

These interviews differ from a "normal ML" interview in three ways, and the rest of this document follows from them:

1. **The core is deep learning and modern AI, not classical ML.** Transformers and attention, LLM training and inference, alignment, generative models, reinforcement learning, efficient and trustworthy AI. A student who knows XGBoost and precision/recall well, and nothing about KV caches, DPO or diffusion, is not ready.
2. **They test research thinking, not recall.** "What is the novelty in your project and how is it better than existing methods?", "Which of our papers did you find interesting?", "Present a recent paper." A lab wants to see that the student can read, question and extend work.
3. **They expect the student to know what is happening now.** "What's a recent result that surprised you?" is a standard question. A student who can talk for sixty informed seconds about last week's release, and has an opinion on it, stands out.

So the module has two halves: a **viva engine** (six rounds over a curated AI question bank, plus the student's own project), and **Today in AI**, a daily briefing of the ten things in AI worth knowing, each turned into something a student can say in an interview.

---

## 1. In one paragraph

An interviewer from an AI lab, plus a morning briefing. The viva asks what AI research teams actually ask: derive the attention scaling, size a KV cache, explain why DPO needs no reward model, defend the novelty of your project, discuss a paper, design an evaluation for an agent, and tell me what happened in AI this week. Questions come from a reviewed bank organised by the inner circle of modern AI (§5), weighted by the lab the student is targeting (§4), pitched at the student's level on each topic (M04). Every morning a scheduled job reads arXiv, Hugging Face's daily papers, the labs' own blogs and the developer news, picks the ten items worth a student's time, and writes each one up as a card: what happened, why it matters, what an interviewer might ask, and how to say it in thirty seconds. Every card is checked against its source before a student sees it (§6). The student can practise talking about any card in two minutes, and what they save follows them into their mock interviews.

---

## 2. Reverse-thinking: the user

### 2.1 The four students

| Student | Profile | What happens in a real lab interview today | What we must produce |
|---|---|---|---|
| **The ML-course graduate** | Has done the ML course and a Kaggle-style project. Knows sklearn, CNN basics | Fine on "what is overfitting", lost at "why divide by √d_k?" | The jump from ML to deep learning, one concept at a time, with the reason behind each formula |
| **The GenAI builder** | Has built a RAG chatbot with LangChain. Knows the APIs | Talks well until "how would you evaluate it?" or "what does temperature do to the distribution?" | Depth under the tools: retrieval quality, evaluation, failure modes, what the API hides |
| **The research-minded student** | Has read papers, maybe has an arXiv preprint or a lab internship | Wants hard questions; gets asked about their own paper's novelty and ablations | Questions hard enough to be worth their time, and a paper-discussion round that feels like a lab group meeting |
| **The out-of-touch student** | Strong fundamentals, but has not followed AI since their course ended | Freezes at "what recent work excited you?" | Five minutes a day that keeps them current, in words they can use |

The third student is rare and tells their whole lab about us. The fourth is common and is the reason the daily briefing exists.

### 2.2 The emotional arc

```
BEFORE   "I've used transformers. I know this."              (familiarity mistaken for understanding)
   ↓
DURING   "...why does the KV cache grow with sequence length?" (the first real question)
   ↓
AFTER    "2 × layers × KV-heads × head-dim × tokens × bytes"  (a formula they can now derive)
   ↓
NEXT     Reads the GQA paper to see why it shrinks.            (real learning)
```

And for the briefing:

```
DAY 1    "I have no idea what to say if they ask about recent AI."
DAY 10   "I can talk about three things from this week, and I know which one I'd bet on."
```

### 2.3 The screens

**The viva room** reuses M06's room (panel, voice, notes) with a material pane on the right that changes by round:

```
┌───────────────────────────────────────────────────────────────────────┐
│ Dr. Rao · Research Scientist          AI research viva · 18:20 left   │
├──────────────────────────┬────────────────────────────────────────────┤
│                          │  WORKING                    [scratchpad ▾] │
│ "You said the cache      │                                            │
│  grows with the context. │   per token:                               │
│  For a 32-layer model,   │   2 × 32 layers × 8 KV heads × 128 × 2 B   │
│  8 KV heads of size 128, │   = 131,072 B ≈ 128 KiB                    │
│  fp16, a 32K context —   │   × 32,768 tokens ≈ 4 GiB per sequence     │
│  how much memory?"       │                                            │
│                          │   [ text ] [ LaTeX ] [ paper ] [ table ]   │
│  ▁▃▅▇ listening          │                                            │
└──────────────────────────┴────────────────────────────────────────────┘
```

In the paper-discussion round the pane shows the paper's title, abstract and figure list; in the project round, the student's repo, report and results table (Revision 1's split view).

**Today in AI** is one page and one card on Today:

```
  Today in AI · Thursday 11 December                       10 things, 6 min

  1  A new open-weights reasoning model at 30B parameters        Lab news
     Why it matters: matches larger models on maths at a fraction of the cost.
     They might ask: "Where do the gains come from: data, RL, or size?"
     [ Read the source ]  [ Talk about it · 2 min ]  [ Save ]
  ───────────────────────────────────────────────────────────────────────
  2  Paper: a cheaper way to extend context to 1M tokens          Paper · cs.CL
     ...
```

Hairline rows, the website's calm style (no motion), one title style, readable at 1280–1440 first.

### 2.4 The report — the part that changes behaviour

```
  Your AI research viva

  WHERE YOU STAND                       (per topic, from M04)
  Transformers & attention     ██████░░  solid: derived the scaling, sized the cache
  Post-training & alignment    ███░░░░░  could name DPO; couldn't say why no reward model
  Generative models            █░░░░░░░  not yet: diffusion's training objective

  WHAT YOU COULDN'T DEFEND
  · Why DPO's loss contains the reference model
  · What "1.8B active parameters" means in a mixture of experts

  CURRENT AI
  ✓ You spoke well about the open-weights release (Today in AI, 9 Dec).
  ⚠ You said it "beats GPT-class models everywhere"; its own report claims maths and code only.

  THE ONE THING
  Derive the DPO loss from the KL-constrained reward objective once, on paper.
  It is the most-asked post-training question for research roles, and you are one step away.
```

---

## 3. Reverse-thinking: the developer

### 3.1 The eight traps

**Trap 1 — A model grading a derivation from vibes.** Models misjudge unfamiliar but correct derivations. *Counter: verify-then-score (§7.4): `sympy` where the target is symbolic, a numeric tolerance where it is an estimate, step-matching with partial credit otherwise. Carried over from Revision 1.*

**Trap 2 — Stale "current AI".** A question about "the latest model" written in March is wrong by June. *Counter: every item carries a `shelf_life` (§5.3). Evergreen items never expire; dated items expire and leave the bank automatically; current-affairs questions are generated from the briefing archive, never written into the bank.*

**Trap 3 — The briefing inventing facts.** A card saying "beats GPT-5 by 12%" when the source says nothing of the kind is worse than no card. *Counter: M15's rule, which already works in production: every number and every proper name in a card must appear in the source's title or abstract; a card that adds anything is dropped and logged (§6.5).*

**Trap 4 — Copying what we may not copy.** Interview-question books, Glassdoor reports and news articles are other people's work. *Counter: the bank is authored by us from topics, papers and textbooks, never pasted (§5.6). The briefing stores headline, link, publisher and our own one-line summary, never article text (§6.8).*

**Trap 5 — Treating all AI roles as one.** A Cognizant GenAI engineer interview and a Microsoft Research fellow interview share maybe 30% of their questions. *Counter: lab profiles (§4) weight the domains and pick the rounds; the student chooses a target or lets their goal (M22) choose it.*

**Trap 6 — Questions too hard for the median student.** Opening with "derive the policy gradient" loses most students in a minute. *Counter: per-topic θ from M04 sets the starting rung; every round opens with an explain question; teach_on_fail on every item (Revision 1, kept).*

**Trap 7 — The student's claim about a paper we haven't read.** The student says "the Llama paper showed X". We may not know whether that's true. *Counter: claims are checked only against sources we hold (the briefing archive, the paper's abstract); otherwise the interviewer asks neutral follow-ups ("what was their evidence?") and the scorer marks the claim "unverified", never "wrong" (§7.5).*

**Trap 8 — Lab profiles built on rumour.** Interview reports are anonymous and sparse. *Counter: each profile entry carries its evidence grade and date (§4.2); the profile is used to weight topics, never shown to the student as "Bosch will ask you this".*

### 3.2 The non-obvious hard parts

1. **Ranking ten items out of several hundred a day** without a human editor (§6.4). Signals exist (Hugging Face upvotes, Hacker News points, source authority) but are noisy and biased toward hype. Diversity rules matter as much as the score.
2. **Estimation questions need tolerant numeric checking.** "About 4 GB" and "4.29 GB" are both right; "40 GB" is wrong. Order-of-magnitude bands, not exact match (§7.4).
3. **The field moves monthly.** Bank maintenance is a standing job, not a launch task (§5.5).
4. **Indian-language AI is its own topic** with its own vocabulary (tokenizer fertility, low-resource ASR, IndiaAI Mission). It is where Indian labs differ from global ones, and where students have the most to gain (§5.2 domain L).

---

## 4. Lab profiles: who we prepare students for

### 4.1 The profiles

A lab profile is a weighting, not a script. It says which domains (§5.2) the lab's work and interviews lean on, and which rounds (§7) its process has. Weights start from the evidence below and are adjusted from students' reports after real interviews (M15's experience reports, by the same review flow).

| Lab or role | What the lab works on (public) | What candidates report about interviews | Domain weights (high → low) | Rounds |
|---|---|---|---|---|
| **Bosch Center for AI, Bengaluru** (and Bosch research internships) | Safe, robust, secure and explainable AI for connected and autonomous products; manufacturing, engineering, supply chain, intelligent services | ML, DL and computer-vision questions; deep discussion of past projects and design choices; a short technical presentation; research interns asked about agent design and prompt engineering; light coding | I (trustworthy), H (vision), A, B, G, J (edge) | Project, Fundamentals, Design, Presentation |
| **Robert Bosch Centre for DS & AI, IIT Madras** (campus research) | Attention mechanisms, safe RL, learning from limited data, network representation learning | General ML/DL plus a short coding task | B, F, A, K | Project, Fundamentals |
| **Cognizant AI Lab (India lab, Bengaluru, Dec 2025)** and Cognizant AI/GenAI engineer roles | Multi-agent systems, agentic AI, LLMs, evolutionary AI, AI governance and responsible AI, human–AI collaboration | Agentic AI (building and orchestrating agents), RAG pipelines and their evaluation, Python; second rounds on ML, DL, NLP, GenAI, cloud, scenarios; conceptual checks such as temperature | G (agents), C (LLMs), I (governance), K | Fundamentals, Design, Current AI |
| **IBM Research India** (Bengaluru, Gurgaon) | Trustworthy AI, conversational AI, AI for code (e.g. translating between languages), AI for business automation; with IIT Bombay and IISc: Indic and sovereign models, multimodal, agentic systems | Research-intern rounds shortlisted from the resume; contrast standard and variational autoencoders; batch normalisation; code a k-NN classifier; ML pipeline and model choice | E, C, I, G, L | Project, Fundamentals, Coding (M07) |
| **Microsoft Research India** (Research Fellow, Bengaluru) | Broad: ML, systems, theory, societal impact | A coding round; basic ML questions; a final round mostly about past research; ML teams ask ML fundamentals, systems teams OS and GPU programming; vision and theoretical ML math | A, K, B, (systems) | Project, Fundamentals, Coding |
| **Google DeepMind / Google Research India** (pre-doctoral researcher, research roles) | Broad; pre-doc is a 24-month role before a PhD | Mostly research experience and projects; DeepMind reports include a CS/maths/ML/stats quiz, oral ML fundamentals, transformers, the limits of universal approximation, convexity and eigenvalues, "which of our papers interested you" | A, B, C, K | Project, Fundamentals, Paper, Lab-fit |
| **Samsung R&D Institute, Bengaluru** | On-device AI, vision, speech, NLP | A coding test, then a research interview: projects, CNNs and RNNs, "what is attention, explain the transformer", linear algebra, probability; GenAI and agentic questions in recent reports | B, J (on-device), A, H | Coding, Project, Fundamentals |
| **Adobe Research India** | Creative and document AI, generative models, vision | Introduction and past research; a 30-minute deep dive into one project ("what is the novelty and how is it better than existing methods?"); CV and probability; present recent work you're proud of | E (generative), H, K | Project, Paper/Presentation, Fundamentals |
| **Sarvam AI, BharatGen, AI4Bharat** (Indic foundation models) | Sovereign, multilingual LLMs and speech for Indian languages (Sarvam's 30B and 105B models; BharatGen's Param2 for 22 languages) | Research roles expect publications or open-source work; topics follow the work: pretraining, tokenisation, speech, evaluation | L, C, D | Project, Fundamentals, Paper |

Sources for every row are in §17. They are mostly anonymous candidate reports and the labs' own pages; §4.2 says how much weight each gets.

### 4.2 Evidence grades

| Grade | Meaning | Use |
|---|---|---|
| **A** | The lab's own page, job posting or published research | Domains the lab works on |
| **B** | Several independent candidate reports within 18 months | Round formats, recurring question types |
| **C** | One report, or older than 18 months | A hint only; never raises a weight on its own |

Every profile row stores `source_url`, `grade` and `seen_on`. A grade-C fact that is not confirmed within a year is dropped. The student never sees "Bosch asks X"; they see "AI research labs often ask X" and, on the lab page, the lab's public research areas with links.

### 4.3 Choosing a profile

From the student's goal (M22: "Research Engineer at an AI lab"), an explicit pick on the module page ("I'm preparing for: IBM Research India"), or a job description (M02 parses it and maps its skills to domains). No profile means the general AI-research profile: equal weights across A–G, plus K.

---

## 5. The question bank

### 5.1 What "inner circle of AI" means here

Normal ML interviews centre on supervised learning, feature engineering, classical models and metrics. This bank centres on what AI labs build: deep networks, the transformer, large language models, post-training, generative models, reinforcement learning, agents, and the research method that holds it together. Classical ML appears only as foundation (domain A) and in project rounds.

### 5.2 Domains, with the kind of questions each holds

Each domain lists representative items. Every real item in the bank has the full contract of §5.3: key points, a difficulty band, a follow-up ladder and teach_on_fail. These examples show the *kind* of question and its key points.

**A. Foundations of deep learning**
- *Explain:* Why does Adam need bias correction in its first steps? → *the moment estimates start at zero, so early estimates are biased toward zero; dividing by (1−β^t) corrects it.*
- *Compare:* BatchNorm vs LayerNorm vs RMSNorm, and why transformers use LayerNorm/RMSNorm → *batch-size independence; works per token for variable-length sequences; RMSNorm drops mean-centring for speed with similar quality.*
- *Derive:* Backprop through softmax + cross-entropy → *gradient w.r.t. logits is p − y.*
- *Critique:* "A two-layer network is a universal approximator, so depth doesn't matter." → *existence, not learnability; width may need to be exponential; says nothing about generalisation or sample efficiency.*
- *Explain:* Double descent and grokking: what do they say about overfitting? → *test error can fall again past the interpolation threshold; generalisation can appear long after training loss reaches zero; the classical bias–variance picture is incomplete.*
- *Explain:* Why warmup for the learning rate in transformer training? → *early Adam second-moment estimates are unreliable and early updates are large; warmup avoids divergence.*

**B. Architectures**
- *Derive:* Why does scaled dot-product attention divide by √d_k? → *with unit-variance entries, q·k has variance d_k; without scaling, softmax saturates and gradients vanish.*
- *Explain:* What problem do residual connections solve, and what do they mean for gradient flow? → *an identity path, so gradients reach early layers; deep networks become trainable; layers learn corrections.*
- *Compare:* Sinusoidal, learned, RoPE and ALiBi position encodings → *RoPE rotates q and k so attention depends on relative position; ALiBi adds a distance bias; the trade-offs are length extrapolation and cost.*
- *Explain:* Mixture of experts: total vs active parameters, and what the load-balancing loss is for → *a router sends each token to top-k experts, so compute per token is set by active parameters; the auxiliary loss prevents collapse onto a few experts.*
- *Compare:* State-space models (Mamba) vs attention for long sequences → *linear-time recurrence with input-dependent (selective) state updates vs quadratic attention; the cost is weaker exact recall.*
- *Explain:* Why do vision transformers need more data than CNNs? → *weaker inductive bias (no locality or translation equivariance built in).*

**C. Large language models: training and inference**
- *Estimate:* KV-cache size for a given model and context → *2 × layers × KV-heads × head-dim × tokens × batch × bytes per value; e.g. 32 layers, 8 KV heads of 128, fp16, 32K tokens ≈ 4 GiB per sequence.*
- *Explain:* Prefill vs decode, and why decode is memory-bandwidth-bound → *prefill processes the whole prompt in parallel (compute-bound); decode generates one token at a time, re-reading weights and cache.*
- *Explain:* MQA and GQA: what they trade → *fewer KV heads shrink the cache and bandwidth with small quality loss; GQA is the middle ground.*
- *Estimate:* Compute-optimal training under Chinchilla → *training compute ≈ 6·N·D FLOPs; roughly 20 tokens per parameter at the compute-optimal point; many models are now trained far past it for cheaper inference.*
- *Explain:* How does speculative decoding keep the target model's distribution exactly? → *a draft model proposes k tokens; the target scores them in one pass; acceptance by rejection sampling keeps the output distribution unchanged.*
- *Explain:* What does temperature do to the next-token distribution, and top-p? → *divides logits by T: T<1 sharpens, T>1 flattens; top-p samples from the smallest set whose probability reaches p.*
- *Explain:* What is BPE, and why does tokenisation matter for Indian languages? → *merges frequent pairs; English-heavy vocabularies split Indic words into many tokens (high fertility), which raises cost and shortens effective context (links to domain L).*
- *Critique:* "Our model scores 92% on this benchmark." What would you check? → *contamination (the test set in pretraining data), prompt sensitivity, variance across runs, whether the benchmark measures the claimed ability.*
- *Design:* A RAG system answers wrongly though the right document is in the index. Where do you look? → *retrieval recall vs generation faithfulness; chunking, embeddings, reranking; evaluate retrieval and generation separately.*

**D. Post-training and alignment**
- *Explain:* The three stages of RLHF → *SFT on demonstrations; a reward model trained on preference pairs (Bradley–Terry); policy optimisation (e.g. PPO) against the reward with a KL penalty to the SFT model.*
- *Derive:* Why does DPO need no separate reward model? → *the optimal policy of the KL-constrained objective expresses the reward through the log-ratio of policy to reference; substituting into Bradley–Terry gives a loss on preference pairs directly: −log σ(β[log πθ(y_w|x)/π_ref(y_w|x) − log πθ(y_l|x)/π_ref(y_l|x)]).*
- *Explain:* Why the KL penalty in RLHF? → *keeps the policy near the reference so it doesn't exploit reward-model errors (reward hacking) or lose fluency.*
- *Explain:* RL with verifiable rewards for reasoning (e.g. GRPO) → *rewards from checkable answers (maths, code tests); GRPO normalises rewards within a group of samples for the same prompt instead of learning a value function.*
- *Explain:* Reward hacking: give an example and a mitigation → *the policy maximises the proxy, not the intent (e.g. verbose answers rated higher); mitigations include KL, reward-model ensembles, held-out human evaluation.*
- *Explain:* What can interpretability tools like probing and sparse autoencoders tell you? → *probes test whether information is linearly decodable; SAEs find sparse, more interpretable features; neither proves the model uses them causally without interventions.*

**E. Generative models**
- *Compare:* An autoencoder vs a variational autoencoder (reported at IBM Research) → *VAE encodes to a distribution, trains on the ELBO (reconstruction − KL to a prior), uses the reparameterisation trick, and can sample new data; a plain AE has no prior to sample from.*
- *Explain:* The DDPM training objective → *add Gaussian noise in closed form q(x_t|x_0); train a network to predict the noise with an MSE loss; sampling reverses the chain.*
- *Compare:* DDPM vs DDIM sampling → *DDIM is a non-Markovian, deterministic sampler with the same marginals, so it needs far fewer steps.*
- *Explain:* Classifier-free guidance → *train with the condition sometimes dropped; at sampling, extrapolate from the unconditional toward the conditional prediction with a guidance scale; more adherence, less diversity.*
- *Compare:* GANs vs diffusion → *adversarial training vs denoising; GAN instability and mode collapse vs diffusion's slow sampling and stable training.*
- *Explain:* How does flow matching relate to diffusion? → *learns a velocity field along a probability path from noise to data; diffusion is a special case of such paths.*

**F. Reinforcement learning**
- *Derive:* The policy gradient theorem and the role of a baseline → *∇J = E[∇ log π(a|s) · (G − b)]; a state-dependent baseline cuts variance without adding bias.*
- *Explain:* PPO's clipped objective → *clip the probability ratio to [1−ε, 1+ε] so one update can't move the policy too far.*
- *Compare:* Value-based vs policy-based methods; on-policy vs off-policy → *Q-learning vs policy gradients; sample efficiency vs stability.*
- *Explain:* Offline RL: why it is hard → *distribution shift: the learned policy picks actions the data never covered, and value estimates there are wrong.*
- *Design:* Exploration in a sparse-reward task → *intrinsic rewards, curriculum, demonstrations.*

**G. Agents and AI systems** (heavy for Cognizant and services AI roles)
- *Design:* A multi-agent system for insurance-claim processing: roles, hand-offs, and how you stop errors compounding → *clear roles, structured outputs, verification steps, human checkpoints for high-stakes actions, logging.*
- *Design:* How do you evaluate an agent? → *task success on held-out tasks, step-level traces, cost and latency, failure taxonomy, regression suites; not just final-answer accuracy.*
- *Explain:* Tool use / function calling: what can go wrong → *wrong arguments, hallucinated tools, prompt injection through tool output, unbounded loops.*
- *Design:* Guardrails for an LLM app in a regulated domain → *input and output filters, retrieval grounding with citations, refusal policy, audit logs, red-teaming.*
- *Explain:* When is a single LLM call better than an agent? → *when the task is short and well specified; agents add latency, cost and failure points.*

**H. Vision and multimodal**
- *Explain:* CLIP's training objective → *a symmetric contrastive (InfoNCE) loss over the image–text similarity matrix of a batch, with a temperature.*
- *Explain:* How a vision–language model connects a vision encoder to an LLM → *image features projected into the LLM's embedding space (adapter or cross-attention), then trained on image–text data.*
- *Design:* Detect defects on a production line with very few defect images (Bosch-flavoured) → *anomaly detection on normal data, augmentation, pretrained features, uncertainty, the cost of false negatives.*

**I. Trustworthy, robust and responsible AI** (Bosch: "safe, robust, secure, explainable"; IBM: trustworthy AI; Cognizant: responsible AI)
- *Explain:* Adversarial examples: why they exist and one defence → *high-dimensional linearity; adversarial training, certified bounds.*
- *Explain:* Calibration and how to measure it → *predicted confidence should match accuracy; reliability diagrams, ECE; temperature scaling fixes much of it.*
- *Design:* Validate a perception model for a safety-critical automotive use → *out-of-distribution detection, uncertainty estimates, scenario coverage, robustness to weather and sensor noise, monitoring after deployment.*
- *Compare:* Post-hoc explanations (SHAP, saliency maps) vs inherently interpretable models; the risks of each.
- *Explain:* Bias in a hiring model: how to detect and what to do → *group metrics, the trade-offs between fairness definitions, data and process fixes.*
- *Explain:* What differential privacy guarantees → *bounded change in output distribution from any one person's data; DP-SGD clips and noises gradients.*

**J. Efficient AI and deployment** (Samsung on-device, Bosch edge)
- *Explain:* LoRA: what it trains and why it works → *frozen weights plus a low-rank update BA (B starts at zero); far fewer trainable parameters.*
- *Compare:* Quantisation (post-training vs quantisation-aware), pruning, distillation → *what each costs in accuracy, and on what hardware it helps.*
- *Design:* Run a 1B-parameter model on a phone → *memory and bandwidth first: 4-bit weights ≈ 0.5 GB; KV-cache limits; operator support on the NPU; latency targets.*
- *Explain:* FlashAttention: what it changes and what it doesn't → *exact attention, computed in tiles that stay in on-chip memory to cut memory reads; same result, less memory traffic.*

**K. Research method** (every lab, every round)
- *Critique:* "We beat the baseline by 0.4 BLEU, single run." What would convince you? → *several seeds and their variance, a significance test, a compute-matched and tuned baseline, ablations.*
- *Explain:* What is an ablation, and design one for your project.
- *Critique:* A results table where the proposed model has 5× the parameters of the baseline → *is the gain from the method or the capacity?*
- *Explain:* How do you read a paper quickly? What do you check first? → *claim, evidence, baselines, limitations, whether the code and data exist.*
- *Design:* You have one GPU for a week. Design an experiment to test idea X → *scope down, a small proxy setting, a clear hypothesis, a kill criterion.*
- *Explain:* What would falsify your claim?

**L. Indian-language and sovereign AI** (Sarvam, BharatGen, AI4Bharat, IBM's Indic work)
- *Explain:* Why do English-centric tokenisers hurt Indic languages, and what are the fixes? → *high fertility; extend the vocabulary or train tokenisers on balanced multilingual data.*
- *Design:* Build speech recognition for a low-resource Indian language → *self-supervised pretraining on unlabelled audio, transfer from related languages, code-mixing, evaluation by word error rate on real accents.*
- *Explain:* What is the IndiaAI Mission's foundation-model effort, and why do countries build "sovereign" models? → *dated item (§5.3), refreshed from the briefing archive.*
- *Critique:* A benchmark translated from English into Hindi: what's wrong with evaluating on it? → *translationese, cultural mismatch, contamination of the English original.*

### 5.3 The item contract

The bank extends M05's item format, so M05's review flow, approval log and M13's scoring work unchanged.

```python
class AIItem(BaseModel):                     # an M05 item, plus:
    domain: Literal["A","B","C","D","E","F","G","H","I","J","K","L"]
    concept_id: str                          # in M04's ontology (new concepts added, §5.4)
    kind: Literal["explain","compare","derive","estimate","critique","design","paper","current"]
    stem: str
    key_points: list[KeyPoint]               # what a full answer contains (M13 scores against these)
    band: Literal["foundation","core","research"]   # who it's for
    ladder: list[str]                        # follow-ups: why → derive/estimate → critique → extend
    derivation: DerivationTarget | None      # sympy target or reference steps (kind = derive)
    estimate: EstimateTarget | None          # value, unit, tolerance band (kind = estimate)
    teach_on_fail: str                       # 2–3 sentences, written at authoring time
    shelf_life: Literal["evergreen","dated"]
    expires_on: date | None                  # required when dated
    sources: list[SourceRef]                 # paper, textbook chapter or the lab page it came from
    lab_tags: list[str]                      # profiles that weight it up (§4)

class EstimateTarget(BaseModel):
    value: float
    unit: str                                # "GiB", "FLOPs", "tokens"
    tolerance: Literal["exact","10pct","2x","order"]   # "order": within a factor of 3
    formula: str                             # shown in teach_on_fail
```

### 5.4 Concepts in the skill graph

M04's ontology has 323 concepts today, weighted to CS fundamentals and classical ML. This module adds about 90 concepts in domains A–L (e.g. `ai.attention.scaling`, `ai.llm.kv_cache`, `ai.post.dpo`, `ai.gen.diffusion.cfg`), each with prerequisites (e.g. `ai.post.dpo` needs `ai.post.rlhf` and `ml.prob.kl`), through M04's existing curricula job. The mapping is reviewed before it is loaded, because a wrong edge misroutes every student (the "don't regenerate without review" lesson from the 323-concept rebuild).

### 5.5 How big, and how it stays current

| Band | Domains A–L | Items per concept | Target at launch |
|---|---|---|---|
| foundation | all | 2 | ~180 |
| core | all | 2 | ~180 |
| research | A–F, K | 1–2 | ~120 |
| **Total** | | | **~480 items over ~90 concepts** |

A monthly maintenance pass reviews expired items, new concepts suggested by the briefing's topic counts (a concept that appears in the briefing ten times in a month and has no items is flagged), and students' "this question is wrong" disputes (M13's dispute flow).

### 5.6 How items are written (and what we never do)

- **Authored by us**, from primary papers (Attention Is All You Need, Chinchilla, InstructGPT, DPO, DDPM, DDIM, CLIP, LoRA, PPO and so on), textbooks (Goodfellow, Bengio & Courville *Deep Learning*; Prince *Understanding Deep Learning*; Bishop & Bishop *Deep Learning: Foundations and Concepts*; Sutton & Barto), and the topic lists in interview books (Kashani's *Deep Learning Interviews*, Huyen's *Introduction to Machine Learning Interviews*). Topics and the kind of question are not anyone's property; their wording and solutions are, so we write our own.
- **Never pasted** from Glassdoor, LeetCode Discuss, books or blogs. A candidate report tells us *that* IBM asked about VAEs; our item about VAEs is ours.
- **Drafted with a model, approved by a person**: M05's draft → review → approved flow, with the reviewer checking key points against the cited source. Nothing unreviewed is scored (the rule that already applies to M05's bank).
- **Every key point cites a source** in `sources`. A key point without one is not approved.

---

## 6. Today in AI: the daily briefing

### 6.1 What it is

Every morning, ten items: the papers, releases and decisions in AI that a student preparing for an AI role should know about today. Each item is a card with four parts:

| Part | Length | Example |
|---|---|---|
| **What happened** | one line | "A lab released an open-weights 30B reasoning model." |
| **Why it matters** | one or two lines | "Reports maths results close to much larger models, at lower cost." |
| **They might ask** | one question | "Where do you think the gains come from: data, RL, or size?" |
| **Say it in 30 seconds** | three sentences, first person | A ready answer the student can adapt, with the claim's source named |

Plus the source link, publisher, date and kind (paper, lab release, open-source, policy, industry, India). The student can read the source, save the card to their talking points, or practise talking about it for two minutes (§6.7).

### 6.2 Sources

Only sources with a stable, permitted way to read them. Each has a reader, a rate limit and a fallback.

| Source | What it gives | How we read it | Notes |
|---|---|---|---|
| **arXiv** new submissions in cs.AI, cs.LG, cs.CL, cs.CV, cs.RO, stat.ML | Papers, with abstracts | The daily RSS feeds, or the API at no more than one request every 3 seconds on a single connection, as its terms of use require | Hundreds a day; needs ranking. Recent reports of 429 errors even at the documented pace, so back off and cache |
| **Hugging Face Daily Papers** | Papers the community upvoted, with upvote counts | `https://huggingface.co/api/daily_papers` (JSON; used by many tools but not formally documented, so treat as best-effort) | The strongest single "worth reading" signal |
| **Hugging Face Trending Papers** | Papers linked to code, trending | The page that replaced Papers with Code when it shut down in July 2025 | Code availability is a useful signal for students |
| **Lab blogs** | Releases and research posts | RSS where it exists: OpenAI (`openai.com/news/rss.xml`), Google DeepMind (`deepmind.google/blog/rss.xml`), Google Research, Microsoft Research, IBM Research, NVIDIA; Anthropic and Meta AI publish no RSS, so read their news pages politely at most once a day | Authority signal; these are often the headline events |
| **Hacker News** | What developers are discussing, with points | The Algolia search API (`hn.algolia.com/api/v1/search?tags=front_page`, plus AI keyword queries) | Hype filter needed; good for "industry is talking about X" |
| **India** | IndiaAI Mission, PIB releases, Sarvam, BharatGen, AI4Bharat, Indian lab blogs | RSS or press pages, once a day | At least one India item a day when there is one (§6.4) |
| **GitHub** | Fast-rising AI repositories | Release feeds of a reviewed list of repositories (frameworks, model releases) | Only releases, not star counts scraped from pages |

The source list lives in a config file with an owner and a review date, like M15's company list. A source that fails three days running is reported on the ops page, not silently dropped.

### 6.3 The pipeline

```
02:00 UTC (07:30 IST)  GitHub Actions cron in this repo
   │
   ├─ collect       every source in §6.2 → raw items (title, link, abstract/summary, date, signals)
   ├─ normalise     canonical URL; arXiv id; Hugging Face paper id → arXiv id
   ├─ dedupe        same arXiv id, same canonical URL, or title similarity > 0.9 → one item, signals merged
   ├─ classify      domain A–L and kind (paper / release / open-source / policy / industry / India)
   │                — a small model, with a keyword prior; unclassifiable → "other", kept but ranked low
   ├─ score         §6.4
   ├─ pick 10       §6.4 diversity rules
   ├─ write cards   a model writes the four parts from the title + abstract/summary only
   ├─ CHECK         §6.5 — any card that fails is dropped; the next candidate takes its place
   └─ publish       ai-daily/YYYY-MM-DD.json on the `ai-daily-data` branch (M15's news-data pattern)
                    → the server loads it (scripts/sync, or the production scheduler once B1 lands)
```

It runs in the cloud so it happens with no laptop on, exactly as M15's `news.yml` does today. Inputs and outputs are files, so a failed day can be re-run by hand (`workflow_dispatch`) and a day's edition can be inspected before it is loaded.

### 6.4 Ranking: picking ten

Each candidate gets a score:

```
score = 0.25 · authority        source and author standing (lab blog, top venue, known group)
      + 0.25 · community        log-scaled Hugging Face upvotes and Hacker News points
      + 0.20 · novelty          not a near-duplicate of anything in the last 14 days' editions
      + 0.15 · student_value    maps to a domain in §5.2 and to concepts students are studying (M04 counts)
      + 0.10 · india            Indian lab, Indian language, Indian policy
      + 0.05 · code_available   linked code or weights
```

Then the ten are chosen greedily with diversity rules:

- at most 4 papers; at least 2 lab or industry releases when there are any;
- at most 1 item per lab or organisation;
- at least 1 India item when one scores above the median;
- at least 4 different domains;
- nothing older than 72 hours (Monday's edition looks back over the weekend).

The weights are a starting point, not a constant. Students' saves and "talk about it" clicks per item are logged, and the weights are re-fitted monthly against them, with a human review of the change (the "no hardcoding, make it smarter" rule: the ranking learns from what students find useful, not from a list someone wrote once).

### 6.5 The check: nothing a source doesn't say

The card is the model's writing, so it is checked before anyone sees it. This is M15's rule from `jobs/news.py`, which runs every day:

1. **Numbers:** every number in the card (with its unit) must appear in the source's title or abstract.
2. **Proper names:** every model, organisation, dataset and person named must appear in the source's title or abstract.
3. **Comparatives:** "beats", "outperforms" and "state of the art" are allowed only if the abstract says so.
4. **The 30-second answer** may add the student's framing ("I think the interesting part is…") but no new facts.

A card that fails any rule is dropped and logged with the reason. If fewer than ten pass, the edition has fewer than ten. Nine true items beat ten with one invented.

### 6.6 What the student sees

- **Today (the shell's home page):** a "Today in AI" card with the top three and a link to the rest. It is off for students whose goal is not an AI role, unless they turn it on in Settings.
- **The module page:** the ten as hairline rows, each expandable to its four parts and links; filters by domain and kind; an archive by date and a search across past editions.
- **Rovix (M21):** one notification at 08:00 IST, "Today in AI is ready: 10 things, 6 minutes", using M21's existing notify path with the key `m09:daily:YYYY-MM-DD`. Off by default; the student turns it on.
- **Weekly:** on Sunday, "this week's five" (the five most-saved items), for students who don't read daily.

### 6.7 Talk about it (two minutes)

The skill being trained is not reading but *talking*: 30–60 seconds, informed, with an opinion.

```
1. The student presses "Talk about it" on a card.
2. The interviewer (M06's room, one panelist, voice via M11): "I saw <one-line what happened>.
   What do you make of it?"
3. The student speaks or types for up to 60 seconds.
4. One follow-up from the card's "they might ask", or a generic one ("what would make you doubt it?").
5. Scored by M13 against key points derived from the card:
     accuracy       every claim the student makes is checked against the source; an invented
                    number is the one thing marked down hard
     clarity        could a listener repeat the point?
     opinion        did they say what they think, with a reason?
6. Feedback in one screen, and the card is saved to their talking points.
```

### 6.8 Legal and fair use

- **arXiv:** we store the identifier, title, authors and abstract as metadata. arXiv publishes its metadata for reuse; confirm the current terms before launch. Never the PDF.
- **News and blogs:** headline, link, publisher and date, plus our own summary. Never the article text. Indian law's fair-dealing exception (Copyright Act §52) covers reporting current events. Headlines with a link are the lowest-risk form, longer extracts the riskiest, so we store no extracts.
- **Every card links to its source** and names it. The student is always one click from the original.
- **A takedown request** removes the item from all editions within a day (an admin action that marks it withdrawn).
- **Images:** none from sources. Cards are text.

### 6.9 Into the interview

What the student saves becomes material for their real practice:

- **M06's planner**, for an AI-role session, adds a "current AI" segment: the interviewer asks "anything recent in AI that caught your attention?", and if the student names a saved item, the follow-ups are informed by its card.
- If the student names something not in our archive, the interviewer asks neutral follow-ups and the scorer marks claims "unverified", never "wrong" (Trap 7).
- **M04** gets an observation per scored "talk about it" on concept `ai.current.discussion`: being current is a skill the graph tracks like any other.
- **M24's** fortnightly report gets one line: "You practised talking about 6 AI developments; your strongest was…".

---

## 7. The viva: six rounds

A session is two to four rounds chosen by the lab profile (§4) and the student's time (15, 30 or 45 minutes, as M06 offers). Every round runs in M06's room with M11's voice and M13's scoring; this module supplies the plan, the items and the material pane.

### 7.1 Round P: your project and research (Revision 1, kept)

The student's repo (M03), report and results table. Revision 1's machinery is unchanged: pipeline extraction, deterministic methodology detectors that must cite a code span, table extraction with the student's confirmation, verify-then-score derivations, `refuted_by_candidate`. Its full design is in Appendix A.

New for AI projects:
- **Detectors for deep-learning and LLM projects:** `no_baseline_llm` (a fine-tune or RAG system evaluated without the base model or a retrieval-free baseline), `eval_on_train_prompts` (test prompts that appear in the fine-tuning data), `single_seed_finetune`, `judge_without_check` (LLM-as-judge with no agreement check against humans), `contaminated_benchmark` (evaluation on a public benchmark known to be in pretraining corpora, from a reviewed list).
- **The lab question:** "What is the novelty, and how is it better than existing methods?" is asked in every project round for research profiles (reported at Adobe; it is the universal research question).

### 7.2 Round F: fundamentals oral

Rapid explain/compare/derive/estimate items from §5, 4–6 of them, each with a short follow-up ladder. The starting band per domain comes from the student's θ in M04; a correct answer climbs the ladder, a wrong one gets teach_on_fail in practice mode and a gentler next item.

### 7.3 Round D: design an AI system or study

One open problem, 8–12 minutes, from the lab profile's domains (§5.2 "design" items): "Design a multi-agent claims system and its evaluation" (Cognizant), "Validate a perception model for a safety-critical setting" (Bosch), "Translate legacy code with an LLM and prove it's correct" (IBM, AI for code), "Run a 1B model on a phone" (Samsung). Scored on the design rubric M13 already has for system design (requirements, trade-offs, evaluation, failure handling), plus "how would you know it works?", the research question.

### 7.4 Verify-then-score (all rounds)

| Kind | How it is checked before the rubric |
|---|---|
| derive | Extract the final expression; `sympy.simplify(claim − target) == 0` if symbolic; else align to reference steps with partial credit (Revision 1, §6.5 of Appendix A) |
| estimate | Parse number and unit; convert units; compare within the item's tolerance band (`exact`, `10pct`, `2x`, `order`); show the formula in feedback |
| explain / compare | Key points (M13's lexical-plus-model check) |
| critique / design | Rubric |
| paper / current | Claims checked against the held source (§7.5) |

### 7.5 Round R: paper discussion

The lab group meeting. Two modes:

- **Your paper:** "Tell me about a recent paper you liked." The student names one. If it is in our archive (any briefing edition, or arXiv by id), the interviewer has its abstract and asks informed questions: the method in one sentence, the main evidence, a limitation, what they'd try next. If not, neutral follow-ups, and claims are "unverified".
- **Our paper:** the student picks one of three recent papers from the briefing archive in their target domains, reads the abstract (and the paper, if they like) for up to 10 minutes, then discusses it. This is the format some candidates report being given ("here is an interesting paper; questions about it").

Scored on: an accurate summary (checked against the abstract), identifying the key idea, one real limitation, one sensible extension, and an opinion with a reason.

### 7.6 Round C: current AI

Three questions drawn from the last 14 days of briefings, preferring items the student saved: "What's happened in AI this week that matters?", then follow-ups from the cards. Scored like Talk about it (§6.7). For students who haven't opened the briefing, the round still works: it asks about the week's top three items and treats "I didn't see that" honestly (teach_on_fail is the card itself).

### 7.7 Round L: lab fit

"Why this lab? Which of our work interests you?" The lab profile's grade-A research areas and the lab's recent posts (from the briefing's lab-blog source) give the interviewer something specific to ask about. Feedback says whether the student named the lab's actual work or spoke generically.

### 7.8 Session plans by profile (defaults)

| Profile | 30-minute plan |
|---|---|
| Research lab (MSR, Google, DeepMind, IBM Research, Adobe) | P (10) → F (8) → R (8) → L (4) |
| AI/GenAI engineer (Cognizant, services) | F (8) → D (12) → C (6) → L (4) |
| On-device / applied research (Samsung, Bosch) | P (10) → F (8) → D (12) |
| Indic AI (Sarvam, BharatGen, AI4Bharat) | P (8) → F (10, domain L heavy) → R (8) → C (4) |
| General | F (12) → C (6) → P (12) |

---

## 8. Functional requirements

| ID | Requirement | Priority |
|---|---|---|
| FR-9.1 | Lab profiles with domain weights, round formats, evidence grades and sources (§4) | P0 |
| FR-9.2 | A reviewed AI question bank over domains A–L in M05's format, with key points and sources (§5) | P0 |
| FR-9.3 | About 90 new AI concepts in M04's ontology, reviewed before loading (§5.4) | P0 |
| FR-9.4 | Item shelf life: dated items expire automatically (§5.3) | P0 |
| FR-9.5 | Six rounds (P, F, D, R, C, L) planned per profile and session length (§7) | P0 |
| FR-9.6 | Verify-then-score for derive and estimate items (§7.4) | P0 |
| FR-9.7 | Project round keeps Revision 1's evidence rule: every critique cites a span (Appendix A) | P0 |
| FR-9.8 | Daily briefing: collect, dedupe, classify, rank, write, check, publish (§6.3) | P0 |
| FR-9.9 | The check: no number, name or comparative a card's source does not contain (§6.5) | P0 |
| FR-9.10 | Diversity rules for the ten (§6.4) | P1 |
| FR-9.11 | Today in AI page, Today card, archive and search (§6.6) | P0 |
| FR-9.12 | Talk about it: a two-minute spoken practice on any card, scored (§6.7) | P0 |
| FR-9.13 | Saved talking points flow into M06 sessions for AI roles (§6.9) | P1 |
| FR-9.14 | Rovix morning notification, opt-in (§6.6) | P2 |
| FR-9.15 | Takedown: an item can be withdrawn from every edition (§6.8) | P0 |
| FR-9.16 | Ranking weights re-fitted monthly from engagement, with review (§6.4) | P2 |
| FR-9.17 | Student claims about unknown sources are "unverified", never "wrong" (§3.1 Trap 7) | P0 |
| FR-9.18 | The report (§2.4) per session, and M04 observations per scored item | P0 |
| FR-9.19 | Erase a student: `DELETE /v1/ai-research/candidate/{id}` removes their sessions, attempts and saved points (the platform's erase convention) | P0 |

---

## 9. Data contracts

```python
class LabProfile(BaseModel):
    id: str                                  # "ibm-research-india"
    name: str
    kind: Literal["research_lab","ai_role","indic_ai","campus_lab","general"]
    research_areas: list[Evidence]           # grade A
    interview_notes: list[Evidence]          # grade B/C, never shown verbatim to students
    domain_weights: dict[str, float]         # "A".."L" → weight, sums to 1
    rounds: list[Literal["P","F","D","R","C","L"]]

class Evidence(BaseModel):
    text: str                                # our paraphrase
    source_url: str
    grade: Literal["A","B","C"]
    seen_on: date

class DailyItem(BaseModel):
    id: str                                  # "arxiv:2512.01234" or a URL hash
    kind: Literal["paper","release","open_source","policy","industry","india"]
    title: str                               # the source's own title
    url: str
    publisher: str
    published_at: datetime                   # timezone-aware (UTC)
    abstract: str | None                     # papers only (metadata); never article text
    domain: str                              # A–L or "other"
    signals: dict[str, float]                # hf_upvotes, hn_points, authority, novelty, ...
    score: float

class DailyCard(BaseModel):
    item_id: str
    what: str
    why: str
    ask: str
    say: str                                 # the 30-second answer
    check: CheckResult                       # passed rules, or why it was dropped
    withdrawn: bool = False

class Edition(BaseModel):
    date: date
    cards: list[DailyCard]                   # ≤ 10, in rank order
    candidates_seen: int
    dropped: list[tuple[str, str]]           # (item_id, reason)

class TalkingPoint(BaseModel):               # a student's saved card
    candidate_id: UUID
    item_id: str
    saved_at: datetime
    practised: int = 0

class TalkAttempt(BaseModel):
    candidate_id: UUID
    item_id: str
    turn_id: UUID                            # M06 turn; M13 scores it
    claims: list[ClaimCheck]                 # each: text, verified | contradicted | unverified
```

All datetimes are timezone-aware UTC in storage and in every response (Core issue #11: the platform is moving there; this module starts there).

---

## 10. API surface

Nouns `ai-research` and `ai-daily`: unique, and not a prefix of any other module's noun (the shell proxy rule).

```
GET    /v1/ai-research/labs                          lab profiles (public parts)
GET    /v1/ai-research/labs/{id}
POST   /v1/ai-research/sessions                      {candidate_id, lab_id?, minutes} → a plan (§7.8)
GET    /v1/ai-research/sessions/{id}                 plan, rounds, progress
GET    /v1/ai-research/sessions/{id}/report          §2.4
GET    /v1/ai-research/items/{id}                    staff: an item with key points
DELETE /v1/ai-research/candidate/{candidate_id}      erase a student (tag `rights`)

GET    /v1/ai-daily/today                            today's edition (cards)
GET    /v1/ai-daily/editions/{date}
GET    /v1/ai-daily/search?q=&domain=&kind=          the archive
POST   /v1/ai-daily/points                           {item_id} save a talking point
DELETE /v1/ai-daily/points/{item_id}
GET    /v1/ai-daily/points                           the student's saved points
POST   /v1/ai-daily/talk                             {item_id} → an M06 session id (§6.7)
POST   /v1/ai-daily/editions/load                    service only: load a published edition file
POST   /v1/ai-daily/items/{id}/withdraw              admin: takedown (§6.8)
GET    /v1/deps                                      M04, M05, M06, M11, M13 — none required for the briefing
```

The interview itself runs on M06's existing routes. This module owns plans, items, the briefing and the report.

---

## 11. UI

The screens are drawn in [ui_ai_research.md](ui_ai_research.md).

Follows the app's current design rules (the dec-10 UI rounds): the website's calm style, no transitions, hairline rows rather than card grids, one title style, sentence case, and readable type at 1280–1440 first.

**Components:** `LabPicker` (a searchable list with each lab's public research areas and links) · `SessionPlan` (the rounds and minutes, editable) · `MaterialPane` (scratchpad, paper, project tabs) · `EstimateWorkings` (a scratchpad mode for numbers with units) · `DailyList` (the ten as rows) · `DailyCard` (four parts, source link, save, talk) · `TalkingPoints` · `AIReport`.

**Scratchpad:** plain text with `^` and `_` by default, LaTeX with live preview, numbers with units for estimates (Revision 1 §8, kept). Never fiddly.

**Accessibility:** every card's content is real text in the DOM; links name their destination; the briefing works without voice.

---

## 12. Edge cases

| ID | Case | Behaviour |
|---|---|---|
| EC-9.1 | A slow news day: fewer than 10 items pass the check | Publish fewer; say "a quiet day: 7 things" |
| EC-9.2 | A source is down or rate-limits us | Skip it today; the edition notes which sources were read; three failed days → ops page |
| EC-9.3 | The same story arrives from five sources | One card, with the most authoritative link; the others in "also covered by" |
| EC-9.4 | A big story breaks after 02:00 UTC | It appears tomorrow; no mid-day editions in Phase 2 |
| EC-9.5 | A card's source is later corrected or retracted | Withdraw (§6.8); a student who saved it sees "withdrawn by the source" |
| EC-9.6 | The student names a paper we don't have | Neutral follow-ups; claims "unverified" (FR-9.17) |
| EC-9.7 | The student targets a lab with no profile | The general profile, and the lab's name used in round L |
| EC-9.8 | A dated item expires mid-session | It finishes the session; it is not offered again |
| EC-9.9 | A student with no project | Round P replaced by an extra F or R |
| EC-9.10 | The student's project is not AI | Revision 1's general interrogation path (EC-9.2 there) |
| EC-9.11 | An estimate answered in different units ("4 gigs", "4096 MB") | Unit parsing and conversion before comparison |
| EC-9.12 | The student disputes an item's key point | M13's dispute flow; a person reviews; a confirmed error fixes the item for everyone |
| EC-9.13 | Weekend and holiday editions | Monday's looks back 72 hours |
| EC-9.14 | The model writing cards is down | Publish titles and links only, marked "summary unavailable"; never an unchecked summary |

---

## 13. Failure modes and fallbacks

| Failure | Fallback | The student sees |
|---|---|---|
| The cron job fails | Re-run by hand (`workflow_dispatch`); yesterday's edition stays up | "Today's edition is late" |
| Hugging Face's daily-papers endpoint changes | Rank papers without upvotes (authority + novelty) | Nothing |
| arXiv rate-limits us | The RSS feeds only; retry with back-off | Nothing |
| Card writing fails the check for most items | Titles and links only for those items | "Summary unavailable" on those rows |
| M04 down | Start every domain at the core band | Nothing |
| M13 down | Sessions run; scoring queues (M06's outbox) | "Your notes will be ready shortly" |
| M06 down | The briefing works fully; Talk about it and the viva are unavailable | "Practice is unavailable right now" |

---

## 14. Performance and cost

The briefing runs once a day for everyone; the viva costs per session.

| Operation | When | Cost |
|---|---|---|
| Collect + dedupe + classify (~300–600 candidates) | Daily, in CI | ~150K tokens on a small model, or free with keyword classification first and the model only for the ambiguous |
| Write 15–20 candidate cards (to keep 10 after the check) | Daily | ~40K tokens |
| **Briefing total** | Daily, shared by all students | Within one Groq key's free daily budget (200K tokens per model per day), if classification is mostly keyword-based; otherwise a second model's budget |
| Talk about it (2 min) | Per use | One M06 turn + one M13 evaluation (≈ ₹0.3) |
| A 30-minute viva | Per session | ≈ M06 mock cost + derivation checks (≈ ₹8–10) |

The briefing's cost does not grow with students: one edition serves everyone. That is the reason it runs as a single daily job and not per student.

---

## 15. Test plan

**Unit:** dedupe on known duplicates (same arXiv paper from three sources) · the check (§6.5) on 50 hand-made cards, 20 of them with one invented number or name, which must all be dropped · the diversity rules · estimate tolerance bands and unit conversion · item expiry · the erase route.

**Briefing replay:** run the pipeline on 14 recorded days of raw inputs (saved fixtures, no network) and have two people rate each edition: "would a student preparing for an AI role want these ten?" Target ≥ 4/5. Plus: zero cards with a fact not in their source, on manual review of all 140.

**Bank review:** every item approved by a reviewer before it is scored (M05's rule); a 10% sample re-checked by a second reviewer each month.

**Faculty or researcher review (the real gate):** a faculty member or an industry researcher rates the questions for 3 lab profiles: "would I ask this?" Target ≥ 4.0/5.

**Adversarial:** a student claim with a wrong number about a held paper (must be caught) · a claim about an unknown paper (must be "unverified", not "wrong") · an estimate off by 10× (wrong) vs 1.3× (right within `2x`) · a card source with a misleading headline (the card must not say more than the headline and abstract).

**Manual QA (15 min):** read today's edition against its sources · Talk about it on one card · a 15-minute Fundamentals round · check the report reads like feedback a researcher would give.

---

## 16. Metrics and acceptance gates

| ID | Metric | Target |
|---|---|---|
| AC-9.1 **[GATE]** | Cards with a number, name or comparative their source doesn't contain | 0 on manual review of 14 editions |
| AC-9.2 **[GATE]** | Items scored without reviewer approval | 0 |
| AC-9.3 **[GATE]** | Project critiques without a resolvable span (Revision 1) | 0 |
| AC-9.4 **[GATE]** | Student claims about unknown sources marked "wrong" | 0 |
| AC-9.5 | Edition usefulness, rated by students and reviewers | ≥ 4.0/5 |
| AC-9.6 | Researcher rating of questions, per profile | ≥ 4.0/5 |
| AC-9.7 | Daily editions published on time (30-day window) | ≥ 95% |
| AC-9.8 | Students who use the briefing on 3+ days a week, among those who opted in | ≥ 40% |
| AC-9.9 | Talk-about-it attempts whose second try scores higher than the first | ≥ 60% |
| AC-9.10 | Session completion rate | ≥ 75% |

---

## 17. Build order

Three weeks, the briefing first: it is useful on its own, it needs no other module, and it feeds the viva's C and R rounds.

| Day | Task |
|---|---|
| 1 | Repo skeleton (FastAPI + SQLModel on Core, ports 8109/5209, module.json, CI); erase route |
| 2 | Source readers: arXiv RSS, Hugging Face daily papers, lab RSS, HN Algolia; recorded fixtures |
| 3 | Normalise, dedupe, classify (keyword prior + model for the ambiguous) |
| 4 | Scoring and the diversity rules |
| 5 | Card writing + the check (§6.5), reusing M15's checker |
| 6 | Publish to `ai-daily-data`; the cron workflow; the loader; takedown |
| 7 | Today in AI page, the Today card, archive and search |
| 8 | Talk about it: M06 single-turn session, M13 scoring with claim checks |
| 9 | Lab profiles (§4) with evidence; the lab picker |
| 10 | AI concepts into M04 (reviewed); item contract in M05 |
| 11–13 | The bank's first 200 items (foundation + core, domains A–D first), drafted and reviewed |
| 14 | Session planner (§7.8) on M06; rounds F and C |
| 15 | Verify-then-score: estimates with units; derivations (Revision 1) |
| 16 | Round R (paper discussion) and round L |
| 17 | Round D (design) on M13's design rubric |
| 18 | Round P: port Revision 1's detectors + the new LLM-project detectors |
| 19 | The report; M04 observations; M24 line; saved points into M06 |
| 20 | Rovix notification; the replay test over 14 recorded days |
| 21 | Researcher review round and fixes |

---

## 18. Open decisions

1. **The name students see.** "AI Research Viva" for the module; the briefing as "Today in AI". Alternative: "AI Lab Interview". Recommendation: keep "AI Research Viva" in the menu; the briefing has its own entry.
2. **Who reviews the bank?** It needs someone who knows deep learning well enough to check key points against papers. Options: a faculty member in AI, a team member, or a paid reviewer. The bank is not usable for scoring until this is settled (AC-9.2).
3. **Open the briefing to everyone, or only AI-goal students?** Recommendation: everyone can open it; the Today card shows only for AI goals unless turned on. It is also a good public page for the website (a read-only, link-only version), which would bring students in.
4. **A mid-day edition for big releases?** Recommendation: no in Phase 2. One edition a day is calmer and cheaper; revisit if students ask.
5. **Which model writes the cards?** A small, cheap model is enough because the check catches invention. Keep it on the platform's extraction tier (`ai_core.models`), like M04's distiller.
6. **Lab names in the product.** Showing "Preparing for IBM Research India" is useful but uses the lab's name. Recommendation: lab names only as the student's own target label and with links to the lab's public pages; never imply endorsement or "this is what they ask"; no logos.
7. **Keep Revision 1's project interrogation as a standalone product?** ("Get my AI project examined.") Recommendation: yes, as round P on its own; it is the same engine.

---

## 19. Sources

Interview reports are anonymous and self-reported (grade B or C in §4.2); the labs' own pages are grade A.

**Labs and roles**
- Bosch Center for AI: [bosch-ai.com](https://bosch-ai.com), [about](https://www.bosch-ai.com/about-us/about-us), [locations](https://www.bosch-ai.com/about-us/our-locations); [head of Bosch Centre for AI India](https://indiaai.gov.in/article/nataraju-vusirikala-head-of-bosch-centre-for-ai-india); Robert Bosch Centre for DS & AI, IIT Madras: [IIT Madras](https://www.iitm.ac.in/research/institute-research-centres/robert-bosch-centre-for-data-science-and-artificial-intelligence)
- Bosch interview reports (Glassdoor): [RBC-DSAI](https://www.glassdoor.ca/Interview/Robert-Bosch-Center-for-Data-Science-and-Artificial-Intelligence-Interview-E5619117-RVW70140256.htm), [DL intern](https://www.glassdoor.ca/Interview/Bosch-Interview-E4293-RVW74779919.htm), [research intern, agents](https://www.glassdoor.com/Interview/Bosch-Interview-E4293-RVW2128769.htm), [presentation round](https://www.glassdoor.ie/Interview/Robert-Bosch-Interview-E3353-RVW79771579.htm), [projects](https://www.glassdoor.com.au/Interview/Bosch-Interview-E4293-RVW96880128.htm)
- Cognizant AI Lab: [AI Lab](https://cognizant.com/us/en/ai-lab), [India AI Lab launch](https://www.cognizant.com/us/en/ai-lab/blog/cognizant-launches-india-ai-lab), [Analytics India Magazine](https://analyticsindiamag.com/ai-news-updates/cognizant-bets-big-on-india-with-new-ai-lab-in-bengaluru/); interview reports: [1](https://www.glassdoor.co.in/Interview/Cognizant-Interview-E8014-RVW93303013.htm), [2](https://www.glassdoor.com/Interview/Cognizant-Interview-E8014-RVW94001084.htm), [Senior ML Engineer](https://www.glassdoor.co.in/Interview/Cognizant-Senior-Machine-Learning-Engineer-Interview-Questions-EI_IE8014.0,9_KO10,42.htm), [Interview Query guide](https://www.interviewquery.com/guides/cognizant-technology-solutions-ai-engineer)
- IBM Research India: [lab page](https://research.ibm.com/labs/india/), [25 years](https://research.ibm.com/blog/ibm-research-india-anniversary), [IIT Bombay / IISc partnerships](https://analyticsindiamag.com/ai-news/ibm-partners-with-iit-bombay-iisc-on-agentic-ai-sovereign-ai-quantum-computing); interview reports: [IBM community thread](https://community.ibm.com/community/user/ai-datascience/discussion/seeking-advice-for-research-intern-ai-interview-at-ibm), [Glassdoor](https://www.glassdoor.com/Interview/IBM-Interview-E354-RVW50519617.htm)
- Microsoft Research India: [Research Fellows Program](https://microsoft.com/en-us/research/academic-program/research-fellows-program-at-microsoft-research-india); reports: [Glassdoor](https://www.glassdoor.co.in/Interview/Microsoft-Interview-E1651-RVW105049223.htm)
- Google DeepMind / Google Research India: [pre-doctoral researcher (AIM)](https://analyticsindiamag.com/ai-news-updates/google-just-released-a-pre-doctoral-machine-learning-researcher-job-in-india), [a pre-doc's account](https://kushal0601.github.io/posts/predoc-at-google); DeepMind reports: [Glassdoor](https://www.glassdoor.com/Interview/Google-DeepMind-Interview-E1596815-RVW31323977.htm), [Educative summary](https://educative.io/blog/google-deepmind-interview-questions)
- Samsung R&D Institute, Bengaluru: [Glassdoor](https://www.glassdoor.com/Interview/Samsung-R-and-D-Institute-India-Bangalore-Interview-E520007-RVW97517030.htm), [Noida](https://www.glassdoor.com/Interview/Samsung-R-and-D-Institute-India-Noida-Interview-E520008-RVW92871538.htm)
- Adobe Research India: [research intern reports](https://static.glassdoor.de/Interview/Adobe-Research-Intern-Interview-Questions-EI_IE1090.0,5_KO6,21_IP2.htm), [Glassdoor](https://www.glassdoor.co.in/Interview/Adobe-Interview-E1090-RVW103333007.htm)
- Indic foundation models: [Sarvam, India's sovereign LLM](https://www.sarvam.ai/indias-sovereign-large-language-model), [Business Today](https://www.businesstoday.in/magazine/cover-story/story/the-sarvam-moment-520734-2026-03-16), [Inc42](https://inc42.com/features/from-llms-to-verticalisation-indias-sovereign-ai-stack-takes-shape/), [PIB](https://static.pib.gov.in/WriteReadData/specificdocs/documents/2026/feb/doc2026221797601.pdf); [Sarvam research role](https://careers.kula.ai/sarvam-ai/5594/)

**Question topics**
- Kashani, *Deep Learning Interviews* ([arXiv:2201.00650](https://arxiv.org/abs/2201.00650)); Huyen, [*Introduction to Machine Learning Interviews*](https://huyenchip.com/ml-interviews-book/)
- LLM topics as interviewers frame them (secondary; check against papers): [techinterview.org](https://www.techinterview.org/post/3233476821/what-llm-interviewers-ask-about-transformers/), [letsdatascience](https://letsdatascience.com/blog/50-llm-and-ai-engineer-interview-questions-for-2026), [DataCamp](https://www.datacamp.com/blog/llm-interview-questions)
- Diffusion: [a mathematical introduction](https://arxiv.org/html/2511.11746v1), [CFG as predictor-corrector](https://arxiv.org/pdf/2408.09000)
- Paper-discussion rounds: [Glassdoor, "favourite recent DL paper"](https://static.glassdoor.com.br/Interview/deep-learning-research-engineer-interview-questions-SRCH_KO0,31_IP3.htm), [Teal](https://tealhq.com/career-paths/research-engineer-interview-questions)

**Briefing sources and terms**
- arXiv: [API terms of use](https://info.arxiv.org/help/api/tou.html), [bulk data and RSS](https://info.arxiv.org/help/bulk_data.html), [rate-limit notices](https://groups.google.com/a/arxiv.org/g/api/c/5psYl1JgZjg)
- Hugging Face: `/api/daily_papers` ([an implementation](https://huggingface.co/spaces/evalstate/hf-papers/blob/main/hf_papers_tool.py)); Papers with Code's shutdown and Trending Papers ([HyperAI](https://hyper.ai/en/news/42900), [Codesota](https://codesota.com/papers-with-code))
- Hacker News: [HN Search API](https://hn.algolia.com/api)
- Lab RSS feeds: [feeder.co list](https://feeder.co/knowledge-base/rss-content/ai-news-rss-feeds/), [Olshansk/rss-feeds](https://github.com/Olshansk/rss-feeds)
- Fair dealing for news in India: [Cyril Amarchand Mangaldas](https://corporate.cyrilamarchandblogs.com/2025/06/fair-dealing-in-the-digital-age-navigating-copyright-for-news-and-online-content-in-india/), [SpicyIP on aggregators](https://spicyip.com/2020/02/news-aggregators-new-concerns-in-the-eu-does-it-matter-in-india.html)
- The pattern this reuses: M15's `jobs/news.py` and `.github/workflows/news.yml` (Company_Guider)

---

## Appendix A. Round P: the project interrogation (Revision 1)

Kept in full from Revision 1 (27 Aug 2026), because it is still the right design for the project round. Section numbers are Revision 1's.

### A.1 The three students

| Student | Project | What happens in a real viva | What we must produce |
|---|---|---|---|
| **Tutorial follower** | CNN on PlantVillage, 94% accuracy | Collapses on "what's your baseline?" | A gentle, specific discovery of the gap — not humiliation |
| **Competent implementer** | Real pipeline, sensible eval, no novelty | Does fine until "why this architecture?" | The push into *why*, which is where they grow |
| **Actual researcher** | Own method, ablations, a paper draft | Wants the derivation and the limitation | Questions that are hard enough to be worth their time |

### A.2 The six traps

1. **Letting an LLM grade a derivation from vibes** → verify-then-score.
2. **Assuming a paper exists** → work from the repo alone (M3); the report is optional enrichment.
3. **Table extraction that silently mangles numbers** → show the student what we read and let them correct it.
4. **Questions too hard for the median student** → difficulty from the project's sophistication and θ; always open with "describe your work".
5. **Treating "I don't know" as the end** → every probe has `teach_on_fail`.
6. **Hallucinated critique** → findings come from deterministic detectors over the code, and any critique must cite a code or report span that verifiably contains what it claims.

### A.3 Data contracts

```python
class MLPipeline(BaseModel):
    dataset_refs: list[DatasetRef]
    split: SplitInfo | None
    preprocessing: list[str]
    model_def: ModelInfo | None
    training: TrainingInfo | None
    evaluation: EvalInfo | None
    artifacts: list[str]
    missing_stages: list[str]             # THE interesting field

class SplitInfo(BaseModel):
    method: Literal["random","stratified","group","temporal","predefined","unknown"]
    ratios: list[float] | None
    seed: int | None
    grouping_key: str | None
    span: SourceSpan
    leakage_risk: Literal["none","possible","likely"]
    leakage_reason: str | None

class EvalInfo(BaseModel):
    metrics: list[str]
    on_split: Literal["test","val","train","unknown"]
    class_balance_known: bool
    baseline_present: bool
    baseline_kind: Literal["none","trivial","untrained","published","ablation"] | None
    span: SourceSpan | None

class MethodologyFinding(BaseModel):
    rule_id: str
    severity: Literal["critical","significant","minor"]
    statement: str
    evidence: list[SourceSpan]            # MUST be non-empty
    probe: str
    teach_on_fail: str
    confidence: float

class DerivationProbe(BaseModel):
    prompt: str
    reference_steps: list[str]
    symbolic_target: str | None
    partial_credit: dict[str, float]
    common_errors: list[str]

class ResultsTable(BaseModel):
    caption: str
    columns: list[str]
    rows: list[list[str]]
    source_page: int
    confirmed_by_user: bool
    anomalies: list[str]
```

### A.4 Sophistication tiers (drive difficulty)

```
0.0–0.3  single script, library model, no eval separation      → tutorial tier
0.3–0.6  modular, proper split, metrics beyond accuracy        → competent tier
0.6–0.85 ablations, multiple baselines, tuned, error analysis  → strong tier
0.85+    custom method, statistical testing, reproducibility   → research tier
```

### A.5 Table anomalies (where good questions come from)

- accuracy ≫ F1 → class imbalance → "what's your class distribution?"
- our model beats every baseline by a lot → "what's driving it?"
- no baseline row → the highest-value question in the round
- ours has far more parameters → "is the gain from the method or the capacity?"
- val ≈ test exactly → "did you tune on the test set?"

### A.6 Methodology detectors (deterministic, evidence-required)

| Rule | Detection | Severity |
|---|---|---|
| `no_holdout` | Evaluation reads the split used for `fit` | critical |
| `random_split_grouped_data` | `train_test_split` without `groups=` on data with several samples per entity | critical |
| `temporal_leak` | Time-series data with a non-temporal split | critical |
| `preprocess_before_split` | Scaler or vocabulary fitted on the full dataset before splitting | significant |
| `tuned_on_test` | Test metrics computed inside a hyperparameter loop | critical |
| `no_baseline` | No comparison model or trivial baseline anywhere | significant |
| `accuracy_only_imbalanced` | Only accuracy reported and classes imbalanced > 3:1 | significant |
| `no_seed` | No seed set: unreproducible | minor |
| `single_run_claim` | One run reported as a result, no variance | minor |
| `augment_on_test` | Augmentation in the evaluation transform | significant |
| `metric_mismatch` | Regression metric on a classification task or vice versa | significant |
| *Revision 2:* `no_baseline_llm` | Fine-tune or RAG evaluated without the base model or a retrieval-free baseline | significant |
| *Revision 2:* `eval_on_train_prompts` | Evaluation prompts appear in the fine-tuning data | critical |
| *Revision 2:* `single_seed_finetune` | One fine-tuning run reported as the result | minor |
| *Revision 2:* `judge_without_check` | LLM-as-judge with no agreement check against human labels | significant |
| *Revision 2:* `contaminated_benchmark` | Evaluation on a public benchmark on the reviewed "likely in pretraining data" list | significant |

A finding with no span is a bug and is dropped. When a student successfully defends against a finding, it is marked `refuted_by_candidate` and removed from the report: they were right.

### A.7 Probe families

Derivation · design defence · hyperparameter · data · metric literacy · table reading · limitations. Q1 is always "describe your work"; the last is always "what's the strongest argument against your conclusion?", answerable at every level and the most diagnostic question in the round.
