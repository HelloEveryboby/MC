# Survival Extension: Vitality & Seasons

A survival enhancement mod designed for the NetEase version of Minecraft (Bedrock/PE). It deepens the survival experience by introducing a Blood Vitality system, a seasonal cycle, and a realistic scar/injury system.

## Core Features

### 1. Blood Vitality System
- **Mechanism**: The hunger bar is replaced/supplemented by a "Vitality" (Blood) value.
- **Continuous Drain**: Your vitality decreases slowly over time.
- **Low Vitality Penalty**: Below 30%, you gain Slowness. At 0%, you take continuous damage.
- **Replenishment**: Eat food to restore Vitality.

### 2. Season System
- **Cycle**: A 28-day cycle (7 days each for Spring, Summer, Autumn, and Winter).
- **Winter Survival**:
  - Crops (Wheat, Carrots, Potatoes) will die in Winter unless in a greenhouse.
  - **Greenhouse Requirement**: Must have Glass above and a Heat Source (Torch, Furnace, Campfire, Lava) within 3 blocks.

### 3. Realistic Scar/Injury System
Different damage types cause specific wounds requiring unique treatments:
- **Bone Fracture**: Caused by falling. Results in Slowness. Treat with a **Splint**.
- **Severe Burn**: Caused by fire/lava. Results in Weakness. Treat with **Aloe Cream**.
- **Deep Laceration**: Caused by attacks. Causes "Bleeding," draining Vitality 3x faster. Treat with a **Bandage**.

## New Items
- **Bandage**: Cures Lacerations.
- **Splint**: Cures Fractures.
- **Aloe Cream**: Cures Burns.
- **Season Clock**: Indicates the current season.

## Installation
1. Move `behavior_packs/VitalitySeasonsBP` to your MCStudio behavior packs folder.
2. Move `resource_packs/VitalitySeasonsRP` to your MCStudio resource packs folder.
3. Ensure Python script support is enabled in MCStudio.

## Visual Design
- **Vitality HUD**: A pulsing blood vial at the bottom of the screen.
- **Season Indicators**: Visual cues and a custom clock to track world seasons.
- **Injury Icons**: On-screen indicators for active wounds and their debuffs.
