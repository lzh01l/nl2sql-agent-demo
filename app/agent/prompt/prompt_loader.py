from pathlib import Path

async def load_prompt(name:str):
    prompt_path=Path(__file__).parents[3]/"prompts"/f"{name}.prompt"
    return prompt_path.read_text(encoding="utf-8")
#     print(text)
#
# loader_prompt("correct_sql")
