from transformers import AutoModelForCausalLM, AutoTokenizer
import torch

MODEL_NAME = "google/gemma-3-270m"

tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
model = AutoModelForCausalLM.from_pretrained(MODEL_NAME, torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32)

def generate_reflective_questions(reflection: str, num_questions: int = 3):
    prompt = f"""
You are a reflection assistant for ophthalmology students.
Generate {num_questions} thoughtful reflective questions based on this reflection.
Keep questions short, open-ended, and relevant to:
- patient communication
- clinical reasoning
- learning from experience

Reflection:
\"\"\"{reflection}\"\"\"

Questions:
"""

    inputs = tokenizer(prompt, return_tensors="pt")
    outputs = model.generate(
        **inputs,
        max_new_tokens=200,
        temperature=0.8,
        do_sample=True,
        pad_token_id=tokenizer.eos_token_id
    )
    text = tokenizer.decode(outputs[0], skip_special_tokens=True)

    # Extract questions cleanly
    if "Questions:" in text:
        text = text.split("Questions:")[-1].strip()
    questions = [q.strip("-•1234567890. ") for q in text.split("\n") if len(q.strip()) > 0]

    return questions[:num_questions]


def main():
    with open('derethil.txt', 'r') as file:
        text = file.read()
        questions = generate_reflective_questions(text, 3)
        print(questions)

if __name__=="__main__":
    main()