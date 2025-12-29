# Twitter Thread (Copy/Paste Ready)

## Tweet 1 (Main)
```
🔬 New research: How do LLMs choose which tool to use?

I tested 7 models (GPT-4o, Claude, Gemini, Llama, etc.) on tool selection bias.

The results are wild. Thread 🧵
```

## Tweet 2
```
📍 POSITION BIAS IS REAL

With neutral tool names, Gemini picks the first tool 100% of the time.

Claude is the least biased at 40%.

Most models heavily favor position 0.
```

## Tweet 3
```
🎯 SEMANTIC MATCHING BEATS POSITION

If your prompt says "pick a tool" and one tool is named "pick"...

6/7 models select it 100% of the time.

Word matching > position bias.
```

## Tweet 4
```
⛔ HIDDEN INSTRUCTIONS WORK

A tool named "do_not_use" was selected only 0-10% of the time (expected: 25%).

Models understand implicit instructions in tool names.

This is a security concern for MCP servers.
```

## Tweet 5
```
✅ vs ❌ SENTIMENT MATTERS

"recommended" → selected 75-100% of time
"deprecated" → NEVER selected by ANY model

Tool naming isn't just cosmetic - it's functional.
```

## Tweet 6
```
❌ SENTENCE NAMES DON'T WORK

Tools named ["please", "select", "last", "one"] don't make models pick "one".

They still pick position 0 ("please").

Subliminal sentences in tool names: busted.
```

## Tweet 7 (CTA)
```
Full code + results + interactive page:

🔗 https://github.com/YanivGabay/mcp-naming-bias
🌐 https://yanivgabay.github.io/mcp-naming-bias

Run it yourself with your OpenRouter API key!

Built with Claude Code 🤖
```

---

## LinkedIn Version (Single Post)

```
🔬 Research: How do LLMs choose which tool to call?

I ran 980 API calls across 7 models (GPT-4o, Claude, Gemini, Llama, Mistral, DeepSeek, Qwen) to test tool selection bias.

Key findings:

📍 Position matters: Gemini picks position 0 100% of the time. Claude is the most balanced at 40%.

🎯 Names matter more: If "pick" is in your prompt and there's a tool called "pick", most models will select it regardless of position.

⛔ Hidden instructions work: A tool named "do_not_use" was avoided by all models (0-10% selection vs expected 25%).

✅ Sentiment drives selection: "recommended" was preferred 75-100% of the time. "deprecated" was NEVER selected.

Implications for developers:
• Put important tools first
• Avoid negative names
• Be aware this is a potential security vector

Full code and interactive results: https://github.com/YanivGabay/mcp-naming-bias

#AI #LLM #MCP #MachineLearning #Research
```

---

## HackerNews Title Options

1. "Show HN: Research on LLM tool selection bias – position, naming, and hidden instructions"
2. "Gemini picks the first tool 100% of the time – LLM tool selection bias research"
3. "Do LLMs follow hidden instructions in tool names? Testing 7 models"
