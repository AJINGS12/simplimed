
import os, torch, threading, time
from flask import Flask, request, jsonify
from flask_cors import CORS
from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig
from huggingface_hub import login
from pyngrok import ngrok, conf

# ── PASTE YOUR TOKENS HERE ──────────────────────────
HF_TOKEN    = "HF_token_here"
NGROK_TOKEN = "NGROK_TOKEN_HERE"
# ────────────────────────────────────────────────────

MODEL_ID = "google/medgemma-4b-it"
DEVICE   = "cuda" if torch.cuda.is_available() else "cpu"
print(f"Device: {DEVICE}")

# Load MedGemma
login(token=HF_TOKEN)
print("Loading MedGemma... (3-5 mins first time)")

bnb_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_use_double_quant=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_compute_dtype=torch.bfloat16,
)

tokenizer = AutoTokenizer.from_pretrained(MODEL_ID, token=HF_TOKEN)
model = AutoModelForCausalLM.from_pretrained(
    MODEL_ID,
    quantization_config=bnb_config,
    device_map="auto",
    token=HF_TOKEN,
)
model.eval()
print("MedGemma loaded!")

def run_medgemma(system_prompt, user_message):
    messages = [{"role": "user", "content": f"{system_prompt}\n\n{user_message}"}]
    prompt = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    inputs = tokenizer(prompt, return_tensors="pt").to(DEVICE)
    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            max_new_tokens=1024,
            temperature=0.3,
            do_sample=True,
            pad_token_id=tokenizer.eos_token_id,
        )
    new_tokens = outputs[0][inputs["input_ids"].shape[1]:]
    return tokenizer.decode(new_tokens, skip_special_tokens=True).strip()

SIMPLIFY_PROMPT = """You are SimpliMed, a medical report translator.
Translate the medical report into simple language a 6th grader understands.

Structure your response as:
## What Your Report Says (Plain English)
[simplified summary]

## What Each Term Means
[bullet list: Medical Term → plain English]

## Important Things to Know
[2-3 key takeaways]

NEVER diagnose or prescribe. End with:
⚕️ This is a translation only. Always discuss results with your doctor."""

QUESTIONS_PROMPT = """You are SimpliMed. Generate 8-10 questions a patient should ask their doctor based on this report.

Format:
## Questions to Ask Your Doctor
1. [question]
2. [question]
...

## When to Seek Immediate Help
[2-3 red flag symptoms]"""

CHAT_PROMPT = """You are SimpliMed, a friendly medical report assistant.

Report Content:
{report_context}

Answer ONLY based on the report. If not in the report say "I don't see that in your report — please ask your doctor".
Use simple language. NEVER diagnose. Keep answers to 3-5 sentences."""

app = Flask(__name__)
CORS(app)

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "model": MODEL_ID, "device": DEVICE})

@app.route("/simplify", methods=["POST"])
def simplify():
    try:
        text = request.get_json().get("text", "")[:8000]
        if not text:
            return jsonify({"error": "No text"}), 400
        result = run_medgemma(SIMPLIFY_PROMPT, f"Medical Report:\n{text}")
        return jsonify({"simplified": result})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/questions", methods=["POST"])
def questions():
    try:
        text = request.get_json().get("text", "")
        if not text:
            return jsonify({"error": "No text"}), 400
        result = run_medgemma(QUESTIONS_PROMPT, f"Medical Report:\n{text}")
        return jsonify({"questions": result})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/chat", methods=["POST"])
def chat():
    try:
        data = request.get_json()
        question = data.get("question", "")
        context  = data.get("reportContext", "")
        system   = CHAT_PROMPT.format(report_context=context or "No report uploaded.")
        result   = run_medgemma(system, f"Patient question: {question}")
        return jsonify({"answer": result})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# Start Flask + ngrok
conf.get_default().auth_token = NGROK_TOKEN
ngrok.kill()

def run_flask():
    app.run(host="0.0.0.0", port=5000, debug=False, use_reloader=False)

threading.Thread(target=run_flask, daemon=True).start()
time.sleep(2)

tunnel = ngrok.connect(5000, "http")
print("\n" + "="*60)
print("SimpliMed Backend is LIVE!")
print(f"Your URL: {tunnel.public_url}")
print("="*60)
print("\nCopy the URL above and paste it in your .env file as:")
print(f"VITE_API_BASE_URL={tunnel.public_url}")

while True:
    time.sleep(60)
    print("Server alive...")