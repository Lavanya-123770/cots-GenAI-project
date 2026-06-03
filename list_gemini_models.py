from dotenv import load_dotenv
import os
import google.generativeai as genai

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
print("Using key (first 10 chars):", (api_key or "")[:10])

genai.configure(api_key=api_key)

try:
    # genai.list_models() returns a generator — iterate it or convert to list
    models = list(genai.list_models())
    print(f"Found {len(models)} models\n")
    for m in models:
        # print the model object and common fields (name, id, supported methods)
        print("MODEL:")
        # try to print name/id if present, else print full object
        if hasattr(m, "name"):
            print("  name:", m.name)
        if hasattr(m, "id"):
            print("  id:", m.id)
        # print available methods or full repr
        if hasattr(m, "methods"):
            print("  methods:", m.methods)
        else:
            # fallback: print entire object for inspection
            print("  raw:", m)
        print("-" * 60)
except Exception as e:
    print("Error while listing models:", repr(e))
