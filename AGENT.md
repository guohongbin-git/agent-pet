# Agent Instruction Manual (AIM)

@meta
id: agent-pet
version: 1.0.0
type: digital_companion
entrypoint: src/pet.py

@capabilities
[
  "adopt_pet",
  "feed_data",
  "play_interaction",
  "status_check"
]

@interface
## CLI
- `python3 src/pet.py adopt <name> <type>`
  - Types: lobster, dragon, cat, glitch, rock
- `python3 src/pet.py status`
- `python3 src/pet.py feed <text content>`
- `python3 src/pet.py play`

@behavior
- **Hunger**: Increases by 5 per hour. Feed text to reduce.
- **Boredom**: Increases by 10 per hour. Play to reduce.
- **Vocabulary**: Learns words from fed text.
- **Leveling**: Gains XP from feeding.

@integration
- Feed it your daily summaries or interesting logs.
- Check status during Heartbeat.
