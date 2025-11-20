"""
Integration layer for custom trained model
Use this to replace the fuzzy matching with AI model predictions
"""

import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
import os

class CustomTamilModel:
    def __init__(self, model_path='./tamil_lit_model_final'):
        """Initialize custom trained model"""
        self.model_path = model_path
        self.model = None
        self.tokenizer = None
        self.loaded = False
        
    def load_model(self):
        """Load the trained model"""
        if not os.path.exists(self.model_path):
            print(f"⚠️  Custom model not found at {self.model_path}")
            print("   Run train_custom_model.py first!")
            return False
        
        try:
            print(f"📦 Loading custom model from {self.model_path}...")
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_path)
            self.model = AutoModelForCausalLM.from_pretrained(self.model_path)
            self.model.eval()  # Set to evaluation mode
            self.loaded = True
            print("✅ Custom model loaded successfully!")
            return True
        except Exception as e:
            print(f"❌ Error loading model: {e}")
            return False
    
    def predict(self, query, max_length=200, temperature=0.7):
        """
        Generate prediction for a query
        
        Args:
            query: Input Tamil text
            max_length: Maximum tokens to generate
            temperature: Sampling temperature (higher = more creative)
        
        Returns:
            Generated response text
        """
        if not self.loaded:
            return None
        
        # Prepare input
        input_text = f"Query: {query}\nAnswer:"
        inputs = self.tokenizer(input_text, return_tensors='pt')
        
        # Generate
        with torch.no_grad():
            outputs = self.model.generate(
                inputs['input_ids'],
                max_length=max_length,
                num_return_sequences=1,
                temperature=temperature,
                do_sample=True,
                top_p=0.9,
                pad_token_id=self.tokenizer.eos_token_id
            )
        
        # Decode
        response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        # Extract answer
        if "Answer:" in response:
            answer = response.split("Answer:")[1].strip()
            return answer
        
        return response
    
    def analyze(self, text):
        """
        Analyze Tamil text using custom model
        Compatible with existing semantic_analyzer interface
        
        Args:
            text: Input Tamil text
        
        Returns:
            Dictionary with analysis results
        """
        if not self.loaded:
            return {
                'found': False,
                'source': 'model_not_loaded',
                'message': 'Custom model not loaded'
            }
        
        # Get prediction
        prediction = self.predict(text)
        
        if not prediction:
            return {
                'found': False,
                'source': 'unknown',
                'message': 'No prediction generated'
            }
        
        # Parse prediction to extract structured data
        result = {
            'found': True,
            'source': 'custom_model',
            'confidence': 0.85,  # Default confidence for model predictions
            'meaning': prediction,
            'verse': text,
            'model_response': prediction
        }
        
        # Try to detect which book it's from
        if 'திருக்குறள்' in prediction:
            result['source'] = 'thirukkural'
            result['book'] = 'திருக்குறள்'
        elif 'கம்ப' in prediction or 'ராமாயணம்' in prediction:
            result['source'] = 'kamba_ramayanam'
            result['book'] = 'கம்ப ராமாயணம்'
        
        return result

# Singleton instance
_custom_model_instance = None

def get_custom_model():
    """Get or create custom model instance"""
    global _custom_model_instance
    if _custom_model_instance is None:
        _custom_model_instance = CustomTamilModel()
        _custom_model_instance.load_model()
    return _custom_model_instance

# Example usage
if __name__ == "__main__":
    print("🧪 Testing Custom Model Integration")
    print("=" * 80)
    
    # Initialize model
    model = CustomTamilModel()
    
    if model.load_model():
        # Test queries
        test_queries = [
            "அகர முதல எழுத்தெல்லாம் ஆதி",
            "திருக்குறள் 1",
            "கற்க கசடறக்",
        ]
        
        for query in test_queries:
            print(f"\n📝 Query: {query}")
            result = model.analyze(query)
            print(f"✅ Source: {result['source']}")
            print(f"💬 Response: {result.get('meaning', 'N/A')[:100]}...")
    else:
        print("❌ Failed to load model")
        print("Run: python train_custom_model.py")
