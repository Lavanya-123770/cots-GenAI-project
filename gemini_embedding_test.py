import google.generativeai as genai

genai.configure(api_key="AIzaSyBcuC2yFlSm2Tp5H8WDcqY5qhYEOc4VREk")

model = "models/text-embedding-004"

text = "hello world"

embedding = genai.embed_content(
    model=model,
    content=text,
)

print("Embedding length:", len(embedding["embedding"]))
print("First 10 values:", embedding["embedding"][:10])
