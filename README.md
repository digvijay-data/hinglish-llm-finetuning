# Hinglish Support LLM

[![CI](https://github.com/digvijay-data/hinglish-llm-finetuning/actions/workflows/ci.yml/badge.svg)](https://github.com/digvijay-data/hinglish-llm-finetuning/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.12%20%7C%203.13-blue)
![License](https://img.shields.io/badge/license-MIT-green)

**A small open-source LLM, fine-tuned to answer Hinglish customer messages for an online store.** It reads
"size chhota hai, badal do", picks the action the shop should take, and writes the reply in Hinglish. Training
took 58 minutes on 4 CPU cores with no GPU.

![Demo](docs/screenshots/demo.gif)

## The result

Tested on **209 made-up customer messages**, written one by one apart from the training phrases and fixed before training started:

| Model | Right action | Right request type | Fully correct | Seconds per message |
|---|---:|---:|---:|---:|
| Qwen3 0.6B, untrained, same short prompt | 0% | 4% | 0% | 1.1 |
| Qwen3 0.6B, untrained, full rulebook + 4 examples | 37% | 48% | 3% | 1.9 |
| Qwen3 4B, untrained, full rulebook + 4 examples | 88% | **93%** | 28% | 6.1 |
| **Qwen3 0.6B, fine-tuned, short prompt** | **89%** (95% CI 85 to 94) | 87% | **87%** | **0.6** |

**What this means:** the trained 0.6B model picks the right action as often as a model about 7 times its size that is
given the full rulebook (the gap is within the margin of error), and answers about 10 times faster on the same machine.

**Where the 4B model is better:** it understands the request type more often (93% against 87%). Its low "fully correct"
score comes mostly from one habit: it copies the order ID from the order line even when the customer did not write one.
With that check left out it scores 74%, and the trained model 87%.

"Fully correct" means all of these pass: valid JSON with known labels, request type, order ID, action, the key date is in the reply, no
date or amount that is missing from the order, and the reply is in the customer's language.

### What reaches the customer

A wrong answer does harm only when it is sent. So every answer passes a safety check, and then a second opinion: a small
text classifier, which is not an LLM, reads the message on its own. If the two disagree about what the customer wants, a
person takes the chat. On the same 209 messages:

| | Sent without a person | Of these, wrong action | Handed to a person |
|---|---:|---:|---:|
| Safety check only | 147 | 16 (11%) | 62 |
| **With the second opinion** | **122** | **5 (4%)** | 87 |

The price is that 28 messages go to a person that did not need one, against 6 before. In 60 cases the store policy itself
asks for a person. The rule was chosen on the 57 development messages, where it stopped all 3 wrong replies.
`python scripts/safety.py` repeats this from the stored answers in a few seconds.

### Check on real people's messages

The support messages were made up for this project, so I ran the same training recipe on
[Hinglish-TOP](https://github.com/google-research-datasets/Hinglish-TOP-Dataset), where Google had people write Hinglish
requests to a voice assistant. The task is to name the intent out of 58.

| Model | Right intent |
|---|---:|
| Qwen3 0.6B, untrained, with the list of intents + 8 examples | 9.5% (200 messages) |
| Classic text classifier, no LLM | 83.7% (1,000 messages) |
| **Qwen3 0.6B, fine-tuned** (15 minutes) | **84.3%** (1,000 messages) |

### When you do not need an LLM

If you only want to sort messages by type, a classic text classifier does the job. On my 209 messages it named the request
type right 89% of the time, against 87% for the tuned model. The tuned model earns its place when you also want the action,
the order ID and a reply in the customer's language from one step.

## The problem

Indian stores get most support messages in Hinglish: "paise kat gaye par order nahi bana". Spelling changes from person to
person (nahi, nhi, nai). Small open models understand little of it, and large hosted models cost money per message and
need customer chats to leave the company. A small tuned model runs on the shop's own server.

## How it works

```mermaid
flowchart LR
  msg[Customer message<br/>on WhatsApp] --> prompt
  db[(Shop database<br/>order of this phone number)] -- one line of facts --> prompt[Short prompt]
  prompt --> llm[Qwen3 0.6B<br/>+ trained adapter, 20 MB]
  llm --> json[JSON: request type,<br/>order ID, action, reply]
  json --> guard{Safety check}
  guard -- fails --> human[Hand over<br/>to a person]
  guard -- passes --> second{Second opinion<br/>same request?}
  second -- agrees --> send[Send reply,<br/>run action]
  second -- disagrees --> human
```

1. **Look up.** The shop system finds the order for the customer's phone number and adds one line about it.
2. **Answer.** The model returns JSON with the request type, order ID, action and reply.
3. **Check.** Code compares the answer with the store policy and the order. A wrong action, a made-up date or an order ID
   that is not on this number goes to a person instead.
4. **Ask twice.** A small classifier names the request too. If it reads the message differently, a person decides.

Example output:

```json
{"intent": "exchange_request", "order_id": null, "action": "start_exchange",
 "reply": "Cotton Kurta ka exchange ho jayega, window 28 Dec tak khuli hai. Aapko kaunsa size ya colour chahiye?"}
```

## How it was trained

| | |
|---|---|
| Base model | [Qwen3-0.6B](https://huggingface.co/Qwen/Qwen3-0.6B) (Apache-2.0) |
| Method | LoRA, rank 16: 10.1M of 596M weights are trained |
| Data | 3,000 messages: 11 request types, 12 order states, 12 actions |
| Labels | The action comes from the policy table in [`hindesk/policy.py`](hindesk/policy.py), so labels cannot contradict the policy |
| Hardware | 4 CPU cores, 15 GB RAM, no GPU |
| Time | 58 minutes for 2 passes over the data |
| Loss on unseen messages | 3.18 before, 0.018 after |

The training loop is plain PyTorch in [`scripts/train.py`](scripts/train.py). Two changes made CPU training practical: it
computes output scores only for the answer tokens, and it turns off LoRA dropout, which had been taking up to half of each step.

![Training](docs/screenshots/06_training.png)

## The app

| Return window closed | Payment taken, no order |
|---|---|
| ![Late return](docs/screenshots/02_late_return.png) | ![Payment](docs/screenshots/03_payment.png) |

| Results | Every test answer, mistakes included |
|---|---|
| ![Results](docs/screenshots/04_results.png) | ![Answers](docs/screenshots/05_answers.png) |

## Run it

```bash
git clone https://github.com/digvijay-data/hinglish-llm-finetuning && cd hinglish-llm-finetuning
pip install -r requirements.txt
streamlit run app/streamlit_app.py      # downloads Qwen3-0.6B (1.5 GB) the first time
```

Repeat the work:

```bash
python scripts/build_data.py                                   # build the data
python scripts/train.py                                        # train the adapter, about an hour
python scripts/evaluate.py --name tuned                        # score it on the 209 messages
python scripts/safety.py                                       # what the safety checks let through
pip install -r requirements-dev.txt && pytest                  # 37 tests, no model needed
```

Serve it as an API that works with the OpenAI SDK:

```bash
python scripts/export_gguf.py --llama-cpp ../llama.cpp         # one 639 MB file
llama-server -m merged/hinglish-support-q8.gguf --jinja
```

The compressed 639 MB file scored 89% on the right action, the same as the full model within the margin of error.

## What the second training round changed

The first model picked the right action on 88% of the test. Trying it by hand showed that it could miss messages that name
the item instead of the order, such as "mera saree kab aayega". I set aside 30 such messages as a separate check, added item
names to the training data and trained again. The right action went from 28 to 29 of those 30 and from 88% to 89% on the
test, both within the margin of error. So the 209 test messages were scored twice, and no test message was used for training.

## Limits

- **Test messages are made up, not from a real shop.** They were written separately from the training phrases, but in a
  similar style. Expect a lower score on real chats until some of them are added to the training data.
- **13% of answers are wrong**, mostly from misreading the request: "wapas mangwa lo raste se" (cancel) was taken as a return.
  The second opinion stops most of these, but not when both make the same mistake, as in this example.
- **Replies follow the trained wording.** The model fills in facts well but does not hold a long conversation: it answers
  one message at a time.
- **Roman script only.** Messages in Devanagari were not trained or tested.
- **Orders are invented** and no real shop system is connected.
- Speed was measured on one 4-core machine. The untrained short-prompt and fine-tuned rows ran in PyTorch in batches; the
  other two ran in llama.cpp, 4 at a time. The fine-tuned model in llama.cpp took 0.6 seconds.

## Project layout

```
hindesk/     policy, prompts, model loading, checks, safety guard, second opinion
scripts/     build data, train, evaluate, public benchmark, export
data/        training data and separate dev and test messages
adapter/     the trained weights (20 MB) and training log
results/     every model answer on every test message
app/         Streamlit demo
```

Code: [MIT](LICENSE). Qwen3 and Hinglish-TOP: Apache-2.0.

Built by [Digvijay](https://github.com/digvijay-data).
