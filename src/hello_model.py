import anthropic

client = anthropic.Anthropic()
message = client.messages.create(
    model="claude-haiku-5-5",
    max_tokens=200,
    messages=[{"role": "user", "content": "In one sentence, what is port 22 used for?"}],
)
print(message.content[0].text)
print("tokens in:", message.usage.input_tokens, "out:", message.usage.output_tokens)
