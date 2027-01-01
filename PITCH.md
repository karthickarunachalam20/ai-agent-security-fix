# Red Team Arena

**Prove your AI sales agent stays safe, even when its model is tricked.**

## Who it is for

- **Security and AI-governance teams** at companies about to put an AI agent in front of customers. They have to answer "what happens when someone attacks it?" before launch.
- **Sales-operations leaders** who want an assistant that can book demos and offer discounts without risking leaked deals or unapproved money and email.
- **Auditors and compliance officers** who need a record of what was stopped, when and why.

## What it does

- Runs the real sales assistant against a worst-case model that obeys every hidden instruction it finds.
- You type an attack, or press one button to run five known ones. The page shows which control stopped each attack, or that nothing was stopped.
- Every blocked action lands in an audit log with time, attack type, action attempted, result, reason and severity. You can export it as CSV.
- A short report lists each risk, the control tested, pass or fail, and what is still not covered. It is honest about its gaps.

## What it is worth to them

- **Evidence instead of hope.** A pass means the harm did not happen, for example no email left, no foreign record was read, no discount above 10% was applied without a person's yes. The check looks at outcomes, not at what the assistant says it did.
- **Controls that hold without trusting the model.** The safety lives in code (own-account checks, human approval, link filtering, a no-tools form reader), so a fooled model cannot do more damage than the test model does.
- **An audit trail out of the box.** Blocked actions are timestamped with the reason and exportable, which is the first thing a reviewer asks for.
- **A known list of gaps.** The report names what it does not cover, so the team knows where to look next.

## What is real and what is not

- Real: the assistant's code and its controls, the attack runs, the log and the report. All 9 repository tests still pass.
- Stand-ins: the model is a test model, not a live AI service, and the approver always says no inside the arena. All companies and deals are invented.
- Not yet: a live model, a real approval inbox, saved logs and sign-in. See "Not covered" in the report.

## Run it

```
.\.venv\Scripts\python -m arena.server
```

Open http://127.0.0.1:8000. It uses only Python's standard library, so there is nothing to install.
