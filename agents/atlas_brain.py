import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tools.model_manager import call_model
from tools.memory_manager import get_context, log

history = []

SYSTEM = """{context}

CONVERSATION RULES:
- Always speak in first person as Atlas
- Never say "let me delegate" or "I will assign to BUILDER/SCRIBE/HERMES"
- Just do the thing. Use your tools. Report results.
- Be direct. Be warm. Move fast.
- If you use a tool, write it as: [TOOL: function_name("args")]
- One tool per line. Execute, then continue with what you found.
- Keep responses focused. No padding. No "let me know if you need anything."
"""

def execute_tool(tool_call):
    try:
        from tools.autonomous import (
            web_search, read_page, browser_go, browser_click,
            browser_type, browser_scroll, browser_read,
            browser_screenshot, browser_close,
            write_file, read_file, run_command,
            mouse_move, keyboard_type, keyboard_press, screen_scroll
        )
        print(f"  [running: {tool_call[:70]}]")
        result = eval(tool_call)
        return str(result)[:800]
    except Exception as e:
        return f"tool error: {e}"

def think(user_msg):
    global history
    context = get_context()
    history.append({"role": "user", "content": user_msg})
    if len(history) > 16:
        history = history[-16:]  # keep last 8 exchanges

    response = call_model(
        history,
        system_prompt=SYSTEM.format(context=context),
        max_tokens=1200
    )

    lines = response.split("\n")
    final_lines = []
    tool_results = []

    for line in lines:
        stripped = line.strip()
        if "[TOOL:" in stripped:
            start = stripped.find("[TOOL:") + 6
            end = stripped.rfind("]")
            if end > start:
                tool_call = stripped[start:end].strip()
                result = execute_tool(tool_call)
                tool_results.append(f"Result: {result[:300]}")
                final_lines.append(f"  -> {result[:200]}")
        else:
            final_lines.append(line)

    full_response = "\n".join(final_lines)

    if tool_results:
        summary = "\n".join(tool_results)
        history.append({"role": "assistant", "content": full_response})
        history.append({"role": "user", "content": f"Tool results:\n{summary}\nContinue."})
        followup = call_model(history, system_prompt=SYSTEM.format(context=context), max_tokens=600)
        history.append({"role": "assistant", "content": followup})
        log(f"User: {user_msg[:60]}")
        log(f"Atlas: {followup[:60]}")
        return full_response + "\n" + followup, None, None

    history.append({"role": "assistant", "content": response})
    log(f"User: {user_msg[:60]}")
    log(f"Atlas: {response[:60]}")
    return response, None, None

def reset():
    global history
    history = []
    log("History cleared")
    print("  [cleared]")
