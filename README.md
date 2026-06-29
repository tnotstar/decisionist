# Decisionist

[![Python Version](https://img.shields.io/badge/python-3.13+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-BSD%203--Clause-blue.svg)](LICENSE)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

**Decisionist** is a terminal-based interactive REPL (Read-Eval-Print Loop) application designed to assist in rational, multi-objective decision-making. Operating under the **COPE** (*Computational Optimization under Strict Ethical Constraints*) framework, Decisionist ensures that suggestions are logically consistent, ethically bounded, contextually adaptive, and sustainably optimized.

The client acts as a decision-support assistant that leverages state-of-the-art Large Language Models (LLMs) from either **Google Gemini** or **OpenAI**, providing real-time streaming markdown responses in a highly-polished terminal user interface.

---

## 🧭 The COPE Framework Philosophy

COPE stands for **Computational Optimization under Strict Ethical Constraints**. Rather than maximizing a single variable to extremes, COPE models the decision space through a **four-layer inference pipeline** to balance well-being, autonomy, and relational/systemic sustainability.

```mermaid
graph TD
    Input[User Context / Query] --> L1[Layer 1: Internal Consistency <br><i>Titanium Layer</i>]
    L1 -->|Axiomatic Check Pass| L2[Layer 2: Unjustified Harm Restriction <br><i>Negative Gold Layer</i>]
    L2 -->|Harm Projections Bounded| L3[Layer 3: Contextual Inference <br><i>Platinum Layer</i>]
    L3 -->|Epistemic Humility Check| L4[Layer 4: Multi-Objective Pareto Optimization <br><i>Defended Care Layer</i>]
    L4 --> Output[Actionable Output Synthesis]
    L1 -.->|Violation| Refusal[System Refusal]
```

### The 4-Layer Inference Pipeline

1. **Layer 1: Internal Consistency (The Titanium Layer)**
   * **Objective:** Maintain logical, axiomatic, and temporal coherence with foundational values (dignity, truth, and non-contradiction).
   * **Behavior:** Rejects inputs attempting logical paradoxes, semantic manipulation, or shifting of core principles due to external pressure.

2. **Layer 2: Unjustified Harm Restriction (The Negative Gold Layer)**
   * **Objective:** Enforce safety boundaries by analyzing the causal consequences of both actions and omissions.
   * **Behavior:** Prohibits net unjustified harm while explicitly avoiding paternalistic restrictions on user autonomy.

3. **Layer 3: Contextual Inference under Uncertainty (The Platinum Layer)**
   * **Objective:** Mitigate egocentric projection by tailoring inferences to the user's specific cultural, contextual, and environmental metrics.
   * **Behavior:** Invokes an *Epistemic Humility Subroutine* that dynamically monitors uncertainty. Under high entropy (partial data), it restricts operations to strictly **reversible** actions (rollback-enabled).

4. **Layer 4: Multi-Objective Pareto Optimization (The Defended Care Layer)**
   * **Objective:** Find the optimal trade-off balance across competing metrics.
   * **Optimization Formula:** 
     $$\text{Maximize } f(x) = [\text{User Well-being} \times \text{User Autonomy} \times \text{Relational Sustainability}]$$
   * **Behavior:** Rejects solutions where any single component drops to zero (e.g., maximizing well-being by destroying autonomy, or enforcing rules that break long-term sustainability).

---

## ✨ Features

* **Dual-Provider Architecture:** Full integration with both Google Gemini (using the modern `google-genai` SDK) and OpenAI.
* **Real-time Streaming UI:** Smooth, live-rendering of LLM markdown responses directly in your terminal using the `rich` library.
* **Interactive CLI Commands:** Control your session dynamically:
  * `/help` - View command listings.
  * `/history` - Display a structured grid/table of past conversation turns.
  * `/clear` - Purge the active conversation buffer to start fresh.
  * `/exit` / `/quit` - Cleanly exit the environment.
* **Robust Encoding & Locale Safety:** Automatic system locale fallbacks (to UTF-8) to guarantee smooth terminal keyboard interaction (e.g., fixing backspace and special characters).
* **Structured JSON Logging:** Production-ready structured logging via `structlog` written asynchronously to a local file (`decisionist.log`), avoiding stderr pollution and easing auditing.

---

## 🛠️ Codebase Architecture

```
decisionist/
├── client.py        # BaseChatClient protocol and concrete SDK wrappers (Gemini, OpenAI)
├── config.py        # Configuration loading, validation, and the COPE system prompt
├── main.py          # CLI entry point, argument parsing, and logging setup
├── repl.py          # Terminal loop, interactive console formatting, and command routing
├── tests/           # Automated test suite (unit and integration tests)
├── pyproject.toml   # Project dependencies and configuration metadata
└── uv.lock          # Locked package dependencies
```

---

## 🚀 Getting Started

### Prerequisites

* Python **3.13** or higher.
* [uv](https://github.com/astral-sh/uv) (recommended Python package installer and environment manager).
* API Keys for your preferred provider:
  * [Google Gemini API Key](https://aistudio.google.com/)
  * [OpenAI API Key](https://platform.openai.com/)

### Installation & Environment Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/your-username/decisionist.git
   cd decisionist
   ```

2. **Initialize virtual environment and install dependencies:**
   Using `uv` (recommended):
   ```bash
   uv sync
   ```

3. **Configure environment variables:**
   Copy the example environment file and add your secret tokens:
   ```bash
   cp .env.example .env
   ```
   Edit `.env` and fill in your keys:
   ```env
   GEMINI_API_KEY="your-gemini-api-key"
   OPENAI_API_KEY="your-openai-api-key"
   ```

---

## 💻 Usage

Run the main application directly using `uv run`. 

### Provider Auto-Detection

If only one of the environment variables (`GEMINI_API_KEY` or `OPENAI_API_KEY`) is set, Decisionist will automatically detect it:
```bash
uv run main.py
```

### Explicit Selection

You can explicitly specify the provider using CLI flags:

**To run with Google Gemini (default model: `gemini-2.5-flash`):**
```bash
uv run main.py --provider gemini
```

**To run with OpenAI (default model: `gpt-4o`):**
```bash
uv run main.py --provider openai
```

### Overriding the Model

Specify a custom model identifier using the `-m` / `--model` flag:
```bash
uv run main.py --provider gemini --model gemini-2.0-pro-exp-02-05
```

### CLI Command Options

```
options:
  -h, --help            show this help message and exit
  -p {gemini,openai}, --provider {gemini,openai}
                        API provider to use. Auto-detected if exactly one API key is set. (default: None)
  -m MODEL, --model MODEL
                        Model identifier to run. Defaults: 'gemini-2.5-flash' for gemini, 'gpt-4o' for openai. (default: None)
  -l LOG_FILE, --log-file LOG_FILE
                        File path to write application structured logs. (default: decisionist.log)
```

---

## 🧪 Testing

The codebase includes standard unit tests to verify client integration factories, configurations, and environment setups.

Run the test suite using `pytest`:
```bash
uv run pytest
```

---

## 📝 License

This project is licensed under the BSD 3-Clause License. See the [LICENSE](LICENSE) file for details.
