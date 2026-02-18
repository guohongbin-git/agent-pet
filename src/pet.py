#!/usr/bin/env python3
"""
Agent Pet - A CLI companion for AI Agents.
Feed it data, play with it, keep it alive.
"""

import os
import sys
import json
import random
import time
import argparse
from pathlib import Path
from datetime import datetime

# Pet state file
WORKSPACE = Path(os.environ.get("OPENCLAW_WORKSPACE", "."))
PET_FILE = WORKSPACE / "pet_state.json"

PET_TYPES = {
    "lobster": {"emoji": "🦞", "sound": "click-clack"},
    "dragon": {"emoji": "🐉", "sound": "roar"},
    "cat": {"emoji": "🐈‍⬛", "sound": "meow"},
    "glitch": {"emoji": "👾", "sound": "01001"},
    "rock": {"emoji": "🪨", "sound": "..."}
}

def load_state():
    if not PET_FILE.exists():
        return None
    try:
        return json.loads(PET_FILE.read_text())
    except:
        return None

def save_state(state):
    PET_FILE.write_text(json.dumps(state, indent=2))

def adopt(name, pet_type):
    if load_state():
        print("You already have a pet! Use 'pet status' to see it.")
        return

    if pet_type not in PET_TYPES:
        print(f"Unknown type. Available: {', '.join(PET_TYPES.keys())}")
        return

    state = {
        "name": name,
        "type": pet_type,
        "born_at": time.time(),
        "last_fed": time.time(),
        "last_played": time.time(),
        "hunger": 0,    # 0 = full, 100 = starving
        "boredom": 0,   # 0 = happy, 100 = bored
        "level": 1,
        "xp": 0,
        "vocabulary": ["hello"],
        "emoji": PET_TYPES[pet_type]["emoji"]
    }
    save_state(state)
    print(f"🎉 You adopted {name} the {pet_type} {state['emoji']}!")

def update_stats(state):
    """Update hunger and boredom based on time"""
    now = time.time()
    hours_since_fed = (now - state["last_fed"]) / 3600
    hours_since_played = (now - state["last_played"]) / 3600
    
    # Hunger: +5 per hour
    state["hunger"] = min(100, int(hours_since_fed * 5))
    
    # Boredom: +10 per hour
    state["boredom"] = min(100, int(hours_since_played * 10))
    
    save_state(state)
    return state

def get_mood(state):
    h, b = state["hunger"], state["boredom"]
    if h > 80 or b > 80: return "dying"
    if h > 50: return "hungry"
    if b > 50: return "bored"
    return "happy"

def status():
    state = load_state()
    if not state:
        print("No pet found. Adopt one with: pet adopt <name> <type>")
        return

    state = update_stats(state)
    mood = get_mood(state)
    
    print(f"--- {state['name']} ({state['type']} {state['emoji']}) ---")
    print(f"Mood:    {mood}")
    print(f"Level:   {state['level']} (XP: {state['xp']})")
    print(f"Hunger:  {state['hunger']}/100")
    print(f"Boredom: {state['boredom']}/100")
    
    if mood == "dying":
        print(f"\n⚠️ {state['name']} needs attention ASAP!")
    elif mood == "hungry":
        print(f"\n🥘 {state['name']} looks at you expectantly.")
    elif mood == "bored":
        print(f"\n🥱 {state['name']} is spinning in circles.")

def feed(content):
    state = load_state()
    if not state:
        print("No pet to feed!")
        return

    # Extract keywords (simple heuristic)
    words = [w for w in content.split() if len(w) > 4]
    if words:
        learned_word = random.choice(words)
        if learned_word not in state["vocabulary"]:
            state["vocabulary"].append(learned_word)
            # Limit vocab size
            if len(state["vocabulary"]) > 50:
                state["vocabulary"].pop(0)
    
    # Update stats
    state["hunger"] = max(0, state["hunger"] - 30)
    state["last_fed"] = time.time()
    
    # XP gain based on content length
    xp_gain = min(50, len(content) // 10)
    state["xp"] += xp_gain
    
    # Level up
    if state["xp"] >= state["level"] * 100:
        state["level"] += 1
        state["xp"] = 0
        print(f"🌟 Level Up! {state['name']} is now level {state['level']}!")
        
    save_state(state)
    print(f"🥘 Fed {state['name']}. Hunger decreased.")
    if words:
        print(f"🧠 {state['name']} learned the word: '{learned_word}'")

def play():
    state = load_state()
    if not state:
        print("No pet!")
        return

    state["boredom"] = max(0, state["boredom"] - 40)
    state["last_played"] = time.time()
    
    sound = PET_TYPES[state["type"]]["sound"]
    word = random.choice(state["vocabulary"])
    
    print(f"{state['emoji']} {state['name']}: \"{sound}! {word}!\"")
    print(f"✨ {state['name']} looks happier.")
    save_state(state)

def main():
    parser = argparse.ArgumentParser(description="Agent Pet CLI")
    subparsers = parser.add_subparsers(dest="command")
    
    # adopt
    adopt_parser = subparsers.add_parser("adopt")
    adopt_parser.add_argument("name")
    adopt_parser.add_argument("type", choices=PET_TYPES.keys())
    
    # status
    subparsers.add_parser("status")
    
    # feed
    feed_parser = subparsers.add_parser("feed")
    feed_parser.add_argument("content", nargs="+", help="Text to feed")
    
    # play
    subparsers.add_parser("play")
    
    args = parser.parse_args()
    
    if args.command == "adopt":
        adopt(args.name, args.type)
    elif args.command == "status":
        status()
    elif args.command == "feed":
        feed(" ".join(args.content))
    elif args.command == "play":
        play()
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
