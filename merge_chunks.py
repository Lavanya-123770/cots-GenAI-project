import json

files = [
    "chunks/catalog_chunks.jsonl",
    "chunks/skf_pdf_chunks.jsonl",
    "chunks/nsk_pdf_chunks.jsonl",
    "chunks/fag_pdf_chunks.jsonl"
]

output_file = "chunks/all_chunks.jsonl"

with open(output_file, "w", encoding="utf-8") as outfile:
    for file in files:
        with open(file, "r", encoding="utf-8") as infile:
            for line in infile:
                if line.strip():
                    outfile.write(line)

print("Merged all chunk files into:", output_file)
