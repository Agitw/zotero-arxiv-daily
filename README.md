<p align="center">
  <a href="" rel="noopener">
 <img width=200px height=200px src="assets/logo.svg" alt="logo"></a>
</p>

<h3 align="center">Zotero-arXiv-Daily</h3>

<div align="center">

  [![Status](https://img.shields.io/badge/status-active-success.svg)]()
  ![Stars](https://img.shields.io/github/stars/TideDra/zotero-arxiv-daily?style=flat)
  [![GitHub Issues](https://img.shields.io/github/issues/TideDra/zotero-arxiv-daily)](https://github.com/TideDra/zotero-arxiv-daily/issues)
  [![GitHub Pull Requests](https://img.shields.io/github/issues-pr/TideDra/zotero-arxiv-daily)](https://github.com/TideDra/zotero-arxiv-daily/pulls)
  [![License](https://img.shields.io/github/license/TideDra/zotero-arxiv-daily)](/LICENSE)
  [<img src="https://api.gitsponsors.com/api/badge/img?id=893025857" height="20">](https://api.gitsponsors.com/api/badge/link?p=PKMtRut1dWWuC1oFdJweyDSvJg454/GkdIx4IinvBblaX2AY4rQ7FYKAK1ZjApoiNhYEeduIEhfeZVIwoIVlvcwdJXVFD2nV2EE5j6lYXaT/RHrcsQbFl3aKe1F3hliP26OMayXOoZVDidl05wj+yg==)

</div>

---

<p align="center"> Recommend new arxiv papers of your interest daily according to your Zotero library.
    <br> 
</p>

> [!IMPORTANT]
> Please keep an eye on this repo, and merge your forked repo in time when there is any update of this upstream, in order to enjoy new features and fix found bugs.

## 🧐 About <a name = "about"></a>

> Track new scientific researches of your interest by just forking (and staring) this repo!😊

*Zotero-arXiv-Daily* finds arxiv papers that may attract you based on the context of your Zotero library, and then sends the result to your mailbox📮. It can be deployed as Github Action Workflow with **zero cost**, **no installation**, and **few configuration** of Github Action environment variables for daily **automatic** delivery.

## ✨ Features
- Totally free! All the calculation can be done in the Github Action runner locally within its quota (for public repo).
- AI-generated TL;DR for you to quickly pick up target papers.
- Affiliations of the paper are resolved and presented.
- Links of PDF and code implementation (if any) presented in the e-mail.
- List of papers sorted by relevance with your recent research interest.
- Fast deployment via fork this repo and set environment variables in the Github Action Page.
- Support LLM API for generating TL;DR of papers.
- Ignore unwanted Zotero papers using a list of glob patterns.
- Support multiple sources of papers to retrieve:
  - arxiv
  - biorxiv
  - medrxiv
  - OpenAlex journal articles and reviews selected by ISSN

## 📷 Screenshot
![screenshot](./assets/screenshot.png)

## 🚀 Usage
### Quick Start
1. Fork (and star😘) this repo.
![fork](./assets/fork.png)

2. Set Github Action environment variables.
![secrets](./assets/secrets.png)

Below are all the secrets you need to set. They are invisible to anyone including you once they are set, for security.

| Key |Description | Example |
| :---  | :---  | :--- |
| ZOTERO_ID  | User ID of your Zotero account. **User ID is not your username, but a sequence of numbers**Get your ID from [here](https://www.zotero.org/settings/security). You can find it at the position shown in this [screenshot](https://github.com/TideDra/zotero-arxiv-daily/blob/main/assets/userid.png). | 12345678  |
| ZOTERO_KEY | An Zotero API key with read access. Get a key from [here](https://www.zotero.org/settings/security).  | AB5tZ877P2j7Sm2Mragq041H   |
| SENDER | The email account of the SMTP server that sends you email. | abc@qq.com |
| SENDER_PASSWORD | The password of the sender account. Note that it's not necessarily the password for logging in the e-mail client, but the authentication code for SMTP service. Ask your email provider for this.   | abcdefghijklmn |
| RECEIVER | The e-mail address that receives the paper list. | abc@outlook.com |
| OPENAI_API_KEY | API Key when using the API to access LLMs. You can get FREE API for using advanced open source LLMs in [SiliconFlow](https://cloud.siliconflow.cn/i/b3XhBRAm). | sk-xxx |
| OPENAI_API_BASE | API URL when using the API to access LLMs. | https://api.siliconflow.cn/v1 |

Then you should also set a public variable `CUSTOM_CONFIG` for your custom configuration.
![vars](./assets/repo_var.png)
![custom_config](./assets/config_var.png)
Paste the following content into the value of `CUSTOM_CONFIG` variable:
```yaml
zotero:
  user_id: ${oc.env:ZOTERO_ID}
  api_key: ${oc.env:ZOTERO_KEY}
  include_path: null # Or e.g. ["2026/survey/**", "2026/reading-group/**"]

email:
  sender: ${oc.env:SENDER}
  receiver: ${oc.env:RECEIVER}
  smtp_server: smtp.qq.com
  smtp_port: 465
  sender_password: ${oc.env:SENDER_PASSWORD}

llm:
  api:
    key: ${oc.env:OPENAI_API_KEY}
    base_url: ${oc.env:OPENAI_API_BASE}
  generation_kwargs:
    model: gpt-4o-mini

source:
  arxiv:
    category: ["cs.AI","cs.CV","cs.LG","cs.CL"]
    include_cross_list: false # Set to true to include arXiv cross-list papers in these categories.

executor:
  debug: ${oc.env:DEBUG,null}
  source: ['arxiv']
```
Set `source.arxiv.include_cross_list: true` if you want cross-listed papers included.
>[!NOTE]
> `${oc.env:XXX,yyy}` means the value of the environment variable `XXX`. If the variable is not set, the default value `yyy` will be used.

Here is the full configuration, `???` means the value must be filled in:
```yaml
zotero:
  user_id: ??? # User ID of your Zotero account.
  api_key: ??? # An Zotero API key with read access.
  include_path: null # A list of glob patterns marking the Zotero collections that should be included. Example: ["2026/survey/**", "2026/reading-group/**"]

source:
  arxiv:
    category: null # The categories of target arxiv papers. Find the abbr of your research area from [here](https://arxiv.org/category_taxonomy). Example: ["cs.AI","cs.CV","cs.LG","cs.CL"]
    include_cross_list: false # Whether to include arXiv cross-list papers in subscribed categories. Example: true
  biorxiv:
    category: null # The categories of target biorxiv papers. Find categories from [here](https://www.biorxiv.org/). Example: ["biochemistry","animal behavior and cognition"]
  medrxiv:
    category: null # The categories of target medrxiv papers. Find categories from [here](https://www.medrxiv.org/) Example: ["psychiatry and clinical psychology", "neurology"]

email:
  sender: ??? # The email account of the SMTP server that sends you email. Example: abc@qq.com
  receiver: ??? # The email account that receives the paper list. Example: abc@outlook.com
  smtp_server: ??? # The SMTP server that sends the email. Ask your email provider (Gmail, QQ, Outlook, ...) for its SMTP server. Example: smtp.qq.com
  smtp_port: ??? # The port of SMTP server. Example: 465
  sender_password: ??? # The password of the sender account. Note that it's not necessarily the password for logging in the e-mail client, but the authentication code for SMTP service. Ask your email provider for this. Example: abcdefghijklmn

llm:
  api:
    key: ??? # API Key of your LLM API. Example: sk-xxx
    base_url: ??? # API URL of your LLM API. Example: https://api.openai.com/v1
  generation_kwargs:
  # Arguments for the LLM API. See [here](https://platform.openai.com/docs/api-reference/chat/create) for more details.
    max_tokens: 768
    model: ???
  affiliation_generation_kwargs:
    max_tokens: 128
  language: English # Preferred language for the TL;DR. Example: English

reranker:
  # Optional additive journal bonuses. ISSNs are authoritative; names are a fallback.
  venue_bonus_min_deepseek_score: 6.0
  venue_bonuses:
    "2522-5839": 0.8 # Nature Machine Intelligence
  local:
    model: jinaai/jina-embeddings-v5-text-nano # The Hugging Face model name of the local embedding model. Example: jinaai/jina-embeddings-v5-text-nano
    encode_kwargs:
    # The kwargs for the encode method of the local embedding model. Details see [here](https://www.sbert.net/docs/package_reference/SentenceTransformer.html#sentence_transformers.SentenceTransformer.encode)
      task: retrieval
      prompt_name: document
  api:
    key: null # API Key of your embedding model API. Example: sk-xxx
    base_url: null # API URL of your embedding model API. Example: https://api.openai.com/v1
    model: null # The model name of the embedding model. Example: text-embedding-3-large
    batch_size: null # The batch size for embedding API requests. Adjust to match your provider's limit. Example: 64
  hybrid_llm:
    llm_candidate_num: 100
    llm_global_candidate_num: 70
    llm_high_impact_candidate_num: 30
    llm_high_impact_min_score: 0.20
    evidence_per_candidate: 5
    max_abstract_chars: 700
    max_evidence_abstract_chars: 500
    deepseek_score_weight: 0.7

executor:
  debug: false # Whether to use debug mode. Example: true
  send_empty: false # Whether to send an empty email even if no new papers today. Example: true
  max_paper_num: 100 # The maximum number of the papers presented in the email. Example: 100
  include_all_deepseek_score_at_least: null # Also email every successful DeepSeek score at or above this 0-10 threshold. Example: 8.0
  recommendation_history_path: .cache/recommendation-history.json
  recommendation_history_days: 60
  recommendation_funnel_path: outputs/recommendation-funnel.json
  source: ??? # The sources of papers to retrieve. Example: ['arxiv','biorxiv','medrxiv']
  reranker: local # The reranker to use. Example: 'local' or 'api'
```

That's all! Now you can test the workflow by manually triggering it:
![test](./assets/test.png)

> [!NOTE]
> The Test-Workflow Action is the debug version of the main workflow (Send-emails-daily), which always retrieve 5 arxiv papers regardless of the date. The main workflow is automatically triggered every day and keeps papers published today or in the previous valid workday window: Monday includes Saturday, while the first workday after a Chinese holiday looks back to the nearest preceding workday. If no papers were published in that window, you may see "No new papers found" in the log.

Then check the log and the receiver email after it finishes.

The main workflow runs at 06:00 Asia/Shanghai with a fallback at 08:37. GitHub may delay or skip scheduled runs. The workflow serializes runs on each branch. After SMTP acceptance it publishes a date-only receipt for seven days. Scheduled and manual sends skip days with a receipt. Manual previews bypass this check. If receipt upload fails after SMTP acceptance, check the logs before retrying because a duplicate is possible.

### Local Running
Supported by [uv](https://github.com/astral-sh/uv), this workflow can easily run on your local device if uv is installed:
```bash
# set all the environment variables
# export ZOTERO_ID=xxxx
# ...
cd zotero-arxiv-daily
uv run main.py
```

## 🚀 Sync with the latest version
This project is in active development. You can subscribe this repo via `Watch` so that you can be notified once we publish new release.

![Watch](./assets/subscribe_release.png)


## 📖 How it works
*Zotero-arXiv-Daily* retrieves the user's Zotero corpus and new candidate papers from the configured sources. The repository configuration requests 14 Shanghai calendar dates of OpenAlex journal articles and reviews, including today, to cover indexing delays. arXiv and bioRxiv continue to use the recent-publication window with weekend and Chinese-holiday grace. The final date filter applies each source's window. A 60-day recommendation history removes papers already sent before reranking.

Paper-source request failures are isolated so available sources can still reach email delivery. bioRxiv/medRxiv requests have connect/read timeouts and retry invalid JSON or malformed collection responses up to three attempts. If arXiv's metadata API remains unavailable after its retries (including HTTP 406, 429, or temporary server errors), retrieval uses the already fetched Atom feed's titles, abstracts, authors and announcement dates for remaining papers, preserving earlier successful API batches. RSS fallback papers have no downloaded full text; institution extraction may therefore be unavailable. The recommendation funnel report records each source as `success`, `degraded`, or `failed`, including fallback warnings and request errors. If every source raises a retrieval error, the run fails explicitly.

The hybrid reranker embeds every unseen candidate. Within its 100-paper LLM budget it first selects the global embedding top 70, then reserves up to 30 slots for configured high-impact journals whose embedding relevance is at least `0.20`, and fills any unused slots globally. These reserve slots guarantee evaluation, not email exposure. Papers are scored in independent batches of 10; a failed batch falls back to embedding relevance without disabling successful or later batches.

For a successfully scored paper, blended relevance is `0.7 * DeepSeek score + 0.3 * embedding score`. Unscored and failed-batch papers use their embedding score. The final ranking score is:

`final score = max(0, blended relevance + venue adjustment + feedback adjustment)`

- Both DeepSeek and embedding relevance are on a 0–10 scale.
- A positive venue bonus is allowed only when the paper was actually scored by DeepSeek and its DeepSeek relevance is at least `6.0`. Small negative adjustments lower peripheral journals after relevance scoring, including embedding fallback papers. OpenAlex ISSNs are matched first; an exact case-insensitive venue name remains a fallback. Configured adjustments range from `-0.30` to `+0.80`.
- `feedback adjustment` is the existing additive preference/feedback score, such as positive keywords or explicit likes and dislikes.

The repository's `config/feedback.json` now lists focused phrases for macromolecular ensemble representation learning and protein mutation or variant function prediction. A title or abstract match adds a bounded preference score after Zotero-based relevance ranking; edit `positive_keywords` to refine the topics. Previously emailed papers remain subject to the recommendation history.

For example, a Nature Machine Intelligence paper with embedding relevance `7.0` and DeepSeek relevance `8.0` receives blended relevance `7.7` and the `+0.80` venue bonus, for `8.5` before feedback. A failed-batch paper receives no venue bonus, even if it is from the same journal. Venue bonuses are applied before email selection. The email contains the final-ranking top `max_paper_num` papers plus every remaining successfully evaluated paper whose raw DeepSeek relevance reaches `include_all_deepseek_score_at_least`; the custom configuration uses 30 and 8.0 respectively. If `rerank_candidate_num` is configured, that earlier candidate limit is applied first; the repository default leaves it unset.

Every run incrementally writes `outputs/recommendation-funnel.json` with separate selected, attempted, scored, and fallback counts plus per-paper embedding scores, DeepSeek scores, score sources, venue bonuses, and rank changes. GitHub Actions uploads this report as an artifact and restores recommendation history on the next run. History is recorded only after email delivery succeeds; previews and failed sends do not suppress papers from future runs.

Each emailed paper is summarized from its title and retrieved abstract only. The 768-token response budget asks for a short explanation of the research problem, method, results, and conclusion wherever the abstract supports them. Unsupported details are omitted. If the model returns usable prose, it is kept even when it is not JSON; incomplete structured output keeps only informative fields. If generation fails or gives no useful content, the email shows a clearly labeled excerpt of the original abstract. Affiliations use trusted source metadata first (OpenAlex first/corresponding authors and bioRxiv/medRxiv corresponding institutions), then a separate 128-token extraction from the available paper preview. Only first-author and corresponding-author institutions are shown; no institution is inferred from an abstract.

## 📌 Limitations
- The recommendation algorithm is very simple, it may not accurately reflect your interest. Welcome better ideas for improving the algorithm!
- High `MAX_PAPER_NUM` can lead the execution time exceed the limitation of Github Action runner (6h per execution for public repo, and 2000 mins per month for private repo). Commonly, the quota given to public repo is definitely enough for individual use. If you have special requirements, you can deploy the workflow in your own server, or use a self-hosted Github Action runner, or pay for the exceeded execution time.


## 📃 License
Distributed under the AGPLv3 License. See `LICENSE` for detail.

## ❤️ Acknowledgement
- [pyzotero](https://github.com/urschrei/pyzotero)
- [arxiv](https://github.com/lukasschwab/arxiv.py)
- [sentence_transformers](https://github.com/UKPLab/sentence-transformers)

## ☕ Buy Me A Coffee
If you find this project helpful, welcome to sponsor me via WeChat or via [ko-fi](https://ko-fi.com/tidedra).
![wechat_qr](assets/wechat_sponsor.JPG)


## 🌟 Star History

[![Star History Chart](https://api.star-history.com/svg?repos=TideDra/zotero-arxiv-daily&type=Date)](https://star-history.com/#TideDra/zotero-arxiv-daily&Date)
