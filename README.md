# jprag: RAG over Japanese Government White Papers

**English** | [日本語](#日本語)

A production-style Retrieval-Augmented Generation system that answers questions about Japanese government white papers (白書), such as the MIC *White Paper on Information and Communications* (情報通信白書). Every answer cites its source page.

The project focuses on the parts that are hard for Japanese specifically and that most RAG demos skip: Japanese PDF cleanup, morphological tokenization for keyword search, hybrid retrieval, and **measured** retrieval quality.

## Demo

Real output over the full 2026 white paper (268 pages, 913 chunks), with the default settings: hybrid-lang retrieval, top 5 passages, Claude Haiku 5.5. Each answer cites the passages it used, with file and page, and ends with a line showing tokens, cost and latency.

**A Japanese question.** Haiku computes the year-on-year change, says the figure is its own calculation rather than one stated in the source, and notes that the survey population changed:

```text
$ jprag ask "生成AIサービスを使ったことがある個人の割合は、前年からどれくらい増えましたか？"
資料によると、前年度の2024年度個人向け調査では26.7%でした[1]。2025年度個人向け調査では、日本で何らかの生成AIサービスを「使っている(過去使ったことがある)」と回答した割合は58.8%です[4]。

そのため、増加幅は58.8%−26.7%=32.1ポイントとなります（資料に明記された差ではなく、両数値からの計算です）[1][4]。

なお、2025年度調査では新たに15歳～19歳を調査対象に加えており、20歳以上に限ると割合は52.2%です[5]。そのため、2024年度との単純比較では、調査対象の違いも考慮が必要です[5]。

[1] 00zentai.pdf p.20-20
[4] 00zentai.pdf p.19-20
[5] 00zentai.pdf p.20-20

(claude-haiku-5-5, 1886+234 tokens, $0.00031, retrieval 476 ms, generation 1976 ms)
```

**An English question over the Japanese text.** The answer is in English. Where the source has no figure (for the other three countries), the answer says so rather than guessing:

```text
$ jprag ask "What share of Japanese companies have a policy of using generative AI, and how does that compare with the US, Germany and China?"
In the 2025 survey, 68.9% of Japanese companies said they either "actively use" generative AI or "use it in limited areas" [2]. This was up sharply from 49.7% in the previous year's survey [2].

Japan's share was lower than in the United States, Germany, and China, which were also surveyed [2]. The provided material does not give the specific percentages for those three countries.

[2] 00zentai.pdf p.35-35

(claude-haiku-5-5, 1710+324 tokens, $0.00033, retrieval 111 ms, generation 2222 ms)
```

**A question the white paper doesn't answer.** It says the information isn't in the material and doesn't make something up:

```text
$ jprag ask "日本の宇宙開発予算はいくらですか？"
資料内に該当する情報が見つかりませんでした。

(claude-haiku-5-5, 1873+21 tokens, $0.00020, retrieval 116 ms, generation 707 ms)
```

**The HTTP API** (`make up`; this stack indexes the two AI chapters, so pages are chapter pages). Excerpts are shortened here:

```text
$ curl -s localhost:8000/ask -H 'content-type: application/json' \
    -d '{"question": "企業がシャドーAIについて懸念していることは何ですか？", "top_k": 3}'
{
  "question": "企業がシャドーAIについて懸念していることは何ですか？",
  "answer": "資料では、シャドーAI（社員が個人の判断で業務にAIを使用すること）は、入力した機密情報の流出等のリスクを孕むとされています [1]。…",
  "citations": [
    {"number": 1, "source": "n1210000.pdf", "page_start": 25, "page_end": 25,
     "excerpt": "…社員が個人の判断でAIを業務に使用する「シャ…"},
    {"number": 2, "source": "n1210000.pdf", "page_start": 4, "page_end": 5, "excerpt": "…"}
  ],
  "retrieval_mode": "hybrid-lang",
  "model": "claude-haiku-5-5",
  "input_tokens": 1334, "output_tokens": 441, "cost_usd": 0.000354,
  "retrieval_ms": 208.8, "generation_ms": 2571.2,
  "query_id": "…"
}
```

Every query is also appended to `data/logs/queries.jsonl`, with tokens, cost and latency, as input for monitoring.

## Architecture

```mermaid
flowchart LR
  A[白書 PDFs] --> B[Extract + clean<br/>headers/footers, NFKC,<br/>JP line joining]
  B --> C[Sentence-aware chunking<br/>with page spans]
  C --> D[BM25<br/>SudachiPy tokens]
  C --> E[Dense vectors<br/>Ruri v3 → Qdrant]
  Q[Question] --> D & E
  D & E --> F[Language-aware RRF<br/>BM25 weighted by query language]
  F --> G[LLM with citation prompt]
  G --> H[Answer + page citations]
  G --> L[(Query log:<br/>tokens, latency, cost)]
```

## Design decisions

| Problem | Decision |
|---|---|
| Japanese has no spaces, so whitespace BM25 fails | **SudachiPy** morphological analysis. Index *normalized forms* (e.g. 打込む→打ち込む) and drop particles/auxiliaries |
| PDF extraction breaks lines mid-sentence | Join wrapped lines **without** a space, except between Latin/digit tokens (`Society 5.0`) |
| Mixed full-width/half-width characters (ＡＩ, ｶﾀｶﾅ) | Unicode NFKC normalization before everything else |
| Running headers ("令和7年版 情報通信白書", "第3章…") pollute chunks | Remove lines that repeat at page **edges** across ≥50% of pages, ignoring digits |
| Keyword vs semantic queries | **Hybrid** BM25 + dense retrieval, fused with RRF (no score calibration needed) |
| English questions over Japanese text | BM25's vote in the fusion is weighted by how Japanese the query is (`hybrid-lang`); see Results |
| Judge bias | The judge (`JPRAG_JUDGE_MODEL`) is separate from the answering model and fixed across runs |
| API vs local models | Anthropic API, or local Japanese models through Ollama (`num_ctx` set on every request; chat templates pinned) |
| Eval sets break whenever chunking changes | Gold labels are **(file, pages)**, not chunk IDs, so chunk size, tokenizer and model can be compared on the same questions |
| Cost and latency are invisible in most demos | Every query logs model, input/output tokens and retrieval/generation latency to JSONL |

## Results

**Corpus (first set):** 情報通信白書 令和8年版, chapters on AI use by individuals (`n1110000.pdf`, 15 pp) and companies (`n1210000.pdf`, 26 pp), split into 102 chunks.
**Eval set:** [`data/eval/qa.jsonl`](data/eval/qa.jsonl), 56 questions: 47 Japanese, 9 English. Drafted by Claude Sonnet 5.5, then reviewed by hand: 4 of 60 drafts were dropped, including 2 with factual errors. Gold labels are (file, pages).
Measured on 2026-11-26 on a MacBook Pro (M4 Pro, 24 GB).

### Retrieval (MRR; hit@k in `data/eval/results.json`)

| mode | all | 日本語 (47) | English (9) | hit@1 (all) |
|---|---|---|---|---|
| BM25 (SudachiPy, mode C) | .935 | **1.000** | .596 | .911 |
| dense (Ruri v3-130m) | .929 | .915 | **1.000** | .875 |
| hybrid (standard RRF) | .946 | .979 | .778 | .929 |
| **hybrid-lang (default)** | **.982** | **.979** | **1.000** | **.964** |

- **BM25 and dense complement each other by language.** BM25 is perfect on Japanese questions; dense is perfect on English ones.
- **Standard RRF made English worse than dense alone.** On an English query, BM25 over Japanese text returns noise. RRF then rewards noise passages that both lists rank moderately, and 2 of 9 English questions dropped out of the top 10.
- **`hybrid-lang` weights BM25's vote by how Japanese the query is.**
  - Full weight when at least 50% of the query's letters are kana or kanji. Words like 「AI」 and 「DX」 are normal in Japanese queries.
  - Below that, the weight falls linearly to 0 for a query with no Japanese at all.
  - English rises to 1.000 and Japanese is unchanged.
- **Variants tried:** plain linear weighting lowered Japanese to .968; keeping a floor of 0.25 or 0.5 left English at about .78.
- **Caveat:** the 50% cut-off was chosen on this same set, which has only 9 English questions.

### Retrieval on the full white paper (268 pp, 913 chunks; 187 questions)

The 56 questions above, remapped to the full PDF (`00zentai.pdf`), plus **131 new questions** in [`data/eval/qa_full.jsonl`](data/eval/qa_full.jsonl):
- **How they were drafted:** reworded rather than copied from the passage (`--paraphrase`), and only from pages the first set didn't cover (`--skip-covered`).
- **How they were reviewed:** by hand, keeping 131 of 149; the drops included 10 table-of-contents questions.
- **Languages:** 148 Japanese, 39 English.

| mode | MRR all | 日本語 (148) | English (39) | hit@1 all | hit@5 all |
|---|---|---|---|---|---|
| BM25 | .815 | **.990** | .151 | .791 | .840 |
| dense | .912 | .930 | .843 | .866 | .963 |
| hybrid (standard RRF) | .902 | .975 | .622 | .861 | .973 |
| **hybrid-lang (default)** | **.948** | .975 | **.843** | **.925** | **.973** |

- **Out-of-sample check:** the 50% cut-off was chosen on the first 9 English questions. On the 30 new English questions, `hybrid-lang` scores **.830** against .633 for standard hybrid, so the gain holds on questions it wasn't tuned on.
- **Rewording didn't hurt BM25 on Japanese** (still .995 on the new questions). The rewritten questions keep company and programme names, and BM25 matches on them.
- **On Japanese, BM25 alone (.990) beats both fusion modes (.975).** Dense slightly lowers Japanese results.
- **English is now the weak spot** (dense .843, hit@1 .795). Next experiments: a cross-encoder reranker and query translation.

### Answers on the full white paper (187 questions; retrieval: hybrid-lang, top 5; judge: Claude Sonnet 5.5)

| model | accuracy | faithful | fully correct | cites `[n]` | 日本語 / English accuracy | p50 latency | cost per 1k questions |
|---|---|---|---|---|---|---|---|
| Claude Haiku 5.5 | .949 | **.995** | 177/187 | 97% | .980 / .833 | 1.3 s | $0.28 |
| Claude Sonnet 5.5 ¹ | **.952** | .984 | 177/187 | 96% | .983 / .833 | 1.8 s | $5.30 |
| Llama-3.1-Swallow-8B v0.5 (local) | .928 | .952 | 171/187 | 96% | .970 / .769 | 3.9 s | $0 |
| Llama-3-ELYZA-JP-8B (local) | .906 | .946 | 163/187 | 27% | .949 / .744 | 4.1 s | $0 |

**Where the errors come from.** Each answer that wasn't fully correct is split by whether the gold page was among the 5 passages the model was given:

| model | not fully correct | gold page not retrieved | gold page retrieved, answer still wrong |
|---|---|---|---|
| Haiku 5.5 | 10 | 5 | 5 |
| Sonnet 5.5 | 10 | 5 | 5 |
| Swallow-8B | 16 | 5 | 11 |
| ELYZA-JP-8B | 24 | 5 | 19 |

**Findings**
- **The ceiling is gone, and Haiku still matches Sonnet** (.949 vs .952, the same 177 fully correct) at about 1/19 of the cost. For this workload, Haiku is the right production choice.
- **English accuracy (.83 for Claude) is limited by retrieval, not by the model.** 4 of the 5 retrieval misses are English questions, and all four models get the same English questions wrong. Improving cross-lingual retrieval will help more than a bigger model.
- **The local models' extra errors are generation errors**, with the right passage in front of them: 11 for Swallow and 19 for ELYZA, against 5 for Claude. Swallow is the stronger local model: 2 points below Claude in accuracy, at $0, with citations in 96% of answers.
- **Close reading of the results found problems in the evaluation itself:**
  - **One wrong gold answer (f045).** The source gives the PC search shares for 日本, but the question asked about 世界 (the world). Haiku and Sonnet both pointed this out and were scored 0 for it, while the local models repeated the wrong premise and were scored correct. The question is corrected in `qa_full.jsonl`, and f045 alone was re-answered and re-judged for all four models (2026-11-28; the old records are kept under `answers.rescored` in each results file). The tables above include the fix.
  - **One answer garbled by extraction (f146).** A footnote marker was spliced mid-sentence, which is a known reading-order bug.
  - **Page-level gold labels go easy on retrieval.** In f029 a chunk spanning pages 221–222 counted as a hit for page 222, but the answer sentence was in a different chunk. A stricter check would test whether the answer text was in the context.
- **Cost of this run:** $4.79 in total: $1.05 for answers and $3.74 for judging (estimate: $4.40–4.80), plus $0.02 to re-judge f045.

### Answers, first set (56 questions; retrieval: hybrid-lang, top 5; judge: Claude Sonnet 5.5)

| model | accuracy | faithful | fully correct | cites `[n]` | 日本語 / English accuracy | p50 latency | cost per 1k questions |
|---|---|---|---|---|---|---|---|
| Claude Haiku 5.5 | 1.000 | 1.000 | 56/56 | 100% | 1.000 / 1.000 | 1.2 s | $0.27 |
| Claude Sonnet 5.5 ¹ | 1.000 | 1.000 | 56/56 | 100% | 1.000 / 1.000 | 1.7 s | $5.05 |
| Llama-3.1-Swallow-8B v0.5 (local, Q4_K_M) | .982 | .964 | 55/56 | **100%** | 1.000 / .889 | 3.9 s | $0 |
| Llama-3-ELYZA-JP-8B (local, Q4_K_M) | .973 | 1.000 | 53/56 | **25%** (日本語 11%) | .989 / .889 | 4.2 s | $0 |

- **Accuracy:** the judge scores each answer 0, 1 (partly right) or 2 (right) against the gold answer.
- **Faithful:** the answer states nothing that isn't in the passages the model was given. The judge sees those passages.
- **Cost:** list price, from logged token counts. Local models run through Ollama at $0 per token; hardware and power aren't counted.
- **Spot checks:** every marked-down local answer was read by hand.
- ¹ **Self-graded:** Sonnet is also the judge.

**Findings**
- **Haiku matches Sonnet at about 1/19 of the cost.** Haiku already answers every question, so this set has reached its ceiling for frontier models. The next step is the full 全体版 corpus and harder questions.
- **The two Japanese 8B models are about equally accurate but differ in instruction-following.**
  - Swallow cites its sources in every answer.
  - ELYZA almost never cites in Japanese (11%), though it always does in English.
  - ELYZA's partial answers (3) each drop the second half of a two-part question.
  - Swallow's one real error mixed up two neighbouring survey figures: 93.6% for any generative AI vs 88.3% for text generation.
- **A deployment bug found by checking:** Ollama misdetected ELYZA's GGUF chat template as ChatML. Answers leaked "assistant" and lost their citations. [`ollama/elyza-jp-8b.Modelfile`](ollama/elyza-jp-8b.Modelfile) pins the Llama 3 template.
- **Cost of measuring:** each judged run costs about $0.28, and drafting the 60 questions cost $0.14.

## Quickstart

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env          # add ANTHROPIC_API_KEY, or sign in with the `ant` CLI
pytest -q                     # runs offline, no models or API keys needed
```

### Get the data

Download white paper PDFs from the Ministry of Internal Affairs and Communications (総務省). The white paper index is at <https://www.soumu.go.jp/johotsusintokei/whitepaper/>. Put them in `data/raw/`. Start with one year's full report (全体版), split by chapter if needed.

The 令和8年版 white paper is licensed under **CC BY 4.0**, commercial use included ([usage terms, r08riyou.pdf](https://www.soumu.go.jp/johotsusintokei/whitepaper/ja/r08/pdf/r08riyou.pdf)). Figures on the ministry's exclusion list, and text that names a third-party source, are not covered. The PDFs are git-ignored, so this repo doesn't redistribute them. See [Data and license](#data-and-license).

### Build and query

```bash
jprag ingest                                  # first run downloads the embedding model (~0.5 GB)
jprag ask "生成AIを業務で利用している企業の割合は？"
jprag ask "What is the 5G population coverage?" --mode bm25
uvicorn jprag.api:app --reload                # http://localhost:8000/docs
```

### With Docker (Qdrant server + API)

```bash
make docker-ingest   # build the image, start Qdrant, index data/raw (~1 min on CPU)
make up              # start the API on :8000 (healthy once the embedding model is loaded)
curl -s localhost:8000/ask -H 'content-type: application/json' \
  -d '{"question": "生成AIサービスの利用経験がある個人の割合は？"}' | jq
```

- No `.env` needed: the container reuses your `ant` CLI login (`~/.config/anthropic` is mounted). Or set `ANTHROPIC_API_KEY` in `.env`.
- The image installs the exact versions in `constraints.txt` (the dev environment's versions), and CPU-only PyTorch (image ~2.6 GB). Its index is the same, byte for byte, as a host `jprag ingest`.
- The container writes its own index to `data/index_docker` and never touches the host's `data/index`.
- Local models: Ollama runs natively on the Mac (Docker has no Metal GPU), and the container reaches it at `host.docker.internal:11434`.
- Full white paper: prefix both commands with `JPRAG_RAW_DIR=data/raw_full JPRAG_INDEX_DIR=data/index_docker_full JPRAG_COLLECTION=whitepapers_full`.

## Evaluation

```bash
jprag draft-questions --n 60            # LLM drafts QA pairs from random chunks
# Review data/eval/qa_drafts.jsonl by hand: fix or delete bad items, set "reviewed": true,
# then save the result as data/eval/qa.jsonl (format: data/eval/qa.example.jsonl)
jprag eval                              # hit@k + MRR per mode and per language
jprag eval --judge                      # + LLM-as-judge accuracy and faithfulness
```

Including some **English questions over Japanese documents** tests cross-lingual retrieval, which is a realistic need for international teams in Japan.

## Project layout

```
src/jprag/
  text.py        NFKC, Japanese line joining, sentence splitting
  pdf.py         PyMuPDF extraction, header/footer removal
  chunking.py    sentence-aware chunks with page spans
  tokenizer.py   SudachiPy tokens for BM25
  embeddings.py  sentence-transformers (Ruri) + offline hashing baseline
  index.py       chunk store, BM25, Qdrant
  retrieval.py   bm25 / dense / hybrid (RRF) / hybrid-lang
  llm.py         Anthropic / OpenAI / Ollama / offline stub, with token + latency capture
  pricing.py     per-call cost from token counts
  prompts.py     citation-enforcing Japanese system prompt
  pipeline.py    retrieve → generate → log
  evaluation.py  hit@k, MRR, LLM judge, QA drafting
  api.py, cli.py
```

## Roadmap

- [x] Results tables: retrieval modes per language, and four answering models
- [x] Ingest the full 全体版, 131 harder questions, four-model answer eval with error analysis
- [ ] Better cross-lingual retrieval (English questions): reranker, query translation
- [ ] Stricter retrieval check: is the gold answer text in the context, not just the gold page
- [ ] Compare chunk size 200/400/800 and Sudachi modes A/C
- [ ] Cross-encoder reranker (a Japanese reranker) and its effect on hit@1
- [ ] Table-aware extraction (white papers are full of 図表)
- [ ] OCR fallback for scanned pages
- [ ] Cost/latency dashboard built from `data/logs/queries.jsonl`
- [ ] Terraform deploy to GCP Cloud Run

---

## 日本語

日本政府の白書（例：総務省『情報通信白書』）を対象とした、本番運用を意識したRAG（検索拡張生成）システムです。回答には必ず出典ページが付きます。

### 特徴

- **日本語PDFの前処理**：NFKC正規化、文の途中での改行の結合（日本語はスペースなし、英数字間のみスペース）、ページ端に繰り返し現れるヘッダー・フッターの除去
- **形態素解析によるキーワード検索**：SudachiPyで正規化形を索引し、助詞・助動詞を除外したBM25
- **ハイブリッド検索**：BM25とベクトル検索（Ruri v3 + Qdrant）をReciprocal Rank Fusionで統合し、質問の言語に応じてBM25の重みを調整
- **国産LLMの比較**：OllamaでSwallow・ELYZA-JPをローカル実行し、Claudeと正答率・コストを比較
- **定量評価**：正解ラベルを「ファイル名＋ページ」で持つため、チャンクサイズやモデルを変えても同じ評価セットで比較可能（hit@k、MRR、LLMによる回答評価）
- **運用を意識した設計**：全クエリのトークン数・レイテンシをログ出力、FastAPI、Docker Compose、GitHub Actions CI

### 評価結果(2026-11-26、56問:日本語47・英語9、手作業でレビュー済み)

| 検索方式 | MRR 全体 | 日本語 | 英語 |
|---|---|---|---|
| BM25 (SudachiPy) | .935 | 1.000 | .596 |
| ベクトル (Ruri v3) | .929 | .915 | 1.000 |
| ハイブリッド (RRF) | .946 | .979 | .778 |
| **言語考慮ハイブリッド (既定)** | **.982** | **.979** | **1.000** |

白書全体版(268ページ・913チャンク、187問:日本語148・英語39)での検索精度(MRR):

| 検索方式 | 全体 | 日本語 | 英語 |
|---|---|---|---|
| BM25 | .815 | .990 | .151 |
| ベクトル | .912 | .930 | .843 |
| ハイブリッド (RRF) | .902 | .975 | .622 |
| **言語考慮ハイブリッド** | **.948** | .975 | **.843** |

| 回答モデル | 正答率 | 忠実性 | 引用率 | 1,000問あたりの費用 |
|---|---|---|---|---|
| Claude Haiku 5.5 | 1.000 | 1.000 | 100% | $0.27 |
| Claude Sonnet 5.5 | 1.000 | 1.000 | 100% | $5.05 |
| Llama-3.1-Swallow-8B (ローカル) | .982 | .964 | 100% | $0 |
| Llama-3-ELYZA-JP-8B (ローカル) | .973 | 1.000 | 25% | $0 |

白書全体版(187問)での回答評価:

| 回答モデル | 正答率 | 忠実性 | 引用率 | 1,000問あたりの費用 |
|---|---|---|---|---|
| Claude Haiku 5.5 | .949 | .995 | 97% | $0.28 |
| Claude Sonnet 5.5 | .952 | .984 | 96% | $5.30 |
| Llama-3.1-Swallow-8B (ローカル) | .928 | .952 | 96% | $0 |
| Llama-3-ELYZA-JP-8B (ローカル) | .906 | .946 | 27% | $0 |

- HaikuはSonnetとほぼ同じ精度で、費用は約19分の1でした。
- 英語の質問での誤りは主に検索の失敗によるもので、どのモデルも同じ英語の質問を間違えています。モデルの性能より、言語をまたぐ検索の改善が課題です。

- 英語の質問では、BM25の結果がノイズになり、標準のRRFではベクトル検索単体より精度が下がりました。
- そこで、質問に含まれる日本語の割合に応じてBM25の重みを変える方式にしたところ、英語のMRRは1.000に回復し、日本語の精度も下がりませんでした。
- 国産8Bモデル2種の正答率はほぼ同じでしたが、指示への従い方に差があります。Swallowは毎回出典を引用しましたが、ELYZAは日本語の回答ではほとんど引用しませんでした(11%)。

### 使い方

```bash
pip install -e ".[dev]"
cp .env.example .env     # APIキーを設定(ant CLIでログイン済みなら不要)
# data/raw/ に白書PDFを配置
jprag ingest
jprag ask "生成AIを業務で利用している企業の割合は？"
jprag eval
```

実行例(日本語・英語の質問、資料にない質問への回答、HTTP API)は英語版の [Demo](#demo) を参照してください。

## Data and license

**Code:** MIT.

**Source data.** The corpus and the eval set are built from:

出典：「令和8年版情報通信白書」（総務省）より作成
<https://www.soumu.go.jp/johotsusintokei/whitepaper/ja/r08/pdf/index.html>
licensed under CC BY 4.0 (<https://creativecommons.org/licenses/by/4.0/deed.ja>)

- **Changes:** the PDFs were text-extracted and split into chunks. The eval questions and answers in `data/eval/` are written by us (drafted by an LLM, then reviewed and edited by hand) from facts in the white paper. The model answers in `data/eval/results_*.json` are machine-generated from retrieved passages and may quote them.
- **Not covered by CC BY 4.0:** the figures listed in the ministry's exclusion list (自由な二次利用の対象外となる図表リスト, in the usage terms above), and text that names a third-party source. Those rights stay with their owners. The extractor drops chart text, and the repo doesn't redistribute the PDFs.
- This project isn't affiliated with or endorsed by 総務省.

**データとライセンス(日本語)：** コードはMITライセンスです。コーパスと評価データは「令和8年版情報通信白書」(総務省)をもとに作成しました。同白書はCC BY 4.0で公開されています。PDFからのテキスト抽出・分割、質問と回答の作成という加工を行っています。「自由な二次利用の対象外となる図表リスト」に掲載された図表と、第三者の出典が表示された文章は、CC BY 4.0の対象外です。本プロジェクトは総務省とは関係がなく、総務省の承認を受けたものではありません。
