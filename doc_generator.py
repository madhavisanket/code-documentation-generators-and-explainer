from transformers import AutoTokenizer, AutoModelForSeq2SeqGeneration
import torch

class DocumentationGenerator:
    def __init__(self):
        self.model_name = "facebook/bart-large-cnn"
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
        self.model = AutoModelForSeq2SeqGeneration.from_pretrained(self.model_name)

    def generate_documentation(self, code: str, language: str) -> str:
        input_text = f"Generate documentation for this {language} code:\n{code}"
        inputs = self.tokenizer(input_text, return_tensors="pt", max_length=1024, truncation=True)
        
        summary_ids = self.model.generate(
            inputs["input_ids"],
            max_length=150,
            min_length=40,
            length_penalty=2.0,
            num_beams=4,
            early_stopping=True
        )
        
        return self.tokenizer.decode(summary_ids[0], skip_special_tokens=True)