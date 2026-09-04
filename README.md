
# RAG-Based Arithmetic Word Problem Solver

An **Agentic Framework** for solving arithmetic word problems using Retrieval-Augmented Generation (RAG), Knowledge Graphs, and Large Language Models.

## 📄 Project Report

👉 [View Project Report](https://drive.google.com/file/d/1ErHRPVciQgX3fo7Mq6PAhGSdloI2ZZc6/view?usp=sharing)

---

## Overview

Large Language Models (LLMs) often hallucinate on arithmetic reasoning tasks — producing plausible-sounding but logically incorrect steps. This project addresses that by combining:

- **Dense vector retrieval** (FAISS) to fetch similar solved problem templates
- **Knowledge graph extraction** (LangChain + NetworkX) to represent entities and relationships
- **LLM reasoning** (Gemini 2.5 Flash, GPT-5 Mini, GPT-5 Nano) guided by retrieved context

The result is a system that is more accurate, interpretable, and robust than a standalone LLM for arithmetic word problems.

---

## System Architecture

```
User Query
    │
    ▼
┌─────────────────────────────────────────────────┐
│                   BACK END                       │
│                                                  │
│  ┌──────────────┐    ┌──────────────────────┐   │
│  │ RAG Retrieval│───▶│  Knowledge Graph     │   │
│  │ (FAISS Store)│    │  (LangChain + NX)    │   │
│  └──────────────┘    └──────────┬───────────┘   │
│         │                       │               │
│         │            ┌──────────▼───────────┐   │
│         └───────────▶│  Solution Generation │   │
│                      │  (KG Triplets +      │   │
│                      │   Template + LLM)    │   │
│                      └──────────┬───────────┘   │
└─────────────────────────────────┼───────────────┘
                                  ▼
                         ┌────────────────┐
                         │   FRONT END    │
                         │  (React.js)    │
                         │  Solution,     │
                         │  Graph, RAG    │
                         │  Context       │
                         └────────────────┘
```

---

## ✨ Features

- 🔍 **Semantic Retrieval** — Finds top-3 similar solved problems from the knowledge base using FAISS similarity search
- 🕸️ **Knowledge Graph** — Extracts entities and relationships from the problem as subject-predicate-object triples
- 🤖 **Multi-LLM Support** — Choose between Gemini 2.5 Flash, GPT-5 Mini, and GPT-5 Nano
- ✅ **Answer Verification** — A second LLM verifies the generated answer independently
- 💬 **Chat History** — Continue the conversation with follow-up questions in context
- 🖥️ **React Frontend** — Intuitive UI with graph visualization, retrieved templates, and solution display
- 🔧 **Modular Architecture** — Each component (retriever, graph, generator) works independently

---

## 🗂️ Datasets

| Dataset | Size | Description |
|---|---|---|
| **GSM8K** | 7,287 problems | Grade school math, multi-step reasoning (OpenAI) |
| **MathQA** | 9,000 problems | High school / competitive exam problems (AQuA-RAT based) |
| **Custom** | 120 problems | Competitive exam questions (CAT, Bank, Government exams) |

Each entry is structured as: `Question → Solution Template → Answer`

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| **Frontend** | React.js |
| **Backend** | Flask / FastAPI (Python 3.10) |
| **Embeddings** | `all-MiniLM-L6-v2` (384-dim), `text-embedding-3-small` (1536-dim) |
| **Vector Store** | FAISS (IndexFlatL2) |
| **RAG Framework** | LangChain |
| **Graph** | LangChain Graph Extraction + NetworkX |
| **LLMs** | Gemini 2.5 Flash, GPT-5 Mini, GPT-5 Nano |
| **Data Processing** | Pandas, NumPy |
| **Visualization** | Matplotlib |

---

## ⚙️ Setup & Installation

### Prerequisites

- Python 3.10+
- Node.js (for React frontend)
- OpenAI API key (for GPT models and `text-embedding-3-small`)
- Google API key (for Gemini)

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/rag-arithmetic-solver.git
cd rag-arithmetic-solver
```

### 2. Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Environment Variables

Create a `.env` file in the `backend/` directory:

```env
OPENAI_API_KEY=your_openai_api_key
GOOGLE_API_KEY=your_google_api_key
FAISS_INDEX_PATH=./data/faiss_index
EMBEDDINGS_MODEL=all-MiniLM-L6-v2
```

### 4. Generate Embeddings & Build FAISS Index

```bash
python scripts/generate_embeddings.py --dataset gsm8k
python scripts/generate_embeddings.py --dataset mathqa
```

### 5. Run the Backend

```bash
python app.py
```

### 6. Frontend Setup

```bash
cd ../frontend
npm install
npm start
```

The app will be available at `http://localhost:3000`.

---

## 📊 Performance

### Embedding Model Comparison

| Metric | all-MiniLM-L6-v2 | text-embedding-3-small |
|---|---|---|
| Embedding Generation | 115 ms | 343 ms |
| FAISS Search Time | 1–2.5 sec | 2–4 sec |
| Memory | 80 MB | 110 MB |
| Dimensions | 384 | 1536 |

### Model Accuracy — With RAG (text-embedding-3-small)

| Dataset | Gemini 2.5 | GPT-5 Mini | GPT-5 Nano |
|---|---|---|---|
| GSM8K | 92% | **95%** | 90% |
| MathQA | 96% | **95%** | 93% |
| Custom | 87% | **86%** | 91.67% |

### LLM Response Time

| Model | Response Time |
|---|---|
| Gemini 2.5 Flash | 20–30 sec |
| GPT-5 Mini | 25–45 sec |
| GPT-5 Nano | 25–45 sec |

---

## 🖥️ Hardware Requirements (Minimum)

- **Processor**: Intel Core i3 or equivalent
- **RAM**: 8 GB
- **Storage**: 50 GB SSD (for datasets, embeddings, FAISS index)
- **GPU**: Optional (accelerates embedding generation)

## Sample Images of UI
Dashboard image
<img width="532" height="240" alt="image" src="https://github.com/user-attachments/assets/f48d9c73-53ea-4c66-9e37-ccf74b26cfbe" />


Generated Knowledge graph image
<img width="475" height="312" alt="image" src="https://github.com/user-attachments/assets/729b653b-6e13-424b-b555-d3ddc00bbfa4" />



---

## 📁 Project Structure

```
rag-arithmetic-solver/
├── backend/
│   ├── app.py                  # Flask/FastAPI entry point
│   ├── retrieval/              # FAISS retrieval module
│   ├── knowledge_graph/        # LangChain graph extraction
│   ├── generation/             # LLM prompt & answer generation
│   ├── verification/           # Answer verification module
│   ├── data/                   # Datasets & FAISS index
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/         # React components
│   │   └── App.jsx
│   └── package.json
├── scripts/
│   ├── generate_embeddings.py
│   └── preprocess_data.py
└── README.md
```

---

## 🔮 Future Scope

- 🌍 **Multilingual support** for non-English arithmetic problems
- 📐 **Expanded datasets** — algebra, geometry, number theory
- 🔗 **Hybrid retrieval** — combining vector similarity + keyword + graph similarity
- 🧠 **Fine-tuned LLM** on arithmetic reasoning datasets
- 📱 **Mobile app** deployment via Docker/Kubernetes
- 🧑‍🏫 **Human evaluation** studies with educators and students

---

## 📚 References

1. Wei et al., *Chain-of-Thought Prompting Elicits Reasoning in LLMs* — arXiv:2201.11903
2. He-Yueya et al., *Solving Math Word Problems by Combining LLMs with Symbolic Solvers* — arXiv:2304.09102
3. Peng et al., *Knowledge Graphs: Opportunities and Challenges* — AI Review, 2023
4. Gao et al., *RAG for LLMs: A Survey* — arXiv:2312.10997
5. Yang et al., *Learning by Analogy: Enhancing Few-Shot Prompting for MWP Solving* — arXiv:2411.16454
6. Amini et al., *MathQA: Towards Interpretable Math Word Problem Solving* — arXiv:1905.13319
7. Douze et al., *The FAISS Library* — arXiv:2401.08281

---

